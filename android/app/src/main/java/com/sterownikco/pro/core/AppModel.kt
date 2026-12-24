package com.sterownikco.pro.core

import android.content.Context
import android.os.Build
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.SystemClock
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import com.sterownikco.pro.service.AlarmMonitorService
import com.sterownikco.pro.widget.PiecWidget
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.async
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeoutOrNull
import okhttp3.OkHttpClient
import org.json.JSONArray
import org.json.JSONObject
import okhttp3.RequestBody.Companion.toRequestBody
import java.util.concurrent.TimeUnit

/* ══════════════════════════════════════════════════════════════════════════
   MODEL APLIKACJI — odpowiednik warstwy sterującej Piec.html:
   `pollFirebase` + `sendCommand/ACK` + `refreshWeatherTab` + `loadTelemetryRange`
   + logi + toasty + timery (8 s / 45 s / 15 min / 1 s).
   ══════════════════════════════════════════════════════════════════════════ */

/**
 * Minimalny odstęp między automatycznymi pobraniami historii (ms).
 *
 * [0.31.62] 60 s -> 5 min. Zgłoszenie 30.10: „niech wykresy zostaną przez parę
 * minut i pokazują się od razu". Wracanie na zakładkę w tym oknie nie rusza
 * sieci — wykres bierze się z pamięci. Przycisk „Odśwież" i zmiana zakresu
 * nadal wymuszają pobranie (force = true).
 */
private const val HISTORY_MIN_INTERVAL_MS = 5L * 60_000L

/**
 * Odstęp odpytywania `/piec/status` przy OTWARTEJ aplikacji.
 *
 * [0.31.56] było tu 2 s (zamiast 8 s) — po to, żeby kafelek zmieniał się zaraz
 * po komendzie. [0.31.58] przywrócone 8 s: ustalenie z 2026-10-30 — aplikacja
 * chodzi po LTE/„przez internet", a to odpytywanie jest największym kosztem
 * danych (2 s ≈ 3,6 MB/h, 8 s ≈ 0,9 MB/h). SZYBKOŚĆ KOMEND tego nie dotyczy:
 * odpowiada za nią heartbeat `podglad_wl` + firmware 3.57.x (odczyt komend
 * co 2 s) oraz sprawdzanie ACK co 300 ms — a nie ten polling.
 *
 * W tle nadal ZERO zapytań z UI (`onPause` kasuje `jobs`); alarmy w tle
 * obsługuje `AlarmMonitorService` jednym zapytaniem na 60 s.
 */
private const val FOREGROUND_POLL_MS = 8_000L

/**
 * [0.31.57 PODGLAD-PANELU] Co ile (ms) aplikacja melduje centrali „wciąż patrzę".
 *
 * Firmware 3.57.0 trzyma okno podglądu 90 s (FB_PODGLAD_WINDOW_MS), więc 50 s
 * daje zapas na jeden zgubiony heartbeat. Skutek: gdy aplikacja jest otwarta,
 * centrala czyta /piec/cmd co 2 s zamiast 7 s — pierwsze kliknięcie po długiej
 * ciszy jest obsługiwane w ~2 s, a nie do 7 s.
 */
private const val PODGLAD_HEARTBEAT_MS = 50_000L

/**
 * [0.31.57] Nie wysyłaj heartbeatu, jeśli w tym czasie szła prawdziwa komenda.
 *
 * Heartbeat i komenda idą tą samą ścieżką `/piec/cmd`; firmware kasuje payload
 * po ACK. 30 s ciszy gwarantuje, że nie ma czego nadpisywać (timeout ACK to 12 s).
 */
private const val PODGLAD_QUIET_BEFORE_MS = 30_000L

/**
 * [0.31.58] Po tylu ms bez DOTKNIĘCIA ekranu heartbeat przestaje lecieć.
 *
 * Scenariusz, który to naprawia: telefon leży na stole z otwartą aplikacją.
 * Bez tego limitu machałby całą noc, a centrala całą noc czytałaby komendy
 * co 2 s bez powodu. Po tym czasie wysyłamy jedno `podglad_wyl` i centrala
 * wraca do 7 s; pierwsze dotknięcie ekranu natychmiast wznawia podgląd.
 */
private const val PODGLAD_IDLE_STOP_MS = 10L * 60_000L

/** [0.31.58] Jak często sprawdzać „czy już minęło 10 min ciszy", gdy heartbeat jest wstrzymany. */
private const val PODGLAD_IDLE_RECHECK_MS = 15_000L

/**
 * [0.31.59] Ile czekać na świeży status po ACK trybu serwa.
 *
 * Wcześniej pętla czekała aż status poda DOKŁADNIE żądany tryb — jeśli centrala
 * sama wybrała inny (np. bezpieczny), warunek nigdy nie był spełniony i toast
 * „oczekuję na świeży odczyt" wisiał do 30 s, a przy przerwanym żądaniu
 * (kolejne kliknięcie) zostawał na ekranie na zawsze.
 */
private const val SERVO_MODE_STATUS_WAIT_MS = 10_000L

/**
 * Po tylu ms bez dotknięcia ekranu terminal przestaje pytać Firebase.
 * Otwarty terminal odpytywał bazę co 5 s bez końca — 720 zapytań na godzinę,
 * więcej niż cały polling statusu.
 */
private const val TERMINAL_DLOG_IDLE_STOP_MS = 5L * 60_000L

private const val CHART_GROUP_TEMPERATURE = 1
private const val CHART_GROUP_SERVO = 2
private const val CHART_GROUP_PUMP = 4
private const val CHART_GROUP_WEATHER = 8
private const val CHART_GROUP_ALL = 15

val DLOG_CATEGORIES = listOf(
    "SYSTEM", "BOOT", "SENSOR", "WIFI", "FIREBASE", "TELEMETRY", "HISTORIA",
    "SPOOL", "OTA", "TERMINAL", "ALARM", "SERVO", "WEB", "WEATHER", "SD",
    "MEMORY", "WATCHDOG", "LOGI", "SCHEDULER", "POMPA", "TELEGRAM"
)

data class LogEntry(val ts: String, val tag: String, val msg: String, val type: String)
data class ToastMsg(val cmd: String, val stage: String, val cls: String, val id: Long)

class AppModel(val ctx: Context, val scope: CoroutineScope) {

    val prefs = Prefs(ctx)
    val S = PiecState()
    val solar = SolarAnalytics(prefs)
    // [0.31.43] Pamięć historii telemetrii na dysku telefonu (filesDir/telemetria).
    // [0.31.62] Jedna pamięć historii na PROCES, nie na aktywność — po odtworzeniu
    // aktywności nie czytamy pliku z dysku od nowa.
    val telCache = AppRuntime.telemetryCache(ctx)
    /** Dzienny cache telemetrii z 0.31.20 (jeden plik na dzień) — zostawiony dla starszej ścieżki. */
    val tcache = TelemetryDayCache(ctx)

    private val http = OkHttpClient.Builder()
        .connectTimeout(8, TimeUnit.SECONDS).readTimeout(10, TimeUnit.SECONDS)
        .callTimeout(15, TimeUnit.SECONDS)
        .followRedirects(false).followSslRedirects(false).retryOnConnectionFailure(false)
        .build()
    private val statusPollGate = StatusPollGate()
    private enum class StatusPollResult { APPLIED, FAILED, SUPERSEDED }
    private val pumpModeCommandMutex = Mutex()
    private var pumpModeRequestId = 0L
    private val mixerModeCommandMutex = Mutex()
    private var mixerModeRequestId = 0L
    private val smokeModeCommandMutex = Mutex()
    private var smokeModeRequestId = 0L
    private val servoModeCommandMutex = Mutex()
    private var servoModeRequestId = 0L
    private val weatherMutex = Mutex()
    private val weatherRefreshGate = WeatherRefreshGate()
    private var lastWeatherSuccessElapsed: Long? = null
    private var lastWeatherSuccessKey: WeatherRequestKey? = null
    private val terminalCommandMutex = Mutex()

    // ── stan połączenia ─────────────────────────────────────────────────────
    var connected by mutableStateOf(false)
    var lastFetchTs = 0L
    /** ACK-only presentations until the slower `/piec/status` snapshot catches up. */
    private var pumpModeAckOverride by mutableStateOf<Int?>(null)
    private var mixerModeAckOverride by mutableStateOf<Int?>(null)
    private var smokeModeAckOverride by mutableStateOf<Int?>(null)
    private var servoModeAckOverride by mutableStateOf<Int?>(null)
    private var pendingKlapaPosition by mutableStateOf<ServoPositionPreview?>(null)
    private var pendingSyberkaPosition by mutableStateOf<ServoPositionPreview?>(null)
    var dashboardWidgets by mutableStateOf(TileDefs.DEFAULT_VISIBLE_IDS)
    var dashboardWidgetOrder by mutableStateOf(TileDefs.TILES.map { it.id })
    /** 1 = Zew 1 (DS18B20), 2 = Zew 2 (DHT22), 3 = Pogoda (Open-Meteo, temperatura bieżąca z prognozy). */
    var outdoorTileSource by mutableIntStateOf(OutdoorSource.normalize(prefs.getInt(Prefs.K_OUTDOOR_TILE_SOURCE, 1)))
        private set
    /** Czas (zegar ścienny) ostatniego udanego pobrania Open-Meteo; 0 = brak. */
    var weatherFetchedAtWall by mutableLongStateOf(prefs.getLong(Prefs.K_POGODA_TS, 0L))
        private set

    /** [0.31.103] Auto: brak odczytu czujnika (temp. zewn. / wilgotność) → wartość z internetu z globusem. */
    var netFallback by mutableStateOf(prefs.getInt(Prefs.K_NET_FALLBACK, 1) != 0)
        private set

    fun chooseNetFallback(on: Boolean) {
        netFallback = on
        prefs.setInt(Prefs.K_NET_FALLBACK, if (on) 1 else 0)
        if (on) refreshWeather(force = false)
        PiecWidget.renderAll(ctx)
    }

    fun chooseOutdoorTileSource(source: Int) {
        if (!OutdoorSource.isValid(source)) return
        outdoorTileSource = source
        prefs.setInt(Prefs.K_OUTDOOR_TILE_SOURCE, source)
        if (source == OutdoorSource.POGODA) refreshWeather(force = false)
        PiecWidget.renderAll(ctx)
    }

    /** Zapis temperatury prognozy dla widżetu (działa bez procesu aplikacji) i kafelka. */
    private fun rememberForecastTemp(temp: Double, savedAtMs: Long, rh: Double = Double.NaN, feels: Double = Double.NaN) {
        if (!temp.isFinite()) return
        try {
            prefs.set(Prefs.K_POGODA_TEMP, String.format(java.util.Locale.US, "%.1f", temp))
            prefs.setLong(Prefs.K_POGODA_TS, savedAtMs)
            if (rh.isFinite()) prefs.set(Prefs.K_POGODA_RH, Math.round(rh).toString())
            prefs.set(Prefs.K_POGODA_FEELS, if (feels.isFinite()) String.format(java.util.Locale.US, "%.1f", feels) else "")
        } catch (e: Exception) { /* brak zapisu nie blokuje pogody */ }
        weatherFetchedAtWall = savedAtMs
        // Widżet może właśnie zastępować brak odczytu prognozą — odśwież go po każdym pobraniu.
        if (outdoorTileSource == OutdoorSource.POGODA || netFallback) PiecWidget.renderAll(ctx)
    }
    var authOpen by mutableStateOf(false)
    /** Okienko alarmu w aplikacji (gdy system nie odpali FSI na pierwszym planie). */
    var alarmPopup by mutableStateOf<AlarmInfo?>(null)
    private val alarmPopupSession = AlarmPopupSession()

    fun showAlarmPopup(info: AlarmInfo) {
        alarmPopupSession.onAlarmEvent()
        alarmPopup = info
    }

    fun restoreActiveAlarmPopup(info: AlarmInfo) {
        if (alarmPopup == null && alarmPopupSession.shouldRestore(info.sig)) alarmPopup = info
    }

    fun dismissAlarmPopup() {
        alarmPopupSession.dismiss(alarmPopup?.sig)
        alarmPopup = null
    }

    fun clearAlarmPopup() {
        alarmPopupSession.clear()
        alarmPopup = null
    }

    /** Jednorazowa prośba o zgodę na powiadomienia po zalogowaniu (Android 13+). */
    var askNotifPerm by mutableStateOf(false)
    /** Licznik odświeżeń arkusza Alarmy (stan uprawnień zmienia się w tle). */
    var alarmUiTick by mutableIntStateOf(0)
    /** `#authStatus` + `.auth-status.ok/.err/.warn`. */
    var authStatus by mutableStateOf("Gotowy do połączenia")
    var authStatusKind by mutableStateOf("")
    var authBusy by mutableStateOf(false)

    // ── nawigacja / arkusze ─────────────────────────────────────────────────
    var page by mutableIntStateOf(0)
    var sheet by mutableStateOf<String?>(null)
    var sheetTick by mutableIntStateOf(0)
    var sensorSheetId by mutableStateOf<String?>(null)
    fun refreshSheet() { sheetTick = sheetTick + 1 }
    fun openSheet(id: String?) {
        sheet = id
        refreshSheet()
        if (id == "terminal") startTerminalDlogPolling() else stopTerminalDlogPolling()
        // [0.31.35] Karta solarna ma pokazać dzisiejszy zysk od razu, a nie po
        // pierwszym własnym pollingu za 8 s — dociągamy dobę z chmury.
        if (id == "panel") refreshSolarFromCloud()
    }

    // ── toasty i logi ───────────────────────────────────────────────────────
    var toast by mutableStateOf<ToastMsg?>(null)
    val logs = mutableStateListOf<LogEntry>()

    // ── pogoda ──────────────────────────────────────────────────────────────
    var weather by mutableStateOf<WeatherData?>(null)
    var weatherDays by mutableStateOf(7)
    var weatherBusy by mutableStateOf(false)
    var weatherRefreshFailed by mutableStateOf(false)

    // Godzinowe wartości meteo z przeszłości, pobierane osobno do osi wykresu.
    var chartWeatherHistory by mutableStateOf<List<WHour>>(emptyList())
        private set
    var chartWeatherHistoryLoading by mutableStateOf(false)
        private set
    var chartWeatherHistoryFailed by mutableStateOf(false)
        private set
    private var chartWeatherHistoryRequestKey: String? = null
    private var chartWeatherHistorySuccessKey: String? = null
    private var chartWeatherHistoryJob: Job? = null

    // ── wykresy ─────────────────────────────────────────────────────────────
    var telemetry by mutableStateOf<List<TelemPoint>>(emptyList())
    var rangeSec by mutableIntStateOf(24 * 3600)
    /** Bitmask wyboru grup; temperatura pozostaje domyślnie zaznaczona. */
    var chartGroupMask by mutableIntStateOf(CHART_GROUP_TEMPERATURE)
    var chartMode by mutableStateOf("COMMON")
    var chartStyle by mutableStateOf("SMOOTH")
    var chartAlarmLines by mutableStateOf(false)
    /** [0.31.120] Pasmo zadana ± histereza regulatora serw (tempZadServo/histerServo ze statusu) na wykresie temperatur. */
    var chartRegBand by mutableStateOf(true)
    /** [0.31.122] „Celownik”: strzałka od ostatniej próbki do prognozy za wyprzedzenieServo min, oś wydłużona o te minuty. */
    var chartRegAim by mutableStateOf(true)
    /** [0.31.122] Kreseczki u dołu wykresu w minutach z pracą pompy (czujnik „mówi prawdę”). */
    var chartPumpTicks by mutableStateOf(true)
    /** [0.31.122] „Prognoza vs rzeczywistość”: seria Oczekiwana przesunięta w prawo o wyprzedzenie (z ogonem w przyszłość). */
    var chartPredShift by mutableStateOf(false)
    var chartGlitch by mutableStateOf(true)
    var chartZoom by mutableFloatStateOf(1f)
    var chartOffset by mutableFloatStateOf(1f)
    var chartStatus by mutableStateOf("—")
    // [0.31.42] Pasek statusu i plakietka "FIREBASE RTDB" zdjete z UI.
    // `chartStatus` jest teraz widoczny WYLACZNIE podczas pobierania historii.
    var chartLoading by mutableStateOf(false)
    var chartPoints by mutableIntStateOf(0)
    var chartLive by mutableStateOf<List<TelemPoint>>(emptyList())
    val seriesOn = mutableStateMapOf<String, Boolean>()
    var alarmLevels by mutableStateOf(mapOf("lolo" to 25.0, "lo" to 35.0, "hi" to 75.0, "hihi" to 85.0))

    val isFbFresh: Boolean get() = connected && (System.currentTimeMillis() - lastFetchTs < 20_000)

    init {
        // dane dostępowe z pamięci lokalnej (odpowiednik startu strony)
        Rtdb.email = prefs.get(Prefs.K_EMAIL) ?: Prefs.DEFAULT_FB_EMAIL
        Rtdb.cmdToken = prefs.get(Prefs.K_CMD_TOKEN) ?: Prefs.DEFAULT_CMD_TOKEN
        Rtdb.onAuthTokensRefreshed = { idToken, refreshToken ->
            prefs.saveRefreshedTokens(Rtdb.apiKey, idToken, refreshToken)
        }
        val initialSession = prefs.firebaseSession()
        Rtdb.setAuthSession(initialSession.apiKey, initialSession.idToken, initialSession.refreshToken)
        // Render the last recent widget snapshot immediately after a cold start;
        // the live Firebase status poll below remains authoritative.
        PiecWidget.startupSnapshot(ctx)?.let { snapshot ->
            try { S.applyIncomingData(snapshot) } catch (e: Exception) { /* wait for live status */ }
        }
        ChartSeries.TEMP.forEach { seriesOn[it.id] = it.on }
        ChartSeries.SERVO.forEach { seriesOn[it.id] = it.on }
        ChartSeries.PUMP.forEach { seriesOn[it.id] = it.on }
        loadChartPrefs()
        loadDashboardWidgets()
        loadDashboardWidgetOrder()
        restoreWeatherCache()
        refreshWeather(false)

        // [0.31.62] Po odtworzeniu aktywności wracamy tam, gdzie użytkownik był
        // (koniec skoku na pulpit). Reszta stanu wykresów jest odtwarzana w
        // restoreRuntimeState() — tamte pola są zadeklarowane NIŻEJ w klasie,
        // więc nie wolno ich dotykać z bloku init (błąd kompilacji w 0.31.62).
        page = prefs.getInt(Prefs.K_LAST_PAGE, 0).coerceIn(0, 4)

        // Przywróć konto po udanym wcześniejszym logowaniu; hasło jest w Android Keystore.
        val savedPassword = prefs.getSecret(Prefs.K_PASS)
        val rememberPref = prefs.get(Prefs.K_REMEMBER_CREDS)
        val shouldRemember = if (rememberPref != null) prefs.getBool(Prefs.K_REMEMBER_CREDS, false)
            else savedPassword != null
        if (rememberPref == null && shouldRemember) prefs.setBool(Prefs.K_REMEMBER_CREDS, true)
        if (!shouldRemember) prefs.remove(Prefs.K_PASS)
        if (shouldRemember && !savedPassword.isNullOrBlank() && Rtdb.email.isNotBlank()) {
            authOpen = false
            login(Rtdb.email, savedPassword, remember = true, automatic = true)
        } else {
            authOpen = true
        }
    }

    fun addLog(tag: String, msg: String, type: String = "info") {
        val c = java.util.Calendar.getInstance()
        val ts = String.format(java.util.Locale.US, "%02d:%02d:%02d",
            c.get(java.util.Calendar.HOUR_OF_DAY), c.get(java.util.Calendar.MINUTE), c.get(java.util.Calendar.SECOND))
        logs.add(0, LogEntry(ts, tag, msg, type))
        while (logs.size > 250) logs.removeAt(logs.size - 1)
    }

    fun showToast(cmd: String, stage: String, cls: String = "ok") {
        val message = ToastMsg(cmd, stage, cls, System.nanoTime())
        toast = message
        // Tak jak w HTML, spinner „Wysyłanie…” zostaje aż do ACK/NACK/timeoutu.
        if (cls == "wait") return
        scope.launch {
            delay(if (cls == "ok") 2500 else 4500)
            if (toast?.id == message.id) toast = null
        }
    }

    /** [0.31.59] Jak [showToast], ale zwraca id — żeby ścieżka bez potwierdzenia mogła posprzątać. */
    private fun showToastTracked(cmd: String, stage: String, cls: String = "ok"): Long {
        showToast(cmd, stage, cls)
        return toast?.id ?: 0L
    }

    /** [0.31.59] Zdejmuje toast tylko wtedy, gdy na ekranie wciąż wisi TEN toast. */
    private fun clearToast(id: Long) {
        if (id != 0L && toast?.id == id) toast = null
    }

    private fun buzz() {
        try {
            val v = ctx.getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator ?: return
            if (Build.VERSION.SDK_INT >= 26) v.vibrate(VibrationEffect.createOneShot(15, VibrationEffect.DEFAULT_AMPLITUDE))
            else @Suppress("DEPRECATION") v.vibrate(15)
        } catch (e: Exception) { /* bez wibracji */ }
    }

    // ── cykle pracy (visibilitychange w oryginale) ───────────────────────────
    private var jobs: List<Job> = emptyList()
    private var bgJob: Job? = null

    /** [0.31.57] Heartbeat „panel otwarty" — żyje tylko na pierwszym planie. */
    private var podgladJob: Job? = null

    /** [0.31.57] Kiedy poszła ostatnia PRAWDZIWA komenda (ms, elapsedRealtime). */
    private var lastUserCommandMs = 0L

    /** [0.31.58] Ostatnie dotknięcie ekranu — od tego liczy się 10 min ciszy. */
    private var lastInteractionMs = 0L

    /** [0.31.58] Czy heartbeat jest teraz „włączony" po stronie centrali. */
    private var podgladActive = false

    /** [0.31.58] Czy aplikacja jest na pierwszym planie. */
    private var foreground = false

    /** [0.31.63] Czy stan wykresów został już odtworzony w tym modelu. */
    private var runtimeRestored = false

    /**
     * [0.31.58] Wołane z MainActivity przy każdym dotknięciu ekranu.
     *
     * Gdy heartbeat był wygaszony z powodu ciszy, wznawiamy go NATYCHMIAST
     * (pierwsza iteracja pętli wysyła `podglad_wl` bez czekania), żeby pierwsze
     * kliknięcie po przerwie znów było obsłużone w ~2 s.
     */
    fun noteInteraction() {
        lastInteractionMs = SystemClock.elapsedRealtime()
        if (foreground && !podgladActive) startPodgladHeartbeat()
    }

    /**
     * [0.31.63] Odtworzenie stanu wykresów po powrocie do aplikacji.
     *
     * Wolane z [onResume] (a nie z bloku `init`), bo `historyLoadedRange`
     * i `historyLoadedElapsed` są zadeklarowane niżej w klasie — przypisanie
     * ich w `init` kończyło się błędem „Variable cannot be initialized before
     * declaration" i 0.31.62 nie dało się zbudować.
     *
     * Robi to tylko raz na życie modelu: zakładka wraca z zapisu, a ostatnio
     * policzony wykres z pamięci PROCESU (bez czytania dysku i bez sieci).
     */
    private fun restoreRuntimeState() {
        if (runtimeRestored) return
        runtimeRestored = true
        val restoredPoints = AppRuntime.lastTelemetry
        if (restoredPoints.isNotEmpty()) {
            telemetry = restoredPoints
            chartLive = AppRuntime.lastLive
            chartPoints = restoredPoints.size
            if (AppRuntime.lastRangeSec > 0) {
                rangeSec = AppRuntime.lastRangeSec
                historyLoadedRange = AppRuntime.lastRangeSec
            }
            historyLoadedElapsed = AppRuntime.lastLoadedAtMs.coerceAtLeast(1L)
        }
        // Wpis diagnostyczny: PID i wiek procesu rozstrzygają, czy Android zabił
        // proces (inny PID), czy tylko odtworzył aktywność (ten sam PID).
        addLog(
            "SYSTEM",
            "Start panelu: " + AppRuntime.processTag() + " · zakładka " + page +
                (if (restoredPoints.isNotEmpty()) " · wykres z pamięci (" + restoredPoints.size + " pkt)" else ""),
            "info"
        )
    }

    fun onResume() {
        restoreRuntimeState()
        bgJob?.cancel(); bgJob = null
        poll(); refreshWeather(false)
        // [0.31.61] Pamięć historii czytamy z dysku od razu po wejściu do aplikacji,
        // a nie dopiero przy otwarciu Wykresów — pierwsze wejście na wykresy nie
        // płaci wtedy za rozpakowanie pliku.
        scope.launch { telCache.warmUp() }
        // Historia tylko wtedy, gdy użytkownik naprawdę patrzy na wykresy.
        if (page == 1) loadRange(rangeSec)
        refreshSolarFromCloud()
        if (sheet == "terminal") startTerminalDlogPolling()
        jobs = listOf(
            scope.launch { while (true) { delay(FOREGROUND_POLL_MS); poll() } },
            scope.launch { while (true) { delay(15L * 60_000); refreshWeather(false) } },
            scope.launch {
                while (true) {
                    delay(1000)
                    if (sheet != null) sheetTick++
                    if (!termCategoryBatchBusy && termOpened && termAutoOffAt > 0L && System.currentTimeMillis() >= termAutoOffAt) {
                        termAutoOffAt = 0L
                        termStatus = "Minął lokalny limit czasu — wysyłam Remote OFF i czekam na ACK."
                        termStatusKind = "warn"
                        terminalRemoteOff()
                    }
                }
            }
        )
        foreground = true
        lastInteractionMs = SystemClock.elapsedRealtime()
        startPodgladHeartbeat()
    }

    fun onPause() {
        foreground = false
        stopPodgladHeartbeat(sendOff = true)
        jobs.forEach { it.cancel() }; jobs = emptyList()
        stopTerminalDlogPolling()
        // W tle NIE odpytujemy — oszczędność baterii; alarmy przejmuje
        // AlarmMonitorService z minutowym pollingiem statusu.
        bgJob?.cancel(); bgJob = null
    }

    /**
     * [0.31.57 PODGLAD-PANELU] Meldunek „aplikacja otwarta" do centrali.
     *
     * Wysyła `podglad_wl` od razu po wejściu na pierwszy plan i potem co
     * [PODGLAD_HEARTBEAT_MS]. Firmware 3.57.1 dzięki temu czyta KOMENDY co 2 s
     * (zamiast 7 s). Statusu to nie dotyczy — zostaje 15 s (decyzja 2026-10-30:
     * „chodzi o komendy i potwierdzenie").
     *
     * [0.31.58] Po [PODGLAD_IDLE_STOP_MS] bez dotknięcia ekranu heartbeat się
     * wyłącza (jedno `podglad_wyl`), a pierwsze dotknięcie wznawia go od razu —
     * dzięki temu telefon leżący na stole z otwartą aplikacją nie trzyma
     * centrali w trybie szybkim bez powodu.
     *
     * Na starszym firmware (3.56.x i wcześniej) te komendy są nieznane, ale
     * sam PAYLOAD w `/piec/cmd` i tak uruchamia tryb turbo 1 s/1 s (firmware
     * przyspiesza PRZED walidacją tokenu i treści), więc komendy i tak docierają
     * szybciej — kosztem wpisu `nieznana_komenda` w logu centrali.
     *
     * Gdy aplikacja zejdzie w tło: `podglad_wyl` (natychmiastowy powrót do normy)
     * albo — przy zabiciu procesu — samo wygaśnięcie okna po 90 s (firmware).
     */
    private fun startPodgladHeartbeat() {
        podgladJob?.cancel()
        podgladJob = scope.launch {
            while (isActive) {
                val now = SystemClock.elapsedRealtime()
                val idle = now - lastInteractionMs > PODGLAD_IDLE_STOP_MS
                val quiet = now - lastUserCommandMs > PODGLAD_QUIET_BEFORE_MS
                val canSend = connected && Rtdb.refreshToken.isNotBlank()
                if (idle) {
                    // [0.31.58] Nikt nie dotknął ekranu od 10 min — zwalniamy centralę.
                    if (podgladActive) {
                        podgladActive = false
                        if (canSend) {
                            try { Rtdb.sendCommandQuiet("podglad_wyl") } catch (e: CancellationException) {
                                throw e
                            } catch (e: Exception) { /* brak sieci — okno i tak wygaśnie */ }
                        }
                    }
                    delay(PODGLAD_IDLE_RECHECK_MS)
                    continue
                }
                if (quiet && canSend) {
                    try {
                        if (Rtdb.sendCommandQuiet("podglad_wl")) podgladActive = true
                    } catch (e: CancellationException) {
                        throw e
                    } catch (e: Exception) {
                        // Brak sieci nie może niczego psuć — następny heartbeat za 50 s.
                    }
                }
                delay(PODGLAD_HEARTBEAT_MS)
            }
        }
    }

    /** [0.31.57] Koniec podglądu: opcjonalnie zwolnij centralę od razu, bez czekania na wygaśnięcie okna. */
    private fun stopPodgladHeartbeat(sendOff: Boolean) {
        podgladJob?.cancel(); podgladJob = null
        val wasActive = podgladActive
        podgladActive = false
        if (!sendOff || !wasActive || Rtdb.refreshToken.isBlank()) return
        scope.launch {
            try {
                Rtdb.sendCommandQuiet("podglad_wyl")
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) { /* w tle — bez znaczenia */ }
        }
    }

    private fun recordSolar() {
        val w = weather?.current ?: return
        if (!S.hasAllData("t_panel", "t_bojler", "t_zewn")) return
        // Symulowane wartości z centrali są prawdziwie używane przez jej logikę,
        // ale nie trafiają do analityki jako próbki fizyczne.
        if (S.symAktywna("panel") || S.symAktywna("bojler") || S.symAktywna("zewn")) return
        val panel = S.t_panel
        val boiler = S.t_bojler
        val outside = S.t_zewn
        if (!panel.isFinite() || !boiler.isFinite() || !outside.isFinite()) return
        solar.recordSample(panel, boiler, outside, radEst(w), w.uv, w.cloud)
    }

    /**
     * [0.31.35 SOLAR-HISTORY] Dzisiejsza temperatura zbiornika prosto z chmury.
     *
     * Karta „Zysk dziś · zmierzone” liczyła się wyłącznie z próbek zebranych, gdy
     * aplikacja była otwarta na wierzchu — dlatego wieczorem pokazywała
     * „brak próbek z dziś”, choć chmura ma zbiornik co minutę. Tu dociągamy
     * dobę z RTDB i przekazujemy do SolarAnalytics (metoda liczenia bez zmian).
     */
    private var solarHistoryAt = 0L

    fun refreshSolarFromCloud() = scope.launch {
        if (connected && Rtdb.refreshToken.isNotBlank()) {
            val now = System.currentTimeMillis()
            // Jedno pobranie doby na 5 minut — polling statusu leci co 8 s i nie może
            // zamieniać się w 180 zapytań do RTDB na kwadrans.
            if (now - solarHistoryAt >= 5 * 60_000L) {
                solarHistoryAt = now
                try {
                    val pts = Rtdb.fetchTelemetry(24 * 3600).points
                    if (pts.isNotEmpty()) {
                        val added = solar.mergeCloudToday(pts)
                        if (added > 0) { S.bump(); refreshSheet() }
                    }
                } catch (e: Exception) {
                    // Brak chmury nie może psuć karty — zostaje to, co już wiadomo.
                }
            }
        }
        // [0.31.38] „Do końca dnia · szacunek” potrzebuje DWÓCH rzeczy naraz:
        // próbki wody i godzin pogody. Po starcie pogoda przychodzi pierwsza (sieć),
        // historia z chmury dopiero po niej — model startował bez próbki, zwracał NaN
        // i karta zostawała na „brak prognozy” do najbliższego odświeżenia pogody
        // (15 min), a na ekranie 2026-10-29 00:37 pokazywała to obok poprawnych kart
        // 7-dniowych. Dlatego po scaleniu historii ponawiamy obliczenie.
        if (!solar.forecastGain.isFinite()) {
            solar.estimateForecastGain(weather?.hourly ?: emptyList())
        }
    }

    /** Promieniowanie krótkofalowe Open-Meteo z bieżącej godziny; nie estymujemy go z UV. */
    fun radEst(w: WCurrent?): Double {
        if (w == null) return Double.NaN
        val hourStart = Weather.startOfHour()
        return weather?.hourly?.firstOrNull { it.time == hourStart }?.shortwaveRadiation
            ?.takeIf { it.isFinite() && it >= 0.0 } ?: Double.NaN
    }

    // ── Firebase ────────────────────────────────────────────────────────────
    fun poll() = scope.launch { pollAwait() }

    /**
     * Routine refreshes are best-effort and coalesce while a poll is active. After an ACK,
     * the caller must wait for the active poll to finish and then fetch a fresh snapshot;
     * dropping that request leaves every state-driven sheet stale until the next 8 s tick.
     */
    private suspend fun pollAwait(waitForInFlight: Boolean = false): Boolean {
        if (Rtdb.refreshToken.isBlank()) {
            connected = false
            termStateKnown = false
            return false
        }
        val result = statusPollGate.withPoll(skipIfBusy = !waitForInFlight) {
            val first = pollStatusLocked()
            if (waitForInFlight && first == StatusPollResult.SUPERSEDED) {
                // A newer alarm-state event can still race this read; fetch once more against
                // the new revision instead of leaving the post-ACK sheet on its old snapshot.
                pollStatusLocked()
            } else first
        }
        return result == StatusPollResult.APPLIED
    }

    /** Runs only while [statusPollGate] is held. */
    private suspend fun pollStatusLocked(): StatusPollResult {
        if (Rtdb.refreshToken.isBlank()) {
            connected = false
            termStateKnown = false
            return StatusPollResult.FAILED
        }

        val startRevision = AlarmSnapshotCoordinator.captureRevision()
        val d = try {
            Rtdb.pollStatus()
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            null
        }
        if (d == null) {
            val applied = AlarmSnapshotCoordinator.applyPollIfCurrent(startRevision) {
                connected = false
                termStateKnown = false
                S.bump()
            }
            return if (applied) StatusPollResult.FAILED else StatusPollResult.SUPERSEDED
        }

        val applied = AlarmSnapshotCoordinator.applyPollIfCurrent(startRevision) {
            connected = true
            lastFetchTs = System.currentTimeMillis()
            S.applyIncomingData(d)
            // [0.31.133] Ta sama idempotentna ścieżka obsługuje foreground i monitor w tle.
            if (S.hasData("wygasanie")) {
                WygasanieNotify.onStatus(
                    ctx, S.wygasanie, S.wygasanieWyciszone,
                    S.wygasanieSeq.toLong().takeIf { S.hasData("wygasanie_seq") },
                    WygasanieNotify.podsumowanieWarunku(S)   // [0.31.134] co konkretnie przekroczyło próg
                )
            }
            AlarmSoundSync.applyStatus(prefs, d, SystemClock.elapsedRealtime())
            reconcileAckedServoPositions()
            val smokeFlag = S.dym_alarm.takeIf { S.hasData("dym_alarm") }
            val overheatFlag = S.alarm_ogrzewanie.takeIf { S.hasData("alarm_ogrzewanie") }
            AlarmCenter.applyControllerMuteSnapshot(
                p = prefs,
                status = controllerAlarmMuteStatus(d),
                currentSignature = AlarmMuteCommands.signature(
                    smokeFlag, overheatFlag, prefs.get(AlarmCenter.K_LAST_SIG).orEmpty()
                ),
                completeAlarmFlags = smokeFlag != null && overheatFlag != null,
                nowMs = System.currentTimeMillis()
            )
            S.bump()
            if (S.online) {
                recordSolar()
                // [0.31.35] Po pierwszym udanym pollingu dociągnij dzisiejszą dobę
                // z chmury, żeby karta solarna nie czekała na otwarcie arkusza.
                refreshSolarFromCloud()
                if (page == 1) appendLiveFeed()
            }
            // Alarmy oceniaj wyłącznie na podstawie flag zwróconych przez sterownik.
            try {
                if (S.hasAllData("dym_alarm", "alarm_ogrzewanie")) {
                    val info = AlarmCenter.evaluate(prefs, S.dym_alarm, S.alarm_ogrzewanie, S.t_ogrz, S.dym)
                    when {
                        info != null -> {
                            AlarmNotify.fire(ctx, info)
                            showAlarmPopup(info)
                        }
                        !S.dym_alarm && !S.alarm_ogrzewanie -> {
                            AlarmNotify.cancel(ctx)
                            clearAlarmPopup()
                        }
                        AlarmCenter.shouldLoopSound(prefs, S.dym_alarm, S.alarm_ogrzewanie) -> {
                            val currentInfo = AlarmCenter.describeActiveFlags(
                                S.dym_alarm, S.alarm_ogrzewanie, S.t_ogrz, S.dym
                            )
                            if (currentInfo != null) restoreActiveAlarmPopup(currentInfo)
                            if (currentInfo != null && !AlarmNotify.postIfMissing(ctx, currentInfo)) {
                                val kind = AlarmCenter.kindFor(S.dym_alarm, S.alarm_ogrzewanie)
                                AlarmMonitorService.startAlarmLoop(ctx, AlarmCenter.sound(prefs, kind))
                            }
                        }
                        else -> {
                            AlarmNotify.cancel(ctx)
                            clearAlarmPopup()
                            AlarmMonitorService.stopAlarmLoop()
                        }
                    }
                }
            } catch (e: Exception) { /* alarm nie może wywalić poll() */ }
            // Widget na pulpit (throttling w środku).
            try { PiecWidget.push(ctx, d) } catch (e: Exception) { /* ignore */ }
        }
        return if (applied) StatusPollResult.APPLIED else StatusPollResult.SUPERSEDED
    }

    /** Logowanie kontem e-mail + hasło; zapamiętanie hasła jest opcjonalne i szyfrowane. */
    fun login(emailIn: String, password: String, remember: Boolean, automatic: Boolean = false) = scope.launch {
        authBusy = true; authStatusKind = "warn"
        authStatus = if (automatic) "Przywracanie zapisanej sesji…" else "Logowanie do Firebase UserAuth…"
        val apiKey = prefs.get(Prefs.K_API_KEY) ?: Prefs.DEFAULT_FB_API_KEY
        val cmdToken = prefs.get(Prefs.K_CMD_TOKEN) ?: Prefs.DEFAULT_CMD_TOKEN
        if (apiKey.length < 20) {
            authBusy = false; authStatusKind = "err"; authStatus = "Brak klucza API."
            if (automatic) authOpen = true
            else showToast("Logowanie", "Brak klucza API.", "err")
            return@launch
        }
        if (!emailIn.contains("@") || password.length < 6) {
            authBusy = false; authStatusKind = "err"; authStatus = "Podaj poprawny e-mail i hasło konta."
            if (automatic) authOpen = true
            else showToast("Logowanie", "Podaj poprawny e-mail i hasło konta.", "err")
            return@launch
        }
        val r = Rtdb.signIn(apiKey, emailIn, password)
        r.onSuccess { j ->
            val idToken = j.getString("idToken")
            val refreshToken = j.optString("refreshToken")
            Rtdb.setAuthSession(apiKey, idToken, refreshToken)
            prefs.saveFirebaseSession(apiKey, idToken, refreshToken)
            Rtdb.email = emailIn
            Rtdb.cmdToken = cmdToken
            prefs.set(Prefs.K_EMAIL, emailIn)
            prefs.set(Prefs.K_CMD_TOKEN, cmdToken)
            prefs.setBool(Prefs.K_REMEMBER_CREDS, remember)
            val passwordSaved = if (remember) prefs.setSecret(Prefs.K_PASS, password)
                else { prefs.remove(Prefs.K_PASS); true }
            if (!passwordSaved) prefs.remove(Prefs.K_PASS)
            if (!passwordSaved) showToast("SESJA", "Zalogowano, ale nie udało się bezpiecznie zapisać hasła.", "err")
            else if (!automatic) showToast("FIREBASE", "Logowanie zakończone — pobieram /piec/status", "ok")
            addLog("SYSTEM", "Zalogowano operatora", "info")
            authOpen = false
            authBusy = false
            authStatusKind = if (passwordSaved) "ok" else "warn"
            authStatus = if (passwordSaved) "Zalogowano — $emailIn"
                else "Zalogowano, ale hasło nie mogło zostać bezpiecznie zapamiętane."
            // Uruchom czuwanie i poproś o zgodę powiadomień tylko przy włączonym monitoringu.
            if (AlarmCenter.isMonitored(prefs)) {
                try { AlarmMonitorService.start(ctx) } catch (e: Exception) { /* ignore */ }
                if (!AlarmNotify.hasPostNotifications(ctx)) askNotifPerm = true
            }
            poll()
            if (sheet == "terminal") startTerminalDlogPolling()
            if (page == 1) loadRange(rangeSec, force = true)
        }.onFailure { e ->
            authBusy = false; authStatusKind = "err"; authStatus = e.message ?: "Logowanie nieudane"
            if (automatic) authOpen = true
            else showToast("BŁĄD", e.message ?: "Logowanie nieudane", "err")
        }
    }

    // (Tryb symulacji/DEMO usuniety z APK — tylko w Piec.html.)

    fun logout() {
        stopTerminalDlogPolling()
        // Replace the in-memory session before deleting persisted credentials so a racing refresh cannot restore them.
        Rtdb.setAuthTokens("", "")
        // Persist the DE logout tombstone before touching any other credential storage.
        prefs.clearFirebaseTokens()
        prefs.clearRememberedCredentials()
        try { AlarmMonitorService.stop(ctx) } catch (e: Exception) { /* ignore */ }
        try { PiecWidget.clear(ctx) } catch (e: Exception) { /* ignore */ }
        clearAlarmPopup()
        connected = false
        termStateKnown = false
        S.bump()
        showToast("SESYJA", "Wylogowano operatora", "ok")
        addLog("SYSTEM", "Zamknięto sesję operatora", "warn")
        authOpen = true
    }

    // ── tryby sterownika: szybki widok po ACK + uzgodnienie ze statusem ──
    internal fun pumpModePresentation(): ModeSelectionPresentation = presentModeSelection(
        acknowledgedMode = pumpModeAckOverride,
        reportedMode = S.wybor.takeIf { S.hasData("wybor") },
        allowedModes = 1..3
    )

    internal fun smokeModePresentation(): ModeSelectionPresentation = presentModeSelection(
        acknowledgedMode = smokeModeAckOverride,
        reportedMode = S.dymTrybPracy.takeIf { S.hasData("dymTrybPracy") },
        allowedModes = 0..1
    )

    internal fun mixerModePresentation(): ModeSelectionPresentation = presentMixerModeSelection(
        acknowledgedMode = mixerModeAckOverride,
        reportedOverrideMinutes = S.mieszadlo_override_min.takeIf { S.hasData("mieszadlo_override_min") },
        reportedMixerOn = S.mieszadlo.takeIf { S.hasData("mieszadlo") }
    )

    private fun updatePumpModeAckOverride(mode: Int?) {
        val valid = mode?.takeIf { it in 1..3 }
        if (pumpModeAckOverride == valid) return
        pumpModeAckOverride = valid
        S.bump()
    }

    private fun updateSmokeModeAckOverride(mode: Int?) {
        val valid = mode?.takeIf { it in 0..1 }
        if (smokeModeAckOverride == valid) return
        smokeModeAckOverride = valid
        S.bump()
    }

    private fun updateMixerModeAckOverride(mode: Int?) {
        val valid = mode?.takeIf { it in 0..2 }
        if (mixerModeAckOverride == valid) return
        mixerModeAckOverride = valid
        S.bump()
    }

    /**
     * Updates only presentation after ACK; `PiecState` stays authoritative.
     * Clear the override when a fresh snapshot agrees, or revert to reported data
     * after 30 seconds rather than presenting an unconfirmed mode indefinitely.
     */
    private suspend fun awaitModeStatus(
        label: String,
        mode: Int,
        requestId: Long,
        currentRequestId: () -> Long,
        acknowledgedMode: () -> Int?,
        reportedMode: () -> Int?,
        allowedModes: IntRange,
        clearOverride: () -> Unit
    ) {
        fun awaitingStatus(): Boolean = presentModeSelection(
            acknowledgedMode = acknowledgedMode(),
            reportedMode = reportedMode(),
            allowedModes = allowedModes
        ).awaitingStatus

        if (!awaitingStatus()) {
            clearOverride()
            return
        }
        showToast(label, "Sterownik przyjął tryb — oczekuję na świeży odczyt.", "wait")
        val deadline = System.currentTimeMillis() + 30_000L
        val coroutineContext = currentCoroutineContext()
        while (coroutineContext.isActive && requestId == currentRequestId() && System.currentTimeMillis() < deadline) {
            if (!awaitingStatus()) {
                clearOverride()
                showToast(label, "Status centrali potwierdził nowy tryb.", "ok")
                return
            }
            delay(500L)
        }
        if (requestId == currentRequestId() && acknowledgedMode() == mode) {
            clearOverride()
            showToast(label, "ACK odebrany, ale świeży status nie potwierdził trybu po 30 s. Pokazuję ostatni odczyt centrali.", "warn")
        }
    }

    /** Zmiana strategii pompy jest podświetlana po ACK, bez czekania na wolniejszy status RTDB. */
    fun setPumpMode(mode: Int) {
        if (mode !in 1..3) return
        val requestId = ++pumpModeRequestId
        updatePumpModeAckOverride(null)
        scope.launch {
            val acknowledged = try {
                pumpModeCommandMutex.lock()
                try {
                    if (requestId != pumpModeRequestId) false
                    else sendAwait("ustaw wybor $mode") {
                        if (requestId == pumpModeRequestId) updatePumpModeAckOverride(mode)
                    }
                } finally {
                    pumpModeCommandMutex.unlock()
                }
            } catch (e: CancellationException) {
                throw e
            }
            if (!acknowledged || requestId != pumpModeRequestId) return@launch
            awaitModeStatus(
                label = "POMPA",
                mode = mode,
                requestId = requestId,
                currentRequestId = { pumpModeRequestId },
                acknowledgedMode = { pumpModeAckOverride },
                reportedMode = { S.wybor.takeIf { S.hasData("wybor") } },
                allowedModes = 1..3,
                clearOverride = { updatePumpModeAckOverride(null) }
            )
        }
    }

    /**
     * Tryb mieszadła: 0 = Auto, 1 = wymuś ON, 2 = wymuś OFF. ACK zmienia
     * tylko chwilową prezentację; stan centrali nadal rozstrzyga status RTDB.
     */
    fun setMixerMode(mode: Int) {
        val command = when (mode) {
            0 -> "mieszadlo_auto"
            1 -> "mieszadlo_wl"
            2 -> "mieszadlo_wyl"
            else -> return
        }
        val requestId = ++mixerModeRequestId
        updateMixerModeAckOverride(null)
        scope.launch {
            val acknowledged = try {
                mixerModeCommandMutex.lock()
                try {
                    if (requestId != mixerModeRequestId) false
                    else sendAwait(command) {
                        if (requestId == mixerModeRequestId) updateMixerModeAckOverride(mode)
                    }
                } finally {
                    mixerModeCommandMutex.unlock()
                }
            } catch (e: CancellationException) {
                throw e
            }
            if (!acknowledged || requestId != mixerModeRequestId) return@launch
            awaitModeStatus(
                label = "MIESZADŁO",
                mode = mode,
                requestId = requestId,
                currentRequestId = { mixerModeRequestId },
                acknowledgedMode = { mixerModeAckOverride },
                reportedMode = {
                    presentMixerModeSelection(
                        acknowledgedMode = null,
                        reportedOverrideMinutes = S.mieszadlo_override_min.takeIf { S.hasData("mieszadlo_override_min") },
                        reportedMixerOn = S.mieszadlo.takeIf { S.hasData("mieszadlo") }
                    ).mode
                },
                allowedModes = 0..2,
                clearOverride = { updateMixerModeAckOverride(null) }
            )
        }
    }

    /** Analogiczna synchronizacja wyboru trybu pracy czujnika dymu. */
    fun setSmokeMode(mode: Int) {
        if (mode !in 0..1) return
        val requestId = ++smokeModeRequestId
        updateSmokeModeAckOverride(null)
        scope.launch {
            val acknowledged = try {
                smokeModeCommandMutex.lock()
                try {
                    if (requestId != smokeModeRequestId) false
                    else sendAwait("ustaw dymTrybPracy $mode") {
                        if (requestId == smokeModeRequestId) updateSmokeModeAckOverride(mode)
                    }
                } finally {
                    smokeModeCommandMutex.unlock()
                }
            } catch (e: CancellationException) {
                throw e
            }
            if (!acknowledged || requestId != smokeModeRequestId) return@launch
            awaitModeStatus(
                label = "CZUJNIK DYMU",
                mode = mode,
                requestId = requestId,
                currentRequestId = { smokeModeRequestId },
                acknowledgedMode = { smokeModeAckOverride },
                reportedMode = { S.dymTrybPracy.takeIf { S.hasData("dymTrybPracy") } },
                allowedModes = 0..1,
                clearOverride = { updateSmokeModeAckOverride(null) }
            )
        }
    }

    // ── tryb serwa: szybki widok po ACK + późniejsze uzgodnienie ze statusem ──
    internal fun servoModePresentation(): ServoModePresentation = presentServoMode(
        acknowledgedMode = servoModeAckOverride,
        reportedMode = S.tryb_serwa.takeIf { S.hasData("tryb_serwa") }
    )

    /** ACKed servo target is presentation-only until `/piec/status` reports its physical angle. */
    internal fun servoPositionPreview(axis: ServoPositionAxis): ServoPositionPreview? = when (axis) {
        ServoPositionAxis.KLAPA -> pendingKlapaPosition
        ServoPositionAxis.SYBEREK -> pendingSyberkaPosition
    }

    private fun recordAckedServoPosition(commandText: String) {
        val command = parseServoPositionCommand(commandText) ?: return
        // [0.31.118] procent -> kąt w zakresie roboczym (centrala 3.58.29): klapa 0..katMaxKlapy, syberek katMinSyberka..90
        val preview = when (command.axis) {
            ServoPositionAxis.KLAPA -> command.preview(SystemClock.elapsedRealtime(), 0, S.klapaMaxDeg())
            ServoPositionAxis.SYBEREK -> command.preview(SystemClock.elapsedRealtime(), S.syberekMinDeg(), 90)
        }
        when (command.axis) {
            ServoPositionAxis.KLAPA -> pendingKlapaPosition = preview
            ServoPositionAxis.SYBEREK -> pendingSyberkaPosition = preview
        }
        // Both the dashboard tile and the open servo sheet consume this revision.
        S.bump()
        scope.launch {
            delay(SERVO_POSITION_PREVIEW_TIMEOUT_MS)
            if (servoPositionPreview(command.axis) == preview) {
                when (command.axis) {
                    ServoPositionAxis.KLAPA -> pendingKlapaPosition = null
                    ServoPositionAxis.SYBEREK -> pendingSyberkaPosition = null
                }
                S.bump()
            }
        }
    }

    private fun reconcileAckedServoPositions() {
        val now = SystemClock.elapsedRealtime()
        pendingKlapaPosition?.let { preview ->
            val reported = S.klapa.takeIf { S.hasData("klapa") && it in 0..180 }
            if (!shouldKeepServoPositionPreview(preview, reported, now)) pendingKlapaPosition = null
        }
        pendingSyberkaPosition?.let { preview ->
            val reported = S.syberka.takeIf { S.hasData("syberka") && it in 0..90 }
            if (!shouldKeepServoPositionPreview(preview, reported, now)) pendingSyberkaPosition = null
        }
    }

    private fun updateServoModeAckOverride(mode: Int?) {
        val valid = mode?.takeIf { it in 1..3 }
        if (servoModeAckOverride == valid) return
        servoModeAckOverride = valid
        // Dashboard tiles and the open sheet subscribe to this revision as well.
        S.bump()
    }

    /**
     * Po dodatnim ACK pokazuje wybrany tryb od razu (status centrali nadchodzi rzadziej),
     * ale NIE trzyma na ekranie „oczekuję" bez końca.
     *
     * [0.31.59] Poprawka zgłoszenia „wisi na oczekuję na świeży odczyt":
     *  - czekamy na ŚWIEŻY ODCZYT, a nie na to, żeby status podał dokładnie żądany
     *    tryb (centrala jest nadrzędna i może sama wybrać inny — np. bezpieczny),
     *  - każde wyjście z funkcji zdejmuje toast „wait" (wcześniej zostawał na ekranie),
     *  - limit 10 s zamiast 30 s; potem uczciwy komunikat z tym, co raportuje centrala.
     */
    fun setServoMode(mode: Int) {
        if (mode !in 1..3) return
        val requestId = ++servoModeRequestId
        updateServoModeAckOverride(null)
        scope.launch {
            var waitToastId = 0L
            // [0.31.60] Punkt odniesienia dla „świeżości": znacznik ostatniego udanego
            // odczytu statusu SPRZED wysłania komendy. Bez tego „świeży odczyt" nie ma
            // z czym się porównać (w 0.31.59 brakowało tej deklaracji i się nie kompilowało).
            val statusStampBefore = lastFetchTs
            servoModeCommandMutex.lock()
            val acknowledged = try {
                if (requestId != servoModeRequestId) false
                else sendAwait("ustaw trybSerwa $mode") {
                    // Apply the UI-only ACK presentation before the post-ACK RTDB refresh,
                    // which can be delayed by a routine poll or the controller's 15 s status cadence.
                    if (requestId == servoModeRequestId) {
                        updateServoModeAckOverride(mode)
                        if (servoModePresentation().awaitingStatus) {
                            waitToastId = showToastTracked(
                                "SERWO",
                                "Sterownik przyjął tryb — czekam na najbliższy odczyt statusu.",
                                "wait"
                            )
                        }
                    }
                }
            } finally {
                servoModeCommandMutex.unlock()
            }

            // Każda ścieżka MUSI zdjąć toast „wait" — inaczej wisi na ekranie bez końca.
            if (requestId != servoModeRequestId) {
                clearToast(waitToastId)
                return@launch
            }
            if (!acknowledged) {
                updateServoModeAckOverride(null)
                clearToast(waitToastId)
                return@launch
            }
            if (!servoModePresentation().awaitingStatus) {
                updateServoModeAckOverride(null)
                clearToast(waitToastId)
                return@launch
            }

            // Punkt odniesienia: co centrala raportowała w chwili ACK. Czekamy, aż to
            // się ZMIENI (albo na żądany tryb) — porównywanie do wartości z chwili ACK
            // chroni przed uznaniem starego snapshotu za świeży.
            val reportedAtAck = if (S.hasData("tryb_serwa")) S.tryb_serwa else null
            val deadline = System.currentTimeMillis() + SERVO_MODE_STATUS_WAIT_MS
            while (isActive && requestId == servoModeRequestId && System.currentTimeMillis() < deadline) {
                val reportedNow = if (S.hasData("tryb_serwa")) S.tryb_serwa else null
                if (reportedNow == mode || reportedNow != reportedAtAck) break
                // Routine RTDB polling continues every 8 s; this waiter only reacts to
                // snapshots that already arrived — no extra status requests are made here.
                delay(250L)
            }
            if (requestId != servoModeRequestId) {
                clearToast(waitToastId)
                return@launch
            }

            updateServoModeAckOverride(null)
            val reported = if (S.hasData("tryb_serwa")) S.tryb_serwa else null
            val fresh = lastFetchTs != statusStampBefore
            fun nazwa(v: Int) = PiecState.TRYB_NAZWA[v] ?: v.toString()
            when {
                reported == mode ->
                    showToast("SERWO", "Status centrali potwierdził tryb: ${nazwa(mode)}.", "ok")
                reported != null ->
                    showToast(
                        "SERWO",
                        "Centrala raportuje tryb ${nazwa(reported)}, nie ${nazwa(mode)} — pokazuję stan z centrali.",
                        "warn"
                    )
                fresh ->
                    showToast("SERWO", "Świeży status nie zawiera trybu serwa — pokazuję ostatni odczyt.", "warn")
                else ->
                    showToast(
                        "SERWO",
                        "Brak świeżego statusu po ${SERVO_MODE_STATUS_WAIT_MS / 1000} s — pokazuję ostatni odczyt centrali.",
                        "warn"
                    )
            }
        }
    }

    /** Save the phone selection immediately, then send the same sound profile to the controller. */
    fun selectAlarmSound(kind: String, soundId: String) {
        val target = AlarmSoundSync.targetFor(kind) ?: return
        val normalizedSound = AlarmSoundSync.normalizeSoundId(soundId) ?: return
        val command = AlarmSoundSync.command(kind, normalizedSound) ?: return

        val requestId = AlarmSoundSync.rememberSelection(
            target, normalizedSound, SystemClock.elapsedRealtime()
        ) ?: return
        AlarmCenter.setSound(prefs, target.preferenceKind, normalizedSound)
        alarmUiTick++
        restartActivePhoneAlarmSound()

        scope.launch {
            val acknowledged = sendAwait(command)
            if (!acknowledged) {
                // A rejected command must not keep a stale optimistic value over the controller.
                AlarmSoundSync.clearPendingSelection(target, requestId)
                pollAwait(waitForInFlight = true)
            }
        }
    }

    private fun restartActivePhoneAlarmSound() {
        if (!S.hasAllData("dym_alarm", "alarm_ogrzewanie")) return
        if (!AlarmCenter.shouldLoopSound(prefs, S.dym_alarm, S.alarm_ogrzewanie)) return
        val kind = AlarmCenter.kindFor(S.dym_alarm, S.alarm_ogrzewanie)
        AlarmMonitorService.startAlarmLoop(ctx, AlarmCenter.sound(prefs, kind))
    }

    // ── polecenia; stan urządzenia zmienia się dopiero po ACK / odczycie ─────
    fun send(cmd: String) = scope.launch { sendAwait(cmd) }

    /**
     * [0.31.22] Bufor offline w centrali (firmware v3.54.0+).
     * `null` = firmware nie przysyła pola `spool_rt`, czyli jest starszy.
     */
    fun offlineBufferState(): Boolean? =
        if (!S.hasData("spool_rt")) null else S.spoolRt == 1

    /** Włącza/wyłącza bufor offline. Stan zmienia dopiero ACK + świeży status. */
    fun setOfflineBuffer(on: Boolean) {
        send(if (on) "spoolrt_wl" else "spoolrt_wyl")
    }

    /**
     * [0.31.64] Zapis historii na flash centrali (firmware v3.57.4+).
     * `null` = firmware nie przysyła pola `hist_fs`, czyli jest starszy.
     */
    fun histFsState(): Boolean? =
        if (!S.hasData("hist_fs")) null else S.histFs == 1

    /** Włącza/wyłącza dopisywanie hist_short.csv i hist_long.csv na flash. */
    fun setHistFs(on: Boolean) {
        send(if (on) "histfs_wl" else "histfs_wyl")
    }

    /** Usuwa oba pliki historii — centrala robi to przy najbliższym restarcie. */
    fun clearHistFiles() {
        send("histfs_czysc")
    }

    // ── [0.31.135] Logi panelu LCD (centrala 3.59.0+) ───────────────────────
    // Treść wysyłana przez panel pokojowy. Podgląd i przełącznik przez LAN —
    // to ten sam stan NVS, co przycisk w Telegramie (`/panel_log_wlacz`).
    var panelLogLoading by mutableStateOf(false)
    var panelLogInfo by mutableStateOf<PanelLogInfo?>(null)   // null = brak łączności / starsza centrala
    var panelLogText by mutableStateOf<String?>(null)         // null = podgląd nie był jeszcze pobierany
    var panelLogNote by mutableStateOf<String?>(null)          // komunikat błędu / wskazówka dla UI

    fun refreshPanelLog() = scope.launch {
        panelLogLoading = true
        val ip = S.ip.trim()
        try {
            val base = if (ip.isEmpty()) null else Rtdb.localControllerUrl(ip, "/api/panel-log-status")
            if (base == null) {
                panelLogInfo = null
                panelLogNote = if (ip.isEmpty())
                    "Centrala nie zgłosiła jeszcze adresu IP — poczekaj na pierwszy odczyt statusu."
                else
                    "Nieprawidłowy adres centrali (dozwolone tylko prywatne IPv4 10/8, 172.16/12, 192.168/16)."
            } else {
                val raw = try { Rtdb.panelLogStatus(ip) } catch (e: Exception) { null }
                val info = parsePanelLogStatus(raw)
                panelLogInfo = info
                panelLogText = try { Rtdb.panelLogLines(ip, 100) } catch (e: Exception) { null }
                panelLogNote = when {
                    raw == null -> "Nie udało się połączyć z centralą po LAN ($ip). Telefon musi być w tej samej sieci co centrala — albo centrala jest starsza niż 3.59.0."
                    info == null -> "Centrala odpowiedziała, ale nie rozumiem jej odpowiedzi (/api/panel-log-status)."
                    else -> null
                }
            }
        } finally {
            panelLogLoading = false
        }
    }

    fun setPanelLogSaving(on: Boolean) = scope.launch {
        panelLogLoading = true
        val ip = S.ip.trim()
        try {
            val base = if (ip.isEmpty()) null else Rtdb.localControllerUrl(ip, "/api/panel-log-toggle")
            if (base == null) {
                panelLogNote = "Brak prawidłowego adresu IP centrali — nie zmienię zapisu."
            } else {
                val raw = try { Rtdb.panelLogSetSaving(ip, on) } catch (e: Exception) { null }
                val applied = parsePanelLogToggle(raw)
                if (applied == null) {
                    panelLogNote = "Nie udało się zmienić ustawienia — sprawdź sieć LAN. Ten przełącznik jest ten sam, co w Telegramie."
                } else {
                    panelLogNote = null
                    showToast("Logi panelu", if (applied) "Zapis włączony" else "Zapis wyłączony", if (applied) "ok" else "warn")
                    addLog("PANEL_LOG", if (applied) "Włączono zapis logów panelu (apka)" else "Wyłączono zapis logów panelu (apka)", "info")
                }
                val fresh = try { Rtdb.panelLogStatus(ip) } catch (e: Exception) { null }
                fresh?.let { parsePanelLogStatus(it) }?.let { panelLogInfo = it }
            }
        } finally {
            panelLogLoading = false
        }
    }

    // ── [0.31.136] Zarządzanie plikami (centrala + panel) ───────────────────
    var filesOpBusy by mutableStateOf(false)
    var filesOpNote by mutableStateOf<String?>(null)   // błąd / wskazówka dla arkusza "Zarządzanie plikami"

    /** [0.31.136] Wyczyść logi centrali (RAM + log_a/log_b) — to samo, co Telegram „Wyczyść logi Flash". */
    fun clearCentralLogs() = scope.launch {
        filesOpBusy = true
        val ip = S.ip.trim()
        try {
            if (Rtdb.localControllerUrl(ip, "/api/log-clear") == null) {
                filesOpNote = "Brak prawidłowego adresu IP centrali (wymagane prywatne IPv4)."
                return@launch
            }
            val r = try { Rtdb.centralLogClear(ip) } catch (e: Exception) { null }
            if (parsePanelLogClear(r)) {
                filesOpNote = null
                showToast("Logi centrali", "Logi centrali wyczyszczone", "ok")
                addLog("LOGS", "Wyczyszczono logi centrali (apka)", "warn")
            } else {
                filesOpNote = "Nie udało się wyczyścić logów centrali (brak potwierdzenia)."
            }
        } finally {
            filesOpBusy = false
        }
    }

    /** [0.31.136] Usuń pojedynczy plik z LittleFS centrali (np. /log_krytyczny.txt). */
    fun deleteCentralFile(path: String) = scope.launch {
        filesOpBusy = true
        val ip = S.ip.trim()
        try {
            if (Rtdb.localControllerUrl(ip, "/api/fs-delete") == null) {
                filesOpNote = "Brak prawidłowego adresu IP centrali."
                return@launch
            }
            val (code, body) = try { Rtdb.fsDeleteFile(ip, path) } catch (e: Exception) { -1 to "" }
            filesOpNote = when (code) {
                200 -> {
                    showToast("Pliki", "Usunięto $path", "ok")
                    addLog("FILES", "Usunięto plik centrali $path (apka)", "warn")
                    null
                }
                404 -> "Plik $path nie istnieje (może już został usunięty)."
                409 -> "$path jest chroniony (aktywna historia / plik przejścia) — go nie ruszam."
                503 -> "Historia zablokowana po kontroli startu centrali — pliki celowo zachowane."
                else -> "Nie udało się usunąć $path (HTTP $code)."
            }
        } finally {
            filesOpBusy = false
        }
    }

    /** [0.31.136] PELNE kasowanie logów panelu: pliki + licznik odebranych porcji i sesja. */
    fun resetPanelLogs() = scope.launch {
        filesOpBusy = true
        val ip = S.ip.trim()
        try {
            if (Rtdb.localControllerUrl(ip, "/api/panel-log-reset") == null) {
                filesOpNote = "Brak prawidłowego adresu IP centrali."
                return@launch
            }
            val r = try { Rtdb.panelLogReset(ip) } catch (e: Exception) { null }
            if (parsePanelLogClear(r)) {
                filesOpNote = null
                showToast("Logi panelu", "Logi panelu wyczyszczone + licznik wyzerowany", "ok")
                addLog("PANEL_LOG", "Pełne kasowanie logów panelu (apka)", "warn")
                panelLogText = try { Rtdb.panelLogLines(ip, 100) } catch (e: Exception) { null }
                val fresh = try { Rtdb.panelLogStatus(ip) } catch (e: Exception) { null }
                fresh?.let { parsePanelLogStatus(it) }?.let { panelLogInfo = it }
            } else {
                filesOpNote = "Nie udało się skasować (pliki mogły zostać; pamięć wyzerowana)."
            }
        } finally {
            filesOpBusy = false
        }
    }

    fun clearPanelLogs() = scope.launch {
        panelLogLoading = true
        val ip = S.ip.trim()
        try {
            val base = if (ip.isEmpty()) null else Rtdb.localControllerUrl(ip, "/api/panel-log-clear")
            if (base == null) {
                panelLogNote = "Brak prawidłowego adresu IP centrali — nie wyczyszczę logów."
            } else {
                val raw = try { Rtdb.panelLogClear(ip) } catch (e: Exception) { null }
                if (!parsePanelLogClear(raw)) {
                    panelLogNote = "Nie udało się wyczyścić logów panelu (brak potwierdzenia)."
                } else {
                    panelLogNote = null
                    showToast("Logi panelu", "Logi panelu wyczyszczone", "ok")
                    addLog("PANEL_LOG", "Wyczyszczono logi panelu (apka)", "warn")
                    panelLogText = try { Rtdb.panelLogLines(ip, 100) } catch (e: Exception) { null }
                    val fresh = try { Rtdb.panelLogStatus(ip) } catch (e: Exception) { null }
                fresh?.let { parsePanelLogStatus(it) }?.let { panelLogInfo = it }
                }
            }
        } finally {
            panelLogLoading = false
        }
    }

    /** [0.31.135] Pełne logi panelu (bieżący + poprzedni) z centrali — do skopiowania do schowka. */
    suspend fun panelLogsFull(): String? {
        val ip = S.ip.trim()
        if (ip.isEmpty()) return null
        return try { Rtdb.panelLogDownload(ip) } catch (e: Exception) { null }
    }

    /**
     * Sends a command without mutating reported device state. Optional [onAck] is for a
     * transient UI acknowledgement only; the fresh RTDB snapshot remains authoritative.
     */
    private suspend fun sendAwait(cmd: String, onAck: (() -> Unit)? = null): Boolean {
        val command = cmd.trim()
        if (command.isEmpty()) return false
        // [0.31.57] Heartbeat podglądu ma się wstrzymać, dopóki idzie prawdziwa komenda.
        lastUserCommandMs = SystemClock.elapsedRealtime()
        // [0.31.58] Komenda to też „dowód obecności" — bez tego wysłanie polecenia
        // nie przedłużałoby podglądu, gdy heartbeat akurat stoi z powodu ciszy.
        lastInteractionMs = lastUserCommandMs
        val sensitive = CommandRedactor.isSensitive(command)
        val commandLabel = CommandRedactor.forDisplay(command)
        if (!connected) {
            showToast(commandLabel, "Brak połączenia z Firebase — polecenia nie wysłano", "err")
            addLog("CMD_ERR", "Nie wysłano polecenia — brak połączenia z Firebase", "warn")
            return false
        }

        val t0 = System.nanoTime()
        showToast(commandLabel, "Wysyłanie do sterownika…", "wait")
        addLog("CMD", "Wysyłanie: $commandLabel", "cmd")
        val cmdId = Rtdb.makeFireCmdId()
        return try {
            val ack = Rtdb.sendCommand(cmdId, command)
            val latency = ((System.nanoTime() - t0) / 1_000_000).toInt()
            if (Rtdb.lastCommandResent == command) {
                // [0.31.128 ZGUBIONA-KOMENDA] gniazdo /piec/cmd zostało skasowane/nadpisane zanim centrala
                // przeczytała komendę (remove poprzedniej komendy albo heartbeat) — poszła drugi raz.
                addLog("CMD_RETRY", "Komenda zgubiona w /piec/cmd (brak ACK, gniazdo puste) — wysłano ponownie: $commandLabel", "warn")
                Rtdb.clearCommandResent()
            }
            when {
                ack == null -> {
                    showToast(commandLabel, "Brak potwierdzenia sterownika — stan nie został zmieniony lokalnie", "warn")
                    addLog("ACK_WARN", "Brak potwierdzenia sterownika", "warn")
                    poll()
                    false
                }
                ack.ok -> {
                    showToast(commandLabel, "Potwierdzone przez sterownik (ACK, ${latency}ms)", "ok")
                    addLog("ACK", "ACK OK (${latency}ms): $commandLabel", "ack")
                    buzz()
                    recordAckedServoPosition(command)
                    onAck?.invoke()
                    // Pierwszy odczyt może jeszcze wyprzedzić zapis statusu ESP32 po ACK.
                    // Zrób snapshot od razu, a dla komend zmieniających kafelki dociągnij
                    // drugi po cyklu publikacji statusu sterownika (~3 s po przyjęciu komendy).
                    pollAwait(waitForInFlight = true)
                    if (commandChangesDashboardState(command)) {
                        delay(3_250L)
                        pollAwait(waitForInFlight = true)
                        val servoAxis = parseServoPositionCommand(command)?.axis
                        if (servoAxis != null && servoPositionPreview(servoAxis) != null) {
                            // Ruch serwa jest nieblokujący; jeśli pierwszy status zapisał się
                            // w trakcie ruchu, sprawdź jeszcze raz jego końcową pozycję.
                            delay(3_250L)
                            pollAwait(waitForInFlight = true)
                        }
                    }
                    true
                }
                else -> {
                    val errorText = if (sensitive) "Sterownik odrzucił konfigurację Telegrama."
                        else "Sterownik odrzucił polecenie: ${ack.error}"
                    showToast(commandLabel, errorText, "err")
                    addLog("NACK", if (sensitive) "Odrzucono poufną konfigurację Telegrama"
                        else "Odrzucone (${ack.error}): $commandLabel", "err")
                    false
                }
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            val errorText = if (sensitive) "Błąd wysyłki poufnego polecenia"
                else "Błąd wysyłki: ${e.message ?: "brak"}"
            showToast(commandLabel, errorText, "err")
            addLog("CMD_ERR", errorText, "err")
            false
        }
    }

    // ── pogoda ──────────────────────────────────────────────────────────────
    // ── pogoda (TYLKO prawdziwe Open-Meteo — zero symulacji) ────────────────
    private fun currentWeatherKey() = WeatherRequestKey(
        prefs.get(Prefs.K_LAT) ?: "51.066389",
        prefs.get(Prefs.K_LON) ?: "21.509167",
        weatherDays
    )

    /** Odtwarzamy ostatnią odpowiedź, aby ponowne uruchomienie nie zerowało licznika 30 min. */
    private fun restoreWeatherCache() {
        val key = currentWeatherKey()
        val nowWall = System.currentTimeMillis()
        val entry = WeatherCache.decode(prefs.get(Prefs.K_WEATHER_CACHE), key, nowWall) ?: return
        val restored = Weather.parseCached(entry.raw, key.days) ?: return
        weather = restored
        lastWeatherSuccessKey = key
        lastWeatherSuccessElapsed = SystemClock.elapsedRealtime() - (nowWall - entry.savedAtMs)
        rememberForecastTemp(restored.current.temp, entry.savedAtMs, restored.current.humidity, restored.current.feelsLike)
    }

    fun refreshWeather(force: Boolean, announce: Boolean = false): Job {
        // Wywołania podczas tego samego pobierania mogą skorzystać z jego wyniku.
        val observedCount = weatherRefreshGate.completedCount
        return scope.launch {
            weatherMutex.withLock {
                val key = currentWeatherKey()
                if (weatherRefreshGate.completedForSince(key, observedCount) &&
                    (!weatherRefreshGate.lastSuccess || (weather != null && lastWeatherSuccessKey == key))) {
                    if (announce) {
                        if (weatherRefreshGate.lastSuccess) showToast("Pogoda", "Dane pogodowe zaktualizowane", "ok")
                        else showToast("Pogoda", if (weather == null) "Brak połączenia z Open-Meteo" else "Brak połączenia — pokazuję ostatnie dane", "err")
                    }
                    return@withLock
                }
                if (!WeatherFreshness.shouldRefresh(
                        force = force, hasData = weather != null, sameKey = lastWeatherSuccessKey == key,
                        lastSuccessMs = lastWeatherSuccessElapsed, nowMs = SystemClock.elapsedRealtime()
                    )) return@withLock
                weatherBusy = true
                try {
                    val real = Weather.fetch(http, key.lat, key.lon, key.days)
                    weatherRefreshGate.complete(key, real != null)
                    // Nie nadpisuj pogody danymi poprzedniej lokalizacji / zakresu.
                    if (key != currentWeatherKey()) return@withLock
                    weatherRefreshFailed = real == null
                    if (real != null) {
                        weather = real.data
                        lastWeatherSuccessKey = key
                        lastWeatherSuccessElapsed = SystemClock.elapsedRealtime()
                        try {
                            prefs.set(Prefs.K_WEATHER_CACHE, WeatherCache.encode(key, real.raw, System.currentTimeMillis()))
                        } catch (e: Exception) { /* brak cache nie blokuje odczytu */ }
                        rememberForecastTemp(real.data.current.temp, System.currentTimeMillis(), real.data.current.humidity, real.data.current.feelsLike)
                        S.bump()
                        if (announce) showToast("Pogoda", "Dane pogodowe zaktualizowane", "ok")
                    } else if (announce) {
                        showToast("Pogoda", if (weather == null) "Brak połączenia z Open-Meteo" else "Brak połączenia — pokazuję ostatnie dane", "err")
                    }
                    solar.estimateForecastGain(weather?.hourly ?: emptyList())
                } finally {
                    weatherBusy = false
                }
            }
        }
    }

    /** Zakres studia pogody (W_RANGES w HTML): zmiana dni = refetch + przerys. */
    @JvmName("hmiSetWeatherDays")
    fun setWeatherDays(d: Int) {
        if (weatherDays == d) return
        weatherDays = d
        refreshWeather(true)
    }

    /** Eksport archiwum solarnego do CSV (Pobrane) — jak `SolarAnalytics.exportCsv`. */
    fun exportSolarCsv() = scope.launch {
        if (!solar.hasSamples) {
            showToast("Solar", "Brak rzeczywistych próbek do eksportu", "warn")
            return@launch
        }
        try {
            val csv = solar.csv()
            val name = solar.fileName()
            val where = withContext(kotlinx.coroutines.Dispatchers.IO) {
                if (android.os.Build.VERSION.SDK_INT >= 29) {
                    val cv = android.content.ContentValues().apply {
                        put(android.provider.MediaStore.Downloads.DISPLAY_NAME, name)
                        put(android.provider.MediaStore.Downloads.MIME_TYPE, "text/csv")
                    }
                    val u = ctx.contentResolver.insert(
                        android.provider.MediaStore.Downloads.EXTERNAL_CONTENT_URI, cv
                    ) ?: throw java.io.IOException("MediaStore odmówił")
                    ctx.contentResolver.openOutputStream(u)?.use { it.write(csv.toByteArray(Charsets.UTF_8)) }
                        ?: throw java.io.IOException("zapis niemożliwy")
                    "Pobrane/$name"
                } else {
                    @Suppress("DEPRECATION")
                    val dir = ctx.getExternalFilesDir(android.os.Environment.DIRECTORY_DOCUMENTS)
                        ?: throw java.io.IOException("brak katalogu")
                    java.io.File(dir, name).writeText(csv, Charsets.UTF_8)
                    "Dokumenty/$name"
                }
            }
            showToast("Solar", "Zapisano $where", "ok")
            addLog("SOLAR", "Eksport CSV: $where", "info")
        } catch (e: Exception) {
            showToast("Solar", "Eksport nieudany: ${e.message}", "err")
        }
    }

    fun setWeatherLocation(lat: String, lon: String) {
        prefs.set(Prefs.K_LAT, lat); prefs.set(Prefs.K_LON, lon)
        refreshWeather(true)
    }

    // ── historia telemetrii ─────────────────────────────────────────────────
    /** Znacznik ostatniego pobrania — chroni przed serią identycznych żądań. */
    private var historyLoadedElapsed = 0L
    private var historyLoadedRange = -1
    private var historyJob: Job? = null

    /** [0.31.61] Czytelny czas etapu do dziennika: „340 ms" albo „1,8 s". */
    private fun fmtMs(ms: Long): String =
        if (ms < 1000L) "$ms ms" else String.format(java.util.Locale.US, "%.1f s", ms / 1000.0)

    /**
     * Wczytuje historię dla zakresu [sec].
     *
     * [force] pomija 60-sekundową blokadę — używają jej przycisk odświeżania
     * i jawna zmiana zakresu. Zwykłe wejście na Wykresy korzysta z pamięci
     * telefonu, więc przełączanie zakładek nie generuje transferu.
     * Poprzednie pobranie jest anulowane.
     *
     * [0.31.61] Kolejność etapów jest teraz taka, żeby wykres był widoczny jak
     * najszybciej: pamięć → (pokazanie wykresu) → sieć → zapis → archiwum pieca.
     */
    fun loadRange(sec: Int, force: Boolean = false) {
        val nowElapsed = SystemClock.elapsedRealtime()
        val upToDate = !force && sec == historyLoadedRange && telemetry.isNotEmpty() &&
            historyLoadedElapsed > 0L && nowElapsed - historyLoadedElapsed < HISTORY_MIN_INTERVAL_MS
        rangeSec = sec
        if (upToDate) return
        historyLoadedElapsed = nowElapsed
        historyLoadedRange = sec
        historyJob?.cancel()
        historyJob = scope.launch {
        chartLoading = true
        try {
            rangeSec = sec
            val rangeName = when (sec) {
                6 * 3600 -> "6h"; 24 * 3600 -> "24h"; 7 * 86400 -> "7d"; else -> "30d"
            }
            val nowMs = System.currentTimeMillis()
            val fromMs = nowMs - sec * 1000L

            // 1) Pamięć telefonu: co już mamy i czego brakuje.
            chartStatus = "Czytam pamięć telefonu…"
            val tCacheStart = SystemClock.elapsedRealtime()
            val plan = telCache.plan(fromMs, nowMs)
            val cacheMs = SystemClock.elapsedRealtime() - tCacheStart

            // [0.31.61 NATYCHMIAST] Wykres z pamięci pokazujemy OD RAZU — zanim
            // polecimy do Firebase, przepiszemy plik pamięci i zapytamy archiwum
            // centrali. Do 0.31.60 użytkownik czekał na SUMĘ tych etapów (~6 s
            // przy 24 H): pamięć + sieć + zapis + do 2 s na piec.
            var shownFromCache = false
            if (plan.cached.isNotEmpty()) {
                telemetry = plan.cached
                chartPoints = plan.cached.size
                chartLive = emptyList()
                appendLiveFeed()
                shownFromCache = true
                chartStatus = "Z pamięci telefonu — dociągam nowe dane…"
            }

            // Archiwum centrali w domu — tylko 6h/24h i tylko w domowej sieci.
            // [0.31.61] Pytamy o nie ZAWSZE (dane z pieca bywają tylko tam), ale
            // czekamy na nie dopiero PO pokazaniu wykresu z pamięci — dlatego nie
            // blokuje ono pierwszego rysowania tak jak do 0.31.60.
            // [0.31.46] Dla 7/30 dni NIE pytamy wcale: wynik i tak byl odrzucany
            // (warunek useEsp), a samo czekanie na nieodpowiadajacy piec kosztowalo
            // do 6 s przy KAZDYM wejsciu w wykresy.
            val espIp = S.ip.trim()
            val espTask = if (espIp.isNotEmpty() && sec <= 24 * 3600) async {
                try { Rtdb.fetchEspHistory(espIp) } catch (e: Exception) { null }
            } else null

            // 2) Chmura: wyłącznie brakujące przedziały (przy pustej pamięci — całe okno).
            val fetched = ArrayList<TelemPoint>()
            val confirmedEmpty = ArrayList<LongRange>()
            val tNetStart = SystemClock.elapsedRealtime()
            if (connected && plan.missing.isNotEmpty()) {
                plan.missing.forEachIndexed { idx, seg ->
                    chartStatus = when {
                        plan.missing.size == 1 && idx == 0 && plan.cached.isEmpty() ->
                            "Pobieranie historii ($rangeName) z bazy Firebase…"
                        plan.missing.size == 1 ->
                            "Pobieranie brakujących danych ($rangeName) — dociągam tylko nowe…"
                        else ->
                            "Pobieranie brakujących danych (${idx + 1}/${plan.missing.size})…"
                    }
                    val res = try {
                        Rtdb.fetchWindow(seg.first / 1000L, seg.last / 1000L)
                    } catch (e: Exception) {
                        null
                    }
                    if (res != null) {
                        fetched.addAll(res.points)
                        // „Tu pusto" zapamiętujemy TYLKO po udanym pobraniu.
                        if (res.complete) confirmedEmpty.addAll(telCache.emptyParts(seg, res.points))
                    } else {
                        // Choć jedno zapytanie padło — nie twierdzimy, że luka jest pusta,
                        // ale to, co przyszło, i tak zapisujemy.
                        Unit
                    }
                }
            }
            val tNet = SystemClock.elapsedRealtime() - tNetStart
            val tStoreStart = SystemClock.elapsedRealtime()
            if (fetched.isNotEmpty() || confirmedEmpty.isNotEmpty()) {
                telCache.store(fetched, confirmedEmpty)
            }
            val storeMs = SystemClock.elapsedRealtime() - tStoreStart

            // 3) Pamięć + świeżo dociągnięte próbki (klucz = znacznik czasu).
            val byTs = LinkedHashMap<Long, TelemPoint>()
            plan.cached.forEach { byTs[it.ts] = it }
            fetched.forEach { byTs[it.ts] = it }
            val cloudPts = byTs.values.sortedBy { it.ts }

            // 4) Archiwum centrali (maks. 6 s — poza domem i tak nie odpowie).
            val esp = espTask?.let {
                try { withTimeoutOrNull(2_000) { it.await() } } catch (e: Exception) { null }
            }
            val useEsp = esp != null && sec <= 24 * 3600 && esp.isNotEmpty()
            val merged = combineCloudAndEsp(cloudPts, if (useEsp) esp!! else emptyList())

            // [0.31.61] Czasy etapów idą do dziennika (arkusz TERMINAL), więc przy
            // kolejnym „długo się ładuje" wiadomo, który etap faktycznie zjada czas.
            // Na ekranie nic dodatkowego nie wisi.
            addLog(
                "WYKRESY",
                "$rangeName: pamięć ${fmtMs(cacheMs)} · sieć ${fmtMs(tNet)} · " +
                    "zapis ${fmtMs(storeMs)} · punktów ${merged.size}" +
                    (if (shownFromCache) " · wykres z pamięci od razu" else ""),
                "info"
            )

            if (merged.isNotEmpty()) {
                chartLive = emptyList()
                telemetry = merged
                chartPoints = merged.size
                // Historia może kończyć się przed ostatnim odczytem statusu (np. po
                // rozpaleniu) — dołączamy świeży pomiar ESP32 bez czekania na polling.
                appendLiveFeed()
                // [0.31.62] Zapamiętaj wynik w pamięci PROCESU — po odtworzeniu
                // aktywności wykres rysuje się bez czytania dysku i bez sieci.
                AppRuntime.lastTelemetry = merged
                AppRuntime.lastLive = chartLive
                AppRuntime.lastRangeSec = sec
                AppRuntime.lastLoadedAtMs = SystemClock.elapsedRealtime()
                return@launch
            }

            telemetry = emptyList()
            chartPoints = 0
            chartLive = emptyList()
            chartStatus = if (connected) "Brak próbek telemetrii dla wybranego zakresu"
                else "Zaloguj się do Firebase, aby pobrać historię telemetrii"
        } finally {
            // Linijka „Pobieranie historii…" znika zawsze — także po błędzie sieci.
            chartLoading = false
        }
    }
    }

    /**
     * [v0.31.33 ESP-HISTORY] Łączy chmurę z lokalnym archiwum centrali.
     * Klucz to znacznik czasu — ta sama próbka z obu źródeł nie dubluje się.
     * Próbki obecne WYŁĄCZNIE w centrali dostają ujemny `seq`, żeby dało się je
     * policzyć i pokazać użytkownikowi, ile danych nie dotarło do chmury.
     */
    private fun combineCloudAndEsp(cloud: List<TelemPoint>, esp: List<TelemPoint>): List<TelemPoint> {
        if (esp.isEmpty()) return cloud
        val byTs = LinkedHashMap<Long, TelemPoint>()
        cloud.forEach { byTs[it.ts] = it }
        var missing = 0L
        esp.forEach { p ->
            if (byTs.containsKey(p.ts)) return@forEach
            byTs[p.ts] = p.copy(seq = -(++missing))
        }
        return byTs.values.sortedBy { it.ts }
    }

    /** Dokleja wyłącznie odczyt z właśnie zakończonego, udanego pollingu Firebase. */
    fun appendLiveFeed() {
        if (page != 1 || !isFbFresh || !S.online || lastFetchTs <= 0L) return
        if (chartLive.lastOrNull()?.ts == lastFetchTs) return
        var simMask = 0L
        fun value(key: String, simKey: String, channel: Int, v: Double): Double? {
            val value = v.takeIf { S.hasData(key) && it.isFinite() } ?: return null
            if (S.symAktywna(simKey)) simMask = simMask or (1L shl channel)
            return value
        }
        fun servoValue(key: String, simKey: String, channel: Int, degrees: Int, maxDegrees: Int): Double? {
            if (!S.hasData(key) || degrees !in 0..maxDegrees) return null
            if (S.symAktywna(simKey)) simMask = simMask or (1L shl channel)
            return degrees * 100.0 / maxDegrees
        }
        val regLive = S.hasData("zd") && S.trybRegSerw >= 1   // [0.31.124] 1 = zdarzeniowy, 2 = PI na powietrzu (3.58.34)
        val regMoved = S.hasData("zd") && liveZdRuchy >= 0 && S.zdRuchy > liveZdRuchy
        if (S.hasData("zd")) liveZdRuchy = S.zdRuchy
        val p = TelemPoint(
            ts = lastFetchTs, seq = chartLive.size.toLong() + 1,
            t_zewn = value("t_zewn", "zewn", 0, S.t_zewn),
            // Dodatkowe temperatury są niezależne od symulacji Zew 1.
            t_zewn_2 = S.t_zewn_2.takeIf { S.hasData("t_zewn_2") && it.isFinite() },
            // [0.31.120] Regulator zdarzeniowy ze statusu "zd" (centrala ≥ 3.58.33): wartości tylko przy regulatorze WŁ,
            // ruch = licznik ruchów wzrósł od poprzedniego punktu live.
            zd_tkor = S.zdTkor.takeIf { regLive && it.isFinite() },
            zd_tf = S.zdTf.takeIf { regLive && it.isFinite() },
            zd_pred = S.zdPred.takeIf { regLive && it.isFinite() },
            regMoveOn = if (S.hasData("zd")) regMoved else null,
            // [0.31.128] powietrze PI ze statusu "zd":{"u":..} (3.58.34) — tylko w trybie Ciągły PI
            zd_u = if (regLive && S.trybRegSerw == 2 && S.zdU in 0..100) S.zdU.toDouble() else null,
            t_bojler = value("t_bojler", "bojler", 1, S.t_bojler),
            t_ogrz = value("t_ogrz", "ogrz", 2, S.t_ogrz),
            t_ogrz_sr = value("t_ogrz_sr", "ogrz", 3, S.t_ogrz_sr),
            t_powrot = value("t_powrot", "ogrz_powrot", 4, S.t_powrot),
            t_panel = value("t_panel", "panel", 5, S.t_panel),
            t_pokoj = value("t_pokoj", "pokoj", 6, S.t_pokoj),
            t_trociny = value("t_trociny", "ogrz_trociny", 7, S.t_trociny),
            wilgotnosc = value("wilgotnosc", "wilgotnosc", 8, S.wilgotnosc),
            cisnienie = value("cisnienie", "cisnienie", 9, S.cisnienie),
            dym = value("dym", "dym", 10, S.dym),
            klapa = servoValue("klapa", "klapa", 11, S.klapa, 180),
            syberka = servoValue("syberka", "syberka", 12, S.syberka, 90),
            sim = simMask,
            isLive = true,
            pumpOn = S.pompa.takeIf { S.hasData("pompa") },
            mixerOn = S.mieszadlo.takeIf { S.hasData("mieszadlo") }
        )
        if (p.hasValues()) chartLive = (chartLive + p).takeLast(240)
    }

    /** [0.31.120] Licznik ruchów regulatora przy poprzednim punkcie live (-1 = jeszcze nie widziano statusu "zd"). */
    private var liveZdRuchy = -1

    /**
     * [0.31.120] Pasmo „zadana ± histereza” regulatora serw do narysowania na wykresie temperatur
     * (ChartCanvas `regBand`); null, gdy status nie podał nastaw albo pasmo wyłączone w narzędziach wykresu.
     */
    fun regulatorBand(): Pair<Double, Double>? {
        if (!chartRegBand || !S.hasAllData("tempZadServo", "histerServo")) return null
        val zad = S.tempZadServo.toDouble(); val h = S.histerServo.toDouble()
        if (zad <= 0.0) return null
        return (zad - h) to (zad + h)
    }

    fun rangeLabel(): String = if (rangeSec <= 24 * 3600) "${rangeSec / 3600} h" else "${rangeSec / 86400} dni"

    /** `toggleSeries` z panelu: przełączenie nie może wyłączyć ostatniej serii. */
    fun toggleSeries(id: String) {
        val cat = activeCatalog()
        val on = cat.associate { it.id to (seriesOn[it.id] ?: it.on) }
        val now = !(on[id] ?: false)
        val next = on.toMutableMap().apply { this[id] = now }
        if (next.values.none { it }) return
        val selected = cat.firstOrNull { it.id == id }
        if (now && selected?.id?.startsWith("meteo_") == true) {
            // Meteorological curves use different units; keep one unit family per graph
            // so the axes stay truthful (e.g. wind/gusts together, cloud/humidity together).
            cat.filter { it.id.startsWith("meteo_") && it.group != selected.group }
                .forEach { seriesOn[it.id] = false }
        }
        seriesOn[id] = now
        saveChartPrefs()
    }

    /** `Tylko główna` / `Wszystkie` z arkusza „Wybór serii wykresu”. */
    fun seriesOnlyMain() {
        activeCatalog().forEachIndexed { i, s -> seriesOn[s.id] = (i == 0) }
        saveChartPrefs()
    }

    fun seriesAllOn() {
        val cat = activeCatalog()
        val weatherFamily = cat.firstOrNull { it.id.startsWith("meteo_") && (seriesOn[it.id] ?: it.on) }?.group
            ?: cat.firstOrNull { it.id.startsWith("meteo_") }?.group
        cat.forEach { seriesOn[it.id] = !it.id.startsWith("meteo_") || it.group == weatherFamily }
        saveChartPrefs()
    }

    /** `activeSeriesCatalog().filter(s => s.on)` — serie rysowane na wykresie. */
    fun catalogOn(): List<SeriesDef> = activeCatalog()
        .map { it.copy(on = seriesOn[it.id] ?: it.on) }
        .filter { it.on }

    // ── UI wykresów: etykiety i sterowanie (port funkcji renderujących) ─────
    /** Pobiera godzinowe dane Open-Meteo wstecz; zakres API kończy się na bieżącym dniu. */
    fun refreshChartWeatherHistory(force: Boolean = false): Job? {
        if (!chartGroupSelected("weather")) return null
        val lat = prefs.get(Prefs.K_LAT) ?: "51.066389"
        val lon = prefs.get(Prefs.K_LON) ?: "21.509167"
        val days = ((rangeSec + 86_399) / 86_400 + 1).coerceIn(1, 31)
        val key = "$lat|$lon|$days"
        if (!force && (chartWeatherHistorySuccessKey == key || chartWeatherHistoryRequestKey == key)) {
            return chartWeatherHistoryJob
        }
        chartWeatherHistoryJob?.cancel()
        chartWeatherHistoryRequestKey = key
        chartWeatherHistoryLoading = true
        chartWeatherHistoryFailed = false
        val job = scope.launch {
            try {
                val hours = Weather.fetchChartHistory(http, lat, lon, days)
                if (chartWeatherHistoryRequestKey != key) return@launch
                if (hours.isNullOrEmpty()) {
                    chartWeatherHistoryFailed = true
                } else {
                    chartWeatherHistory = hours
                    chartWeatherHistorySuccessKey = key
                }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                if (chartWeatherHistoryRequestKey == key) chartWeatherHistoryFailed = true
            } finally {
                if (chartWeatherHistoryRequestKey == key) {
                    chartWeatherHistoryRequestKey = null
                    chartWeatherHistoryLoading = false
                    chartWeatherHistoryJob = null
                }
            }
        }
        chartWeatherHistoryJob = job
        return job
    }

    /** Historia + próbki live w kolejności czasu, jak w wykresie WWW. */
    fun chartDataset(): List<TelemPoint> {
        // % serw na wykresie = % zakresu roboczego, jak na Dashboardzie.
        ChartSeries.klapaMaxDeg = S.klapaMaxDeg()
        ChartSeries.syberekMinDeg = S.syberekMinDeg()
        val allBase = mergeChartPoints(telemetry, chartLive)
        val now = System.currentTimeMillis()
        val start = now - rangeSec * 1000L
        // Clamp every chart mode to the selected interval, including telemetry-only views.
        // Previously only the weather merge applied this filter, so out-of-range local
        // archive points could stretch the X axis even when the user selected 6 H.
        val base = filterChartWindow(allBase, start, now)
        if (!chartGroupSelected("weather")) return base
        val weatherRows = Weather.chartHistoryWindow(chartWeatherHistory, start, now)
            .asSequence()
            .map { h ->
                TelemPoint(
                    ts = h.time, seq = 0L,
                    t_zewn = null, t_bojler = null, t_ogrz = null, t_ogrz_sr = null,
                    t_powrot = null, t_panel = null, t_pokoj = null, t_trociny = null,
                    wilgotnosc = null, cisnienie = null, dym = null, klapa = null, syberka = null,
                    meteoTemp = h.temp, meteoHumidity = h.humidity,
                    meteoWind = h.wind, meteoGust = h.windGusts,
                    meteoCloud = h.cloud, meteoPrecip = h.precip,
                    meteoPrecipProb = h.precipProb, meteoPressure = h.pressure, meteoUv = h.uv
                )
            }.toList()
        if (chartGroupMask == CHART_GROUP_WEATHER) return weatherRows
        if (weatherRows.isEmpty()) return base
        val merged = base.associateBy { it.ts }.toMutableMap()
        weatherRows.forEach { wx ->
            val old = merged[wx.ts]
            merged[wx.ts] = if (old == null) wx else old.copy(
                meteoTemp = wx.meteoTemp, meteoHumidity = wx.meteoHumidity,
                meteoWind = wx.meteoWind, meteoGust = wx.meteoGust,
                meteoCloud = wx.meteoCloud, meteoPrecip = wx.meteoPrecip,
                meteoPrecipProb = wx.meteoPrecipProb, meteoPressure = wx.meteoPressure, meteoUv = wx.meteoUv
            )
        }
        return merged.values.sortedWith(compareBy<TelemPoint> { it.ts }.thenBy { if (it.isLive) 1 else 0 }.thenBy { it.seq })
    }

    private fun chartGroupBit(group: String): Int = when (group) {
        "temp" -> CHART_GROUP_TEMPERATURE
        "servo" -> CHART_GROUP_SERVO
        "pump" -> CHART_GROUP_PUMP
        "weather" -> CHART_GROUP_WEATHER
        else -> 0
    }

    fun chartGroupSelected(group: String): Boolean {
        val bit = chartGroupBit(group)
        return bit != 0 && (chartGroupMask and bit) != 0
    }

    fun chartWeatherOnly(): Boolean = chartGroupMask == CHART_GROUP_WEATHER

    /** Grupy są niezależnymi filtrami; zostawiamy przynajmniej jedną zaznaczoną. */
    fun toggleChartGroup(group: String) {
        val bit = chartGroupBit(group)
        if (bit == 0) return
        val next = chartGroupMask xor bit
        if (next == 0) return
        chartGroupMask = next
        if (group == "weather" && (next and CHART_GROUP_WEATHER) != 0) refreshChartWeatherHistory()
        saveChartPrefs()
    }

    fun setRange(sec: Int) {
        rangeSec = sec
        saveChartPrefs()
        loadRange(sec, force = true)
        if (chartGroupSelected("weather")) refreshChartWeatherHistory()
    }

    // Wlasciwosc o tej samej nazwie generuje JVM-owy setChartMode — stqd "Platform declaration clash".
    @JvmName("hmiSetChartMode")
    fun setChartMode(v: String) { chartMode = v; saveChartPrefs() }
    // Wlasciwosc o tej samej nazwie generuje JVM-owy setChartStyle — stqd "Platform declaration clash".
    @JvmName("hmiSetChartStyle")
    fun setChartStyle(v: String) { chartStyle = v; saveChartPrefs() }
    // Wlasciwosc o tej samej nazwie generuje JVM-owy setChartGlitch — stqd "Platform declaration clash".
    @JvmName("hmiSetChartGlitch")
    fun setChartGlitch(v: Boolean) { chartGlitch = v; saveChartPrefs() }
    // Wlasciwosc o tej samej nazwie generuje JVM-owy setChartAlarmLines — stqd "Platform declaration clash".
    @JvmName("hmiSetChartAlarmLines")
    fun setChartAlarmLines(v: Boolean) { chartAlarmLines = v; saveChartPrefs() }
    @JvmName("hmiSetChartRegBand")
    fun setChartRegBand(v: Boolean) { chartRegBand = v; saveChartPrefs() }
    @JvmName("hmiSetChartRegAim")
    fun setChartRegAim(v: Boolean) { chartRegAim = v; saveChartPrefs() }
    @JvmName("hmiSetChartPumpTicks")
    fun setChartPumpTicks(v: Boolean) { chartPumpTicks = v; saveChartPrefs() }
    @JvmName("hmiSetChartPredShift")
    fun setChartPredShift(v: Boolean) { chartPredShift = v; saveChartPrefs() }

    /**
     * [0.31.122] Wyprzedzenie regulatora (min) do celownika i przesunięcia prognozy; 0 = brak danych / regulator WYŁ
     * (wtedy ChartCanvas niczego nie wydłuża). Pasmo nie jest wymagane — strzałka bez pasma ma kolor serii.
     */
    fun regulatorAheadMin(): Int =
        if (S.hasData("wyprzedzenieServo") && S.wyprzedzenieServo > 0) S.wyprzedzenieServo else 0

    /**
     * [0.31.123] Czy regulator ma jeszcze czym ruszyć: +1 = klapa i syberek na GÓRNEJ granicy zakresu
     * roboczego (nie da się już otworzyć), -1 = oba na DOLNEJ (nie da się domknąć), 0 = ma zapas lub brak odczytu.
     * Z pozycji serw w statusie (°) i zakresu roboczego centrali 3.58.29 (katMaxKlapy / katMinSyberka).
     * 01.12: od 16:32 klapa 36/36° i syberek 90/90°, a celownik dalej pisał „→ otworzy”.
     */
    fun regulatorRoom(): Int {
        if (!S.hasAllData("klapa", "syberka")) return 0
        val k = S.klapa; val s = S.syberka
        if (k !in 0..180 || s !in 0..90) return 0
        val kMax = S.klapaMaxDeg(); val sMin = S.syberekMinDeg()
        return when {
            k >= kMax - 1 && s >= 89 -> 1
            k <= 1 && s <= sMin + 1 -> -1
            else -> 0
        }
    }
    fun setAlarmLevel(k: String, v: Double) { alarmLevels = alarmLevels + (k to v); saveChartPrefs() }

    /** `chartZoom` 1…16 (zoom +/-1.3× w arkuszu narzędzi). */
    fun zoomChart(f: Float) { chartZoom = (chartZoom * f).coerceIn(1f, 16f) }
    fun resetChartView() { chartZoom = 1f; chartOffset = 1f }

    /** Rozmiar kompletnego datasetu, łącznie z godzinami prognozy pogody. */
    fun chartTotal(): Int = chartDataset().size

    private fun windowGeom(total: Int, zoom: Float): Pair<Int, Int> {
        val vis = maxOf(4, Math.round(total / maxOf(zoom, 0.01f)))
        return vis to maxOf(0, total - vis)
    }

    /** Biezace okno [start, end) + total — do paska pozycji pod wykresem. */
    fun chartWindow(): Triple<Int, Int, Int> {
        val total = chartTotal()
        if (total <= 0) return Triple(0, 0, 0)
        val (vis, maxStart) = windowGeom(total, chartZoom)
        val start = maxOf(0, minOf(maxStart, Math.round(maxStart * (1 - chartOffset))))
        return Triple(start, minOf(total, start + vis), total)
    }

    /** Zoom szczypaniem z kotwica w punkcie focusFrac (0..1 plotu). Okno 1:1
     * z buildChartView: start = maxStart·(1−offset) — jak w Piec.html. */
    fun pinchChart(factor: Float, focusFrac: Float) {
        val total = chartTotal()
        if (total < 5 || !factor.isFinite() || factor <= 0f) return
        val f = focusFrac.coerceIn(0f, 1f)
        val (vis, maxStart) = windowGeom(total, chartZoom)
        val start = maxOf(0, minOf(maxStart, Math.round(maxStart * (1 - chartOffset))))
        val anchor = start + f * maxOf(1, vis - 1)
        val z2 = (chartZoom * factor).coerceIn(1f, 16f)
        val (vis2, maxStart2) = windowGeom(total, z2)
        val start2 = maxOf(0, minOf(maxStart2, Math.round(anchor - f * maxOf(1, vis2 - 1))))
        chartZoom = z2
        chartOffset = if (maxStart2 > 0) 1f - start2.toFloat() / maxStart2 else 1f
    }

    /** Pan: dxFrac = ulamek szerokosci plotu (dx>0 w prawo — jak drag w HTML:
     * offset rosnie, tresc idzie za palcem). */
    fun panChart(dxFrac: Float) {
        if (!dxFrac.isFinite()) return
        chartOffset = (chartOffset + dxFrac / maxOf(chartZoom, 1f)).coerceIn(0f, 1f)
    }

    /** Pasek pod wykresem: przesuniecie okna o ulamek calego datasetu
     * (dx>0 = w strone nowszych, kciuk idzie za palcem). */
    fun seekChartBy(dStartFrac: Float) {
        val (start, _, total) = chartWindow()
        if (total < 5 || !dStartFrac.isFinite()) return
        val (_, maxStart) = windowGeom(total, chartZoom)
        if (maxStart <= 0) return
        chartOffset = 1f - (start + dStartFrac * total).coerceIn(0f, maxStart.toFloat()) / maxStart
    }

    /** Pasek pod wykresem: tap — srodek okna w miejsce tapa. */
    fun seekChartCentered(frac: Float) {
        val (_, _, total) = chartWindow()
        if (total < 5) return
        val (vis, maxStart) = windowGeom(total, chartZoom)
        if (maxStart <= 0) return
        chartOffset = 1f - (frac.coerceIn(0f, 1f) * total - vis / 2f).coerceIn(0f, maxStart.toFloat()) / maxStart
    }
    fun chartZoomStat(): String =
        if (chartZoom <= 1.01f) "1×" else String.format(java.util.Locale.US, "%.1f×", chartZoom)

    /** `#chartCurrentTitle` / `#chartCurrentMeta`. */
    fun chartTitle(): String {
        val groups = mutableListOf<String>()
        if (chartGroupSelected("temp")) groups += "TEMPERATURY"
        if (chartGroupSelected("servo")) groups += "SERWA"
        if (chartGroupSelected("pump")) groups += "POMPA / MIESZADŁO"
        if (chartGroupSelected("weather")) groups += "POGODA"
        return groups.joinToString(" + ").ifBlank { "WYKRES" }
    }

    fun chartMeta(): String {
        val hasTemp = chartGroupSelected("temp")
        val hasServo = chartGroupSelected("servo")
        val hasPump = chartGroupSelected("pump")
        return when {
            hasTemp && hasServo && hasPump -> "°C + % · POMPA: PRACA / STOP"
            hasTemp && hasServo -> "°C + % · KLAPA + SYBEREK"
            hasTemp && hasPump -> "°C · POMPA: PRACA / STOP"
            hasServo && hasPump -> "% · POMPA: PRACA / STOP"
            hasTemp -> "°C · WSPÓLNA OŚ"
            hasServo -> "% · KLAPA + SYBEREK"
            else -> "STAN · PRACA / STOP"
        }
    }

    fun fsTitle(): String = chartTitle() + " — PEŁNY EKRAN"
    fun fsSubtitle(): String = when {
        chartWeatherOnly() -> "Godzinowe wartości modelu Open-Meteo · do bieżącej godziny"
        rangeSec <= 24 * 3600 -> "Podgląd dobowy telemetryczny"
        else -> "Analiza wielodniowa"
    }

    /** Bieżący odczyt odpowiada grupie pompy, jeśli jest włączona; brak danych to stan nieznany. */
    fun chartNowStat(): String = when {
        chartGroupSelected("pump") -> {
            val pompa = when {
                !isFbFresh || !S.hasData("pompa") -> "pompa —"
                S.pompa -> "POMPA: PRACUJE"
                else -> "POMPA: STOI"
            }
            val miesz = when {
                !isFbFresh || !S.hasData("mieszadlo") -> "mieszadło —"
                S.mieszadlo -> "MIESZADŁO: PRACUJE"
                else -> "MIESZADŁO: STOI"
            }
            if (seriesOn["mieszadlo"] ?: true) "$pompa · $miesz" else pompa
        }
        chartGroupSelected("temp") -> if (S.symAktywna("ogrz")) "piec ~${fmt1(S.t_ogrz)}°C · SYM"
            else if (S.hasData("t_ogrz")) "piec " + fmt1(S.t_ogrz) + "°C" else "piec —"
        else -> if (S.hasData("klapa")) "klapa ${S.klapaPercent(S.klapa)}%" else "klapa —"
    }

    fun activeCatalog(): List<SeriesDef> = buildList {
        if (chartGroupSelected("temp")) addAll(ChartSeries.TEMP)
        if (chartGroupSelected("servo")) addAll(ChartSeries.SERVO)
        if (chartGroupSelected("pump")) addAll(ChartSeries.PUMP)
        if (chartGroupSelected("weather")) addAll(ChartSeries.WEATHER)
    }

    fun saveChartPrefs() {
        try {
            val o = JSONObject()
            o.put("groupMask", chartGroupMask).put("range", rangeSec)
            val t = JSONObject(); ChartSeries.TEMP.forEach { t.put(it.id, seriesOn[it.id] ?: it.on) }
            val s = JSONObject(); ChartSeries.SERVO.forEach { s.put(it.id, seriesOn[it.id] ?: it.on) }
            val p = JSONObject(); ChartSeries.PUMP.forEach { p.put(it.id, seriesOn[it.id] ?: it.on) }
            val w = JSONObject(); ChartSeries.WEATHER.forEach { w.put(it.id, seriesOn[it.id] ?: it.on) }
            o.put("tempOn", t).put("servoOn", s).put("pumpOn", p).put("weatherOn", w).put("regBand", chartRegBand)
            o.put("regAim", chartRegAim).put("pumpTicks", chartPumpTicks).put("predShift", chartPredShift)
            prefs.set(Prefs.K_CHART_PREFS, o.toString())
        } catch (e: Exception) { /* ignore */ }
    }

    private fun loadChartPrefs() {
        try {
            val raw = prefs.get(Prefs.K_CHART_PREFS) ?: return
            val p = JSONObject(raw)
            if (p.has("groupMask")) {
                val savedMask = p.optInt("groupMask", CHART_GROUP_TEMPERATURE) and CHART_GROUP_ALL
                chartGroupMask = if (savedMask != 0) savedMask else CHART_GROUP_TEMPERATURE
            } else if (p.has("focus")) {
                // Migracja starego trybu wyłącznego: indeks 2 był korelacją temperatur i serw.
                chartGroupMask = when (p.optInt("focus", 0)) {
                    1 -> CHART_GROUP_SERVO
                    2 -> CHART_GROUP_TEMPERATURE + CHART_GROUP_SERVO
                    3 -> CHART_GROUP_PUMP
                    else -> CHART_GROUP_TEMPERATURE
                }
            }
            if (p.has("range")) { val r = p.getInt("range"); if (r > 0) rangeSec = r }
            p.optJSONObject("tempOn")?.let { o -> for (k in o.keys()) seriesOn[k] = o.getBoolean(k) }
            p.optJSONObject("servoOn")?.let { o -> for (k in o.keys()) seriesOn[k] = o.getBoolean(k) }
            p.optJSONObject("pumpOn")?.let { o -> for (k in o.keys()) seriesOn[k] = o.getBoolean(k) }
            p.optJSONObject("weatherOn")?.let { o -> for (k in o.keys()) seriesOn[k] = o.getBoolean(k) }
            chartRegBand = p.optBoolean("regBand", true)
            chartRegAim = p.optBoolean("regAim", true)
            chartPumpTicks = p.optBoolean("pumpTicks", true)
            chartPredShift = p.optBoolean("predShift", false)
        } catch (e: Exception) { /* ignore */ }
    }

    private fun loadDashboardWidgets() {
        val raw = prefs.get(Prefs.K_DASH_WIDGETS)
        if (raw == null) {
            dashboardWidgets = TileDefs.DEFAULT_VISIBLE_IDS
            return
        }
        try {
            val allowed = TileDefs.TILES.map { it.id }.toSet()
            val stored = JSONArray(raw)
            val selected = linkedSetOf<String>()
            for (i in 0 until stored.length()) {
                stored.optString(i).takeIf { it in allowed }?.let(selected::add)
            }
            dashboardWidgets = selected
        } catch (e: Exception) {
            dashboardWidgets = TileDefs.DEFAULT_VISIBLE_IDS
        }
    }

    private fun loadDashboardWidgetOrder() {
        val canonical = TileDefs.TILES.map { it.id }
        val raw = prefs.get(Prefs.K_DASH_WIDGET_ORDER)
        if (raw == null) {
            dashboardWidgetOrder = canonical
            return
        }
        try {
            val allowed = canonical.toSet()
            val stored = JSONArray(raw)
            val order = linkedSetOf<String>()
            for (i in 0 until stored.length()) {
                stored.optString(i).takeIf { it in allowed }?.let(order::add)
            }
            canonical.forEach(order::add)
            dashboardWidgetOrder = order.toList()
        } catch (e: Exception) {
            dashboardWidgetOrder = canonical
        }
    }

    fun setDashboardWidgetEnabled(id: String, enabled: Boolean) {
        if (TileDefs.TILES.none { it.id == id }) return
        val next = dashboardWidgets.toMutableSet()
        if (enabled) next.add(id) else next.remove(id)
        dashboardWidgets = next
        prefs.set(Prefs.K_DASH_WIDGETS, JSONArray(next.toList()).toString())
    }

    fun moveDashboardWidget(draggedId: String, targetId: String) {
        val next = reorderTileWithinSection(dashboardWidgetOrder, TileDefs.TILES, draggedId, targetId)
        if (next == dashboardWidgetOrder) return
        dashboardWidgetOrder = next
        prefs.set(Prefs.K_DASH_WIDGET_ORDER, JSONArray(next).toString())
    }

    fun resetDashboardWidgets() {
        dashboardWidgets = TileDefs.DEFAULT_VISIBLE_IDS
        dashboardWidgetOrder = TileDefs.TILES.map { it.id }
        prefs.set(Prefs.K_DASH_WIDGETS, JSONArray(dashboardWidgets.toList()).toString())
        prefs.set(Prefs.K_DASH_WIDGET_ORDER, JSONArray(dashboardWidgetOrder).toString())
    }

    // (setLayoutMode usunięty z APK — przełącznik telefon/PC tylko w Piec.html.)

    // ── Telegram (przez centralę / Firebase — jak w panelu) ─────────────────
    var tgEnabled by mutableStateOf(false)
    var tgToken by mutableStateOf("")
    var tgChatId by mutableStateOf("")
    var wifiSaved by mutableStateOf<List<WifiNet>>(emptyList())
    var wifiLoading by mutableStateOf(false)
    var wifiScan by mutableStateOf<List<WifiNet>>(emptyList())
    var wifiBusy by mutableStateOf(false)
    /** `scanStatus` — tekst pod przyciskiem Skanuj. */
    var wifiScanStatus by mutableStateOf("Gotowy do skanowania")
    /** uczciwy komunikat w miejscu listy (brak centrali / brak wyniku) — zero wymyślonych SSID */
    var wifiScanNote by mutableStateOf<String?>(null)
    /** `wifiSavedNote` — gdy /api/wifi/list nie odpowiada. */
    var wifiSavedNote by mutableStateOf<String?>(null)

    init {
        tgToken = prefs.getSecret(Prefs.K_TG_TOKEN) ?: ""
        tgChatId = prefs.getSecret(Prefs.K_TG_CHAT) ?: ""
    }

    /** Raport Telegram nie wypełnia brakujących pól wartościami domyślnymi. */
    fun telegramReport(): String {
        fun deg(key: String, value: Double) = if (S.hasData(key) && value.isFinite()) fmt1(value) + "°C" else "—"
        val pump = if (S.hasData("pompa")) if (S.pompa) "🟢 PRACA" else "⚪ STOP" else "—"
        val pumpDesc = when {
            !S.hasData("wybor") -> "ustawienia niedostępne"
            S.wybor == 1 && S.hasAllData("czasOn", "czasOff") -> "Trociniak (${S.czasOn}m/${S.czasOff}m)"
            S.wybor == 2 && S.hasAllData("tempOn", "tempOff") -> "Kopciuch (ON: ${S.tempOn}°C, OFF: ${S.tempOff}°C)"
            S.wybor == 3 && S.hasData("tempOn") -> "Auto (start: ${S.tempOn}°C)"
            else -> "ustawienia niedostępne"
        }
        val servoMode = if (S.hasData("tryb_serwa")) PiecState.TRYB_NAZWA[S.tryb_serwa] ?: "—" else "—"
        val servo = if (S.hasAllData("tryb_serwa", "klapa", "syberka"))
            "Klapa ${S.klapaPercent(S.klapa)}% | Syberek ${S.syberekPercent(S.syberka)}% (Tryb: $servoMode)" else "—"
        val alarm = if (!S.hasAllData("dym_alarm", "alarm_ogrzewanie", "alarm_panel")) "BRAK DANYCH"
        else when {
            S.dym_alarm -> "🚨 ALARM DYMU"
            S.alarm_ogrzewanie -> "🚨 ALARM PRZEGRZANIA"
            S.alarm_panel -> "🚨 ALARM PANELU"
            else -> "BRAK (stan odczytany)"
        }
        val wifi = if (S.hasData("wifi_rssi")) "${S.wifi_rssi} dBm" else "—"
        return "🔥 *Sterownik C.O.* — Raport stanu\n" +
            "• *Piec:* ${deg("t_ogrz", S.t_ogrz)} | *Bojler:* ${deg("t_bojler", S.t_bojler)} | *Panel:* ${deg("t_panel", S.t_panel)} | *Zewn:* ${deg("t_zewn", S.t_zewn)}\n" +
            "• *Pompa:* $pump — $pumpDesc\n" +
            "• *Serwa:* $servo\n" +
            "• *Alerty:* $alarm\n" +
            "• *WiFi:* $wifi · IP: " + (if (S.hasData("ip")) S.ip else "—")
    }

    private fun fmt1(v: Double): String = if (v.isFinite()) String.format(java.util.Locale.US, "%.1f", v) else "—"

    fun tgSave(payload: JSONObject, okMsg: String) = scope.launch {
        val res = try {
            val (code, body) = Rtdb.postLocalController(S.ip, "/api/telegram/save", payload.toString())
            if (code == -2) false to "Adres centrali nie jest prywatnym adresem IPv4 — połączenie zablokowane."
            else {
                val response = try { JSONObject(body) } catch (e: Exception) { JSONObject() }
                when {
                    code in 200..299 && response.optBoolean("ok") -> true to okMsg
                    code < 0 -> false to "Nie udało się połączyć z centralą."
                    else -> false to "Błąd zapisu konfiguracji Telegrama (HTTP $code)."
                }
            }
        } catch (e: Exception) {
            false to "Nie udało się połączyć z centralą."
        }
        showToast("Telegram", res.second, if (res.first) "ok" else "err")
        if (res.first) {
            val tokenSaved = prefs.setSecret(Prefs.K_TG_TOKEN, payload.optString("token", tgToken))
            val chatSaved = prefs.setSecret(Prefs.K_TG_CHAT, payload.optString("chatId", tgChatId))
            if (!tokenSaved) prefs.remove(Prefs.K_TG_TOKEN)
            if (!chatSaved) prefs.remove(Prefs.K_TG_CHAT)
            if (!tokenSaved || !chatSaved) showToast(
                "Telegram", "Ustawienia zapisano w centrali, ale nie udało się zaszyfrować kopii lokalnej.", "err"
            )
        }
    }

    fun tgSendTest() {
        if (connected) {
            send("tg_test")
            return
        }
        scope.launch {
            val res = try {
                val (code, body) = Rtdb.postLocalController(S.ip, "/api/telegram/send", "")
                if (code == -2) false to "Adres centrali nie jest prywatnym adresem IPv4 — połączenie zablokowane."
                else {
                    val response = try { JSONObject(body) } catch (e: Exception) { JSONObject() }
                    when {
                        code in 200..299 && response.optBoolean("ok") -> true to "Raport wysłany — sprawdź czat operatora"
                        code < 0 -> false to "Nie udało się połączyć z centralą."
                        else -> false to "Nie wysłano raportu (HTTP $code)."
                    }
                }
            } catch (e: Exception) {
                false to "Nie udało się połączyć z centralą."
            }
            showToast("Telegram", res.second, if (res.first) "ok" else "err")
            if (res.first) addLog("TELEGRAM", "Wysłano testowy raport statusu instalacji", "info")
        }
    }

    // ── Wi-Fi (centrala ESP32) ───────────────────────────────────────────────
    fun wifiLoad() = scope.launch {
        wifiLoading = true
        wifiSavedNote = null
        val ip = S.ip.trim()
        val localUrlValid = Rtdb.localControllerUrl(ip, "/api/wifi/list") != null
        try {
            val arr = try { if (!localUrlValid) null else Rtdb.wifiList(ip) } catch (e: Exception) { null }
            wifiSavedNote = when {
                ip.isEmpty() -> "Brak adresu IP centrali — nie mogę pobrać listy zapisanych sieci."
                !localUrlValid -> "Nieprawidłowy adres centrali. Dozwolone jest tylko prywatne IPv4 (10/8, 172.16/12, 192.168/16)."
                arr == null -> "Nie udało się pobrać listy z http://$ip/api/wifi/list. Sprawdź połączenie telefonu z siecią centrali i dostępność endpointu w firmware."
                else -> null
            }
            if (arr != null) {
                wifiSaved = (0 until arr.length()).map { i ->
                    val o = arr.getJSONObject(i)
                    WifiNet(o.optString("ssid"), o.optBoolean("active"), o.optInt("rssi"), o.optBoolean("hasPass"))
                }
            }
        } finally {
            wifiLoading = false
        }
    }

    fun wifiScanStart() = scope.launch {
        wifiBusy = true
        wifiScan = emptyList(); wifiScanNote = null; wifiScanStatus = "Skanowanie…"
        val ip = S.ip.trim()
        if (ip.isEmpty()) {
            wifiBusy = false; wifiScanStatus = "Brak skanu"
            wifiScanNote = "Brak adresu IP centrali (pole ip w /piec/status) — nie mogę zapytać urządzenia o skan."
            return@launch
        }
        if (Rtdb.localControllerUrl(ip, "/api/wifi/scan/start") == null) {
            wifiBusy = false; wifiScanStatus = "Błędny adres centrali"
            wifiScanNote = "Żądanie zablokowano: centrala musi mieć prywatny adres IPv4 (10/8, 172.16/12, 192.168/16)."
            return@launch
        }
        val started = try { Rtdb.wifiScanStart(ip) } catch (e: Exception) { false }
        if (!started) {
            wifiBusy = false; wifiScanStatus = "Błąd skanu"
            wifiScanNote = "Nie udało się uruchomić skanowania pod http://" + ip +
                "/api/wifi/scan/start. Sprawdź połączenie telefonu z siecią centrali i dostępność endpointu w firmware."
            return@launch
        }
        var done: JSONObject? = null
        var i = 0
        while (i < 12 && done == null) {
            delay(1000); i++
            val j = try { Rtdb.wifiScanResult(ip) } catch (e: Exception) { null }
            if (j != null && j.optString("status") == "done") done = j
        }
        wifiBusy = false
        val d = done
        val arr = d?.optJSONArray("networks")
        if (arr != null) {
            wifiScanStatus = "Zakończono skanowanie"
            wifiScan = (0 until arr.length()).map { k ->
                val o = arr.getJSONObject(k)
                val known = o.optBoolean("known")
                // `hasPass: !!n.known` — dokładnie jak w `wifiScanResults.map(...)`
                WifiNet(o.optString("ssid"), false, o.optInt("rssi"), known, known)
            }
        } else {
            wifiScanStatus = "Skan nie zakończony"
            wifiScanNote = "Skan nie zwrócił wyniku w 12 s — sprawdź zasięg i wersję firmware centrali."
        }
    }

    fun wifiPick(net: WifiNet) {
        showToast("WiFi", "Wybrano sieć \"" + net.ssid + "\"", "ok")
    }

    fun wifiAdd(ssid: String, pass: String) = scope.launch {
        val s = ssid.trim()
        if (s.isEmpty()) { showToast("WiFi", "Podaj nazwę sieci (SSID)", "warn"); return@launch }
        val ipA = S.ip.trim()
        if (ipA.isEmpty()) { showToast("WiFi", "Brak IP centrali — sieć NIE zapisana", "err"); return@launch }
        if (Rtdb.localControllerUrl(ipA, "/api/wifi/add") == null) {
            showToast("WiFi", "Nieprawidłowy adres centrali — sieć NIE została wysłana", "err")
            return@launch
        }
        val j = try { Rtdb.wifiAdd(ipA, s, pass) } catch (e: Exception) { null }
        when {
            j != null && j.optBoolean("ok") -> {
                showToast("WiFi", "Zapisano sieć \"" + s + "\" w centrali", "ok")
                addLog("WIFI", "Dodano sieć: $s", "info")
                wifiLoad()
            }
            j != null -> showToast("WiFi", "Centrala odrzuciła: " + j.optString("error", "błąd"), "err")
            else -> showToast("WiFi", "Centrala nieosiągalna — sieć NIE zapisana", "err")
        }
    }

    fun wifiDelete(ssid: String) = scope.launch {
        val ipD = S.ip.trim()
        if (ipD.isEmpty()) { showToast("WiFi", "Brak IP centrali — sieć NIE usunięta", "err"); return@launch }
        if (Rtdb.localControllerUrl(ipD, "/api/wifi/delete") == null) {
            showToast("WiFi", "Nieprawidłowy adres centrali — operacja zablokowana", "err")
            return@launch
        }
        val j = try { Rtdb.wifiDelete(ipD, ssid) } catch (e: Exception) { null }
        when {
            j != null && j.optBoolean("ok") -> {
                showToast("WiFi", "Usunięto sieć \"" + ssid + "\" z centrali", "ok")
                addLog("WIFI", "Usunięto sieć: $ssid", "info")
                wifiLoad()
            }
            j != null -> showToast("WiFi", "Centrala odrzuciła: " + j.optString("error", "błąd"), "err")
            else -> showToast("WiFi", "Centrala nieosiągalna — sieć NIE usunięta", "err")
        }
    }

    /** `wifi-status-card` — nazwa aktywnej sieci (`S.wifi_ssid` lub lista z centrali). */
    fun wifiActiveSsid(): String {
        val cur = wifiSaved.firstOrNull { it.active }
        val fromState = S.wifi_ssid.trim()
        return when {
            cur != null && cur.ssid.isNotBlank() -> cur.ssid
            S.hasData("wifi_ssid") && fromState.isNotEmpty() -> fromState
            else -> "SSID nieodebrane z centrali"
        }
    }

    // ─────────────────────────  TERMINAL DIAGNOSTYCZNY (21 kategorii DLOG)  ─────────────────────────
    /** `_terminalState` z Piec.html:6060. */
    val terminalRaw = ArrayList<String>()
    val terminalDisplay = mutableStateListOf<String>()
    var termSeq by mutableIntStateOf(-1)
    var termLines by mutableIntStateOf(0)
    var termBytes by mutableLongStateOf(0L)
    var termGaps by mutableIntStateOf(0)
    var termChunks by mutableIntStateOf(0)
    var termPaused by mutableStateOf(false)
    var termOpened by mutableStateOf(false)
    var termStateKnown by mutableStateOf(false)
    var termCategoryBatchBusy by mutableStateOf(false)
    var termAutoOffAt by mutableLongStateOf(0L)
    var termLevel by mutableStateOf("INFO")
    var termStatus by mutableStateOf("Brak odebranych wpisów DLOG. Oczekiwanie na rzeczywiste dane sterownika.")
    var termStatusKind by mutableStateOf("")
    val termCats = mutableStateMapOf<String, Boolean>()
    private var terminalDlogJob: Job? = null
    /** Ostatnia interakcja z arkuszem terminala (`elapsedRealtime`). */
    private var terminalDlogLastTouch = 0L
    /** Czy odbiór DLOG został wstrzymany z powodu bezczynności. */
    private var terminalDlogIdleStopped = false
    private var terminalDlogUid = ""
    private var terminalDlogRoot = ""
    private var terminalDlogSession = ""
    private var terminalDlogCursor = -1

    init { DLOG_CATEGORIES.forEach { termCats[it] = true } }

    fun terminalFmtBytes(n: Long): String = when {
        n < 1024 -> "$n B"
        n < 1048576 -> String.format(java.util.Locale.US, "%.1f KB", n / 1024.0)
        else -> String.format(java.util.Locale.US, "%.2f MB", n / 1048576.0)
    }

    private fun terminalRender() {
        terminalDisplay.clear()
        terminalDisplay.addAll(terminalRaw.filter { termCats[terminalCategory(it)] != false })
    }

    fun terminalAppend(line: String, bytes: Int = line.length + 1, seq: Int? = null) {
        if (seq != null && seq > termSeq) {
            if (termSeq >= 0 && seq > termSeq + 1) termGaps += seq - termSeq - 1
            termSeq = seq
        }
        line.replace("\r", "").split("\n").let { parts ->
            val p = if (parts.lastOrNull() == "" && parts.size > 1) parts.dropLast(1) else parts
            terminalRaw.addAll(p)
            termLines += p.size
        }
        termBytes += bytes
        termChunks++
        while (terminalRaw.size > 3500) terminalRaw.removeAt(0)
        terminalRender()
    }

    /** `terminalLineCategory(line)` — tag z `tag=` lub `[TAG]`, else SYSTEM. */
    fun terminalCategory(line: String): String {
        val m = Regex("(?:^|\\s)tag=([A-Za-z0-9_-]+)", RegexOption.IGNORE_CASE).find(line)
            ?: Regex("\\[([A-Za-z0-9_-]+)\\]", RegexOption.IGNORE_CASE).find(line)
        return m?.groupValues?.get(1)?.uppercase() ?: "SYSTEM"
    }

    /** klasa koloru linii (`terminalLineHtml`): lvl=ERR/WARN/INFO/DEBUG/TRACE. */
    fun terminalLineClass(line: String): String {
        val m = Regex("(?:lvl=|level=)(ERR|WARN|INFO|DEBUG|TRACE)", RegexOption.IGNORE_CASE).find(line)
        if (m != null) return "t-" + m.groupValues[1].lowercase()
        return when {
            Regex("\blvl=ERR\b|\bERROR\b|\bBLAD\b", RegexOption.IGNORE_CASE).containsMatchIn(line) -> "t-err"
            Regex("\blvl=WARN\b|\bWARNING\b|\bOSTRZEZENIE\b", RegexOption.IGNORE_CASE).containsMatchIn(line) -> "t-warn"
            Regex("\blvl=DEBUG\b|\bDEBUG\b", RegexOption.IGNORE_CASE).containsMatchIn(line) -> "t-debug"
            Regex("\blvl=TRACE\b|\bTRACE\b", RegexOption.IGNORE_CASE).containsMatchIn(line) -> "t-trace"
            else -> "t-info"
        }
    }

    fun terminalClear() {
        terminalRaw.clear()
        termSeq = -1; termLines = 0; termBytes = 0L; termGaps = 0; termChunks = 0
        terminalRender()
        termStatus = "Wyczyszczono lokalny bufor DLOG."
        termStatusKind = ""
    }

    fun terminalTogglePause() {
        termPaused = !termPaused
        termStatus = if (termPaused) "Wstrzymano wyświetlanie lokalnego bufora." else "Wyświetlanie bufora wznowione."
        termStatusKind = ""
        if (!termPaused) terminalRender()
    }

    fun terminalLogFileName(): String {
        val stamp = java.text.SimpleDateFormat("yyyyMMdd-HHmmss", java.util.Locale.US)
            .format(java.util.Date())
        return "Sterownik-CO-DLOG-$stamp.txt"
    }

    /** Zapisuje odebrane, rzeczywiste wiersze z bufora przez systemowy selektor pliku Androida. */
    fun exportTerminalLogs(uri: android.net.Uri) = scope.launch {
        val lines = terminalRaw.toList()
        if (lines.isEmpty()) {
            termStatus = "Brak odebranych wpisów DLOG do zapisania."
            termStatusKind = "warn"
            return@launch
        }
        val savedAt = java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss", java.util.Locale.getDefault())
            .format(java.util.Date())
        val text = buildString {
            append("# Sterownik CO — odebrane wpisy DLOG\n")
            append("# Zapisano: ").append(savedAt).append('\n')
            if (terminalDlogSession.isNotBlank()) append("# Sesja: ").append(terminalDlogSession).append('\n')
            append("# Linie w zapisanym buforze: ").append(lines.size)
                .append("; odebrane chunki: ").append(termChunks)
                .append("; bajty sesji: ").append(termBytes)
                .append("; luki sekwencji: ").append(termGaps).append('\n')
            append("# Eksport zawiera wszystkie odebrane kategorie, także ukryte filtrami widoku.\n")
            append(lines.joinToString("\n"))
            append('\n')
        }
        try {
            withContext(kotlinx.coroutines.Dispatchers.IO) {
                val output = ctx.contentResolver.openOutputStream(uri)
                    ?: throw java.io.IOException("Android nie otworzył pliku do zapisu")
                output.use { it.write(text.toByteArray(Charsets.UTF_8)) }
            }
            termStatus = "Zapisano ${lines.size} odebranych wierszy DLOG do pliku."
            termStatusKind = "ok"
            showToast("DLOG", "Zapisano ${lines.size} wierszy", "ok")
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            termStatus = "Nie udało się zapisać DLOG: ${e.message ?: "błąd pliku"}"
            termStatusKind = "err"
            showToast("DLOG", "Zapis pliku nie powiódł się", "err")
        }
    }

    /** Odczyt prawdziwych chunków DLOG tylko wtedy, gdy arkusz terminala jest otwarty. */
    private fun startTerminalDlogPolling(restart: Boolean = false) {
        if (terminalDlogJob?.isActive == true) {
            // `restart` obsługuje dotknięcie w tej samej klatce, w której pętla
            // się domyka: anulowanie zakończonej korutyny nic nie psuje.
            if (!restart) return
            terminalDlogJob?.cancel()
        }
        terminalDlogLastTouch = SystemClock.elapsedRealtime()
        terminalDlogIdleStopped = false
        terminalDlogJob = scope.launch {
            termStatus = "Łączenie z rzeczywistymi wpisami DLOG z Firebase…"
            termStatusKind = ""
            while (isActive && sheet == "terminal") {
                if (SystemClock.elapsedRealtime() - terminalDlogLastTouch > TERMINAL_DLOG_IDLE_STOP_MS) {
                    terminalDlogIdleStopped = true
                    termStatus = "Podgląd wstrzymany po 5 min bez dotykania ekranu — dotknij, aby wznowić."
                    termStatusKind = "warn"
                    return@launch
                }
                try {
                    terminalPollDlogOnce()
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Exception) {
                    termStatus = "Błąd odbioru DLOG: ${e.message ?: "błąd odczytu"}"
                    termStatusKind = "warn"
                }
                delay(5_000)
            }
        }
    }

    /**
     * Wołane z UI przy każdym dotknięciu arkusza terminala (tap, przewinięcie).
     * Podtrzymuje odbiór DLOG; po bezczynności wznawia go ponownie.
     */
    fun terminalTouch() {
        terminalDlogLastTouch = SystemClock.elapsedRealtime()
        if (!terminalDlogIdleStopped) return
        terminalDlogIdleStopped = false
        startTerminalDlogPolling(restart = true)
    }

    private fun stopTerminalDlogPolling() {
        terminalDlogJob?.cancel()
        terminalDlogJob = null
        terminalDlogIdleStopped = false
    }

    private suspend fun terminalPollDlogOnce() {
        val uid = Rtdb.currentFirebaseUid()
        if (uid == null) {
            termStatus = "Zaloguj się do Firebase, aby odbierać DLOG."
            termStatusKind = "warn"
            return
        }
        if (uid != terminalDlogUid) {
            terminalDlogUid = uid
            terminalDlogRoot = ""
            terminalDlogSession = ""
            terminalDlogCursor = -1
            terminalResetDlogBuffer()
        }

        // Aktualny firmware zapisuje do prywatnej gałęzi urządzenia; drugi wpis
        // zachowuje zgodność ze starszymi centralami zapisującymi pod /piec/telemetry.
        val candidateRoots = listOf(
            "/piec/devices/$uid/telemetry/diagnostics",
            "/piec/telemetry/diagnostics"
        )
        var selectedRoot = ""
        var session = ""
        var lastReadError: String? = null
        for (root in candidateRoots) {
            val result = Rtdb.get("$root.json", mapOf("shallow" to "true"))
            if (!result.ok) {
                lastReadError = result.error ?: "HTTP error"
                continue
            }
            val sessions = try { JSONObject(result.body) } catch (_: Exception) { null } ?: continue
            val newest = terminalNewestSession(sessions) ?: continue
            selectedRoot = root
            session = newest
            break
        }

        if (selectedRoot.isEmpty()) {
            if (lastReadError != null) {
                termStatus = "Nie udało się odczytać DLOG z Firebase ($lastReadError)."
                termStatusKind = "warn"
            } else {
                termStatus = if (termOpened)
                    "Remote włączony, ale centrala nie wysłała jeszcze wpisów DLOG."
                else "Brak wpisów DLOG. Remote może być wyłączony albo nie ma nowych zdarzeń."
                termStatusKind = "warn"
            }
            return
        }

        if (selectedRoot != terminalDlogRoot) {
            terminalDlogRoot = selectedRoot
            terminalDlogSession = ""
        }
        if (session != terminalDlogSession) terminalSelectDlogSession(session)

        if (terminalDlogCursor < 0) {
            // Przy pierwszym otwarciu pokazujemy tylko najnowsze 50 chunków sesji.
            val result = Rtdb.get(
                "$selectedRoot/$session/chunks.json",
                mapOf("orderBy" to "\"\$key\"", "limitToLast" to "50")
            )
            if (!result.ok) {
                termStatus = "Nie udało się pobrać DLOG (${result.error ?: "HTTP error"})."
                termStatusKind = "warn"
                return
            }
            val chunks = try { JSONObject(result.body) } catch (_: Exception) { null }
            if (chunks != null) terminalAppendDlogChunks(chunks)
            if (terminalDlogCursor < 0) {
                termStatus = if (termOpened)
                    "Remote potwierdzony; oczekiwanie na pierwszy chunk DLOG."
                else "Brak chunków DLOG w tej sesji."
                termStatusKind = "warn"
            } else {
                termStatus = "Wyświetlam ostatnie rzeczywiste wpisy DLOG z sesji $session."
                termStatusKind = "ok"
            }
            return
        }

        // Pojedynczy GET po oczekiwanym numerze ogranicza transfer; pobieramy
        // ograniczoną partię, jeśli aplikacja była chwilowo uśpiona.
        var received = 0
        while (received < 50) {
            val nextSeq = terminalDlogCursor + 1
            val result = Rtdb.get("$selectedRoot/$session/chunks/$nextSeq.json")
            if (!result.ok) {
                termStatus = "Nie udało się pobrać DLOG (${result.error ?: "HTTP error"})."
                termStatusKind = "warn"
                return
            }
            val chunk = try { JSONObject(result.body) } catch (_: Exception) { null } ?: break
            val previous = terminalDlogCursor
            terminalAppendDlogChunk(nextSeq.toString(), chunk)
            if (terminalDlogCursor == previous) break
            received++
        }
        if (received > 0) {
            termStatus = "Odebrano rzeczywiste wpisy DLOG z sesji $session."
            termStatusKind = "ok"
        }
    }

    private fun terminalNewestSession(sessions: JSONObject): String? {
        val keys = mutableListOf<String>()
        val iterator = sessions.keys()
        while (iterator.hasNext()) {
            val key = iterator.next()
            if (key.matches(Regex("[A-Za-z0-9_-]{1,64}"))) keys.add(key)
        }
        return keys.maxWithOrNull(compareBy<String> { it.toLongOrNull() ?: Long.MIN_VALUE }.thenBy { it })
    }

    private fun terminalSelectDlogSession(session: String) {
        terminalDlogSession = session
        terminalDlogCursor = -1
        terminalResetDlogBuffer()
        termStatus = "Odczytuję wpisy DLOG z sesji $session…"
        termStatusKind = ""
    }

    private fun terminalResetDlogBuffer() {
        terminalRaw.clear()
        terminalDisplay.clear()
        termSeq = -1
        termLines = 0
        termBytes = 0L
        termGaps = 0
        termChunks = 0
    }

    private fun terminalAppendDlogChunks(chunks: JSONObject) {
        val entries = mutableListOf<Pair<String, JSONObject>>()
        val iterator = chunks.keys()
        while (iterator.hasNext()) {
            val key = iterator.next()
            val chunk = chunks.optJSONObject(key) ?: continue
            entries.add(key to chunk)
        }
        entries.sortedBy { (key, chunk) -> chunk.optInt("seq", key.toIntOrNull() ?: Int.MAX_VALUE) }
            .forEach { (key, chunk) -> terminalAppendDlogChunk(key, chunk) }
    }

    private fun terminalAppendDlogChunk(key: String, chunk: JSONObject) {
        val seq = chunk.optInt("seq", key.toIntOrNull() ?: -1)
        if (seq < 0 || seq <= terminalDlogCursor) return
        val data = chunk.optString("data", "")
        val bytes = chunk.optLong("bytes", data.toByteArray(Charsets.UTF_8).size.toLong())
            .coerceIn(0L, Int.MAX_VALUE.toLong()).toInt()
        if (data.isNotEmpty()) terminalAppend(data, bytes, seq)
        terminalDlogCursor = seq
    }

    fun terminalRemoteOn() = setTerminalRemote(true)

    fun terminalRemoteOff() = setTerminalRemote(false)

    private suspend fun <T> withTerminalCommandLock(action: suspend () -> T): T {
        terminalCommandMutex.lock()
        try {
            return action()
        } finally {
            terminalCommandMutex.unlock()
        }
    }

    private fun setTerminalRemote(enabled: Boolean) = scope.launch {
        if (termCategoryBatchBusy) {
            termStatus = "Poczekaj na zakończenie zmiany filtrów DLOG."
            termStatusKind = "warn"
            return@launch
        }
        withTerminalCommandLock {
            if (termCategoryBatchBusy) {
                termStatus = "Poczekaj na zakończenie zmiany filtrów DLOG."
                termStatusKind = "warn"
                return@withTerminalCommandLock
            }
            if (!connected) {
                termStateKnown = false
                termStatus = "Brak połączenia z Firebase — zmiana zdalnego odbioru logów nie została wysłana."
                termStatusKind = "err"
                return@withTerminalCommandLock
            }
            val command = if (enabled) "diag remote on" else "diag remote off"
            if (!enabled) termAutoOffAt = 0L
            termStatus = "Oczekiwanie na potwierdzenie sterownika…"
            termStatusKind = ""
            try {
                val ack = Rtdb.sendCommand(Rtdb.makeFireCmdId(), command)
                when {
                    ack == null -> {
                        termStateKnown = false
                        termStatus = "Brak potwierdzenia ESP32; stan Remote jest nieznany."
                        termStatusKind = "warn"
                    }
                    !ack.ok -> {
                        termStatus = "ESP32 odrzuciło polecenie: ${ack.error}"
                        termStatusKind = "err"
                    }
                    else -> {
                        termOpened = enabled
                        termStateKnown = true
                        termAutoOffAt = if (enabled) System.currentTimeMillis() + 60L * 60_000L else 0L
                        termStatus = if (enabled)
                            "Zdalny odbiór logów włączony. Oczekiwanie na nowe wpisy."
                        else "Zdalny odbiór logów wyłączony."
                        termStatusKind = "ok"
                        poll()
                    }
                }
            } catch (e: Exception) {
                termStateKnown = false
                termStatus = "Nie udało się zmienić zdalnego odbioru logów: ${e.message ?: "brak odpowiedzi"}"
                termStatusKind = "err"
            }
        }
    }

    private fun terminalSendWithAck(command: String, success: String, onAck: () -> Unit = {}) = scope.launch {
        if (termCategoryBatchBusy) {
            termStatus = "Poczekaj na zakończenie zmiany filtrów DLOG."
            termStatusKind = "warn"
            return@launch
        }
        withTerminalCommandLock {
            if (termCategoryBatchBusy) {
                termStatus = "Poczekaj na zakończenie zmiany filtrów DLOG."
                termStatusKind = "warn"
                return@withTerminalCommandLock
            }
            if (!connected) {
                termStatus = "Brak połączenia Firebase — polecenia DLOG nie wysłano."
                termStatusKind = "err"
                return@withTerminalCommandLock
            }
            termStatus = "Oczekiwanie na potwierdzenie sterownika…"
            termStatusKind = ""
            try {
                val ack = Rtdb.sendCommand(Rtdb.makeFireCmdId(), command)
                when {
                    ack == null -> {
                        termStatus = "Brak ACK ESP32; stan tej opcji jest nieznany."
                        termStatusKind = "warn"
                    }
                    !ack.ok -> {
                        termStatus = "ESP32 odrzuciło polecenie: ${ack.error}"
                        termStatusKind = "err"
                    }
                    else -> {
                        onAck()
                        termStatus = success
                        termStatusKind = "ok"
                        poll()
                    }
                }
            } catch (e: Exception) {
                termStatus = "Błąd polecenia DLOG: ${e.message ?: "brak odpowiedzi"}"
                termStatusKind = "err"
            }
        }
    }

    fun terminalSetLevel(lvl: String) {
        if (lvl.isEmpty() || termCategoryBatchBusy) return
        val levelLabel = CommandRedactor.forDisplay("diag remote level $lvl")
        if (!termOpened) {
            termLevel = lvl // lokalny wybór; nie twierdzi, że ESP32 zmieniło poziom
            termStatus = "$levelLabel wybrano lokalnie; zmiany nie wysłano do sterownika."
            termStatusKind = "warn"
            return
        }
        terminalSendWithAck("diag remote level $lvl", "Sterownik potwierdził ustawienie: $levelLabel.") {
            termLevel = lvl
        }
    }

    fun terminalSetCategory(cat: String, on: Boolean) {
        if (termCategoryBatchBusy) return
        termCats[cat] = on
        terminalRender()
        if (termOpened) {
            val state = if (on) "on" else "off"
            scope.launch {
                withTerminalCommandLock {
                    if (!termCategoryBatchBusy) sendAwait("diag remote cat $cat $state")
                }
            }
        }
    }

    /** Firmware accepts one named category per command; send the ALL shortcut serially with ACKs. */
    fun terminalSetAllCategories(on: Boolean) {
        if (termCategoryBatchBusy) return
        DLOG_CATEGORIES.forEach { termCats[it] = on }
        terminalRender()
        if (!termOpened) {
            termStatus = if (on) "Filtry lokalnego bufora włączone." else "Filtry lokalnego bufora wyłączone."
            termStatusKind = ""
            return
        }
        if (!connected) {
            termStatus = "Brak połączenia Firebase — filtrów kategorii nie wysłano."
            termStatusKind = "err"
            return
        }

        val state = if (on) "on" else "off"
        termCategoryBatchBusy = true
        scope.launch {
            var completed = 0
            try {
                termStatus = "Oczekiwanie na poprzednie polecenie terminala…"
                termStatusKind = ""
                withTerminalCommandLock {
                    termStatus = "Ustawianie filtrów logów: 0/${DLOG_CATEGORIES.size}."
                    for (cat in DLOG_CATEGORIES) {
                        val ack = Rtdb.sendCommand(Rtdb.makeFireCmdId(), "diag remote cat $cat $state")
                        when {
                            ack == null -> {
                                termStatus = "Brak potwierdzenia zmiany kategorii logów; wykonano $completed/${DLOG_CATEGORIES.size}."
                                termStatusKind = "warn"
                                return@withTerminalCommandLock
                            }
                            !ack.ok -> {
                                termStatus = "Sterownik odrzucił zmianę kategorii logów: ${ack.error}; wykonano $completed/${DLOG_CATEGORIES.size}."
                                termStatusKind = "err"
                                return@withTerminalCommandLock
                            }
                        }
                        completed++
                        termStatus = "Ustawianie filtrów logów: $completed/${DLOG_CATEGORIES.size}."
                    }
                }
                if (completed < DLOG_CATEGORIES.size) return@launch
                termStatus = "Sterownik potwierdził ${if (on) "włączenie" else "wyłączenie"} wszystkich filtrów logów."
                termStatusKind = "ok"
                poll()
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                termStatus = "Błąd przy ustawianiu kategorii logów po $completed/${DLOG_CATEGORIES.size}: ${e.message ?: "brak odpowiedzi"}."
                termStatusKind = "err"
            } finally {
                termCategoryBatchBusy = false
            }
        }
    }

    /** Polecenie wysyłane do sterownika; konsola nie dopisuje fikcyjnego ACK. */
    fun terminalExec(cmd: String) {
        val command = cmd.trim()
        if (command.isEmpty()) return
        if (termCategoryBatchBusy) {
            termStatus = "Trwa zmiana filtrów DLOG — polecenie nie zostało wysłane."
            termStatusKind = "warn"
            return
        }
        scope.launch {
            withTerminalCommandLock {
                if (termCategoryBatchBusy) {
                    termStatus = "Trwa zmiana filtrów DLOG — polecenie nie zostało wysłane."
                    termStatusKind = "warn"
                    return@withTerminalCommandLock
                }
                sendAwait(command)
            }
        }
    }

    // ─────────────────────────  OTA / GitHub Releases  ─────────────────────────
    var ghRelease by mutableStateOf<JSONObject?>(null)
    var ghChecking by mutableStateOf(false)
    var otaProgressShown by mutableStateOf(false)
    var otaProgressPct by mutableStateOf("0%")
    var otaProgressLabel by mutableStateOf("Gotowy do procedury OTA")

    /** `verLabel(v)` — dokleja „v” tylko gdy wersja go jeszcze nie ma. */
    fun verLabel(v: String?): String {
        val f = (v ?: "").trim()
        if (f.isEmpty()) return "—"
        return if (f[0].lowercaseChar() == 'v') f else "v" + f
    }

    fun fwLabel(): String = verLabel(S.firmware)

    fun fwKnown(): Boolean = fwLabel() != "—"

    /** `tagNorm` — tagi w Releases bywają niespójne („3.31.25” vs „v3.31.22”). */
    fun tagNorm(t: String?): String = (t ?: "").trim().removePrefix("v").removePrefix("V")

    fun isSameTag(a: String, b: String): Boolean = tagNorm(a) == tagNorm(b)

    fun fwMeta(): String {
        if (!fwKnown()) return "Brak danych — panel nie pobrał jeszcze /piec/status"
        val parts = ArrayList<String>()
        if (S.uptime > 0) {
            val sec = Math.round(S.uptime).toInt()
            parts.add("Uptime: " + (sec / 3600) + "h " + pad2((sec % 3600) / 60) + "m")
        }
        if (S.ip.isNotEmpty()) parts.add("IP: " + S.ip)
        parts.add("źródło: pole fw w /piec/status")
        return parts.joinToString(" · ")
    }

    private fun pad2(v: Int) = if (v < 10) "0$v" else "$v"

    fun checkGithubRelease(onDone: ((Boolean) -> Unit)? = null) = scope.launch {
        ghChecking = true
        val d = try { Rtdb.latestRelease() } catch (e: Exception) { null }
        val tag = d?.optString("tag_name", "")?.trim().orEmpty()
        ghRelease = if (d != null && tag.isNotEmpty()) JSONObject()
            .put("tag", tag)
            .put("name", d.optString("name", ""))
            .put("publishedAt", d.optString("published_at").split("T").firstOrNull().orEmpty())
            .put("body", d.optString("body", ""))
            .put("assets", d.optJSONArray("assets") ?: JSONArray())
        else null
        ghChecking = false
        onDone?.invoke(ghRelease != null)
    }

    /** ACK potwierdza tylko przyjęcie komendy, nie postęp ani wynik flashowania. */
    fun runOtaProcedure(targetName: String, fileName: String, cmd: String) = scope.launch {
        otaProgressShown = true
        otaProgressPct = "…"
        val commandLabel = CommandRedactor.forDisplay(cmd)
        otaProgressLabel = "Oczekiwanie na potwierdzenie: $commandLabel ($fileName)…"
        val confirmed = sendAwait(cmd)
        if (confirmed) {
            otaProgressPct = "ACK"
            otaProgressLabel = "Sterownik przyjął zlecenie: $commandLabel. Postęp aktualizacji $targetName nie jest dostępny w panelu — sprawdź logi centrali."
            addLog("OTA", "Sterownik przyjął zlecenie: $commandLabel ($fileName); wynik aktualizacji niezweryfikowany", "ack")
        } else {
            otaProgressPct = "—"
            otaProgressLabel = "Brak potwierdzenia: $commandLabel. Nie można stwierdzić, czy aktualizacja $targetName została rozpoczęta."
        }
    }

    fun rtcSync() {
        val c = java.util.Calendar.getInstance()
        if (connected) {
            send("rtc_sync ${c.get(java.util.Calendar.YEAR)} ${c.get(java.util.Calendar.MONTH) + 1} ${c.get(java.util.Calendar.DAY_OF_MONTH)} " +
                "${c.get(java.util.Calendar.HOUR_OF_DAY)} ${c.get(java.util.Calendar.MINUTE)} ${c.get(java.util.Calendar.SECOND)}")
            return
        }
        scope.launch {
            val j = try {
                Rtdb.rtcSync(S.ip, c.get(java.util.Calendar.YEAR), c.get(java.util.Calendar.MONTH) + 1,
                    c.get(java.util.Calendar.DAY_OF_MONTH), c.get(java.util.Calendar.HOUR_OF_DAY),
                    c.get(java.util.Calendar.MINUTE), c.get(java.util.Calendar.SECOND))
            } catch (e: Exception) { null }
            when {
                j == null -> showToast("Czas", "Nie udało się połączyć z centralą", "err")
                j.optBoolean("ok") -> showToast("Czas",
                    if (j.optBoolean("pominieto")) "Pominięto — NTP już zsynchronizowało RTC" else "RTC ustawiony z czasu urządzenia", "ok")
                else -> showToast("Czas", "Błąd: " + j.optString("blad", "?"), "err")
            }
        }
    }

    /** Terminal ESP — wpisy komend wysyłane przez /api/terminal albo /piec/cmd. */
    val terminalLines = mutableStateListOf<String>()
    fun terminalSend(line: String) = scope.launch {
        if (line.isBlank()) return@launch
        terminalLines.add("» " + line)
        if (connected) {
            send(line)
        } else {
            val j = try { Rtdb.terminalSend(S.ip, line) } catch (e: Exception) { null }
            val response = j?.optString("resp")?.takeIf { it.isNotBlank() }
            terminalLines.add(response ?: "⚠ sterownik nie zwrócił odpowiedzi")
        }
    }

    // ── Logi: filtr + szukajka (`logFilter` / `logSearchQuery`) ─────────────
    var logFilter by mutableStateOf("all")
    var logSearch by mutableStateOf("")
    fun logsFiltered(): List<LogEntry> = logs.filter { l ->
        val q = logSearch.lowercase()
        if (q.isNotEmpty() && !l.msg.lowercase().contains(q) && !l.tag.lowercase().contains(q)) return@filter false
        when (logFilter) {
            "system" -> l.tag == "SYSTEM" || l.tag == "RTC"
            "cmd" -> l.tag == "CMD" || l.tag == "ACK" || l.tag == "NACK"
            "warn" -> l.type == "warn" || l.type == "err"
            else -> true
        }
    }
    fun clearLogs() {
        logs.clear()
        addLog("SYSTEM", "Wyczyszczono bufor logów", "info")
    }

    /** `navigate(i)` — PAGES = pulpit, wykresy, pogoda, ustawienia, więcej. */
    fun navigate(i: Int) {
        page = i
        prefs.setInt(Prefs.K_LAST_PAGE, i)
        when (i) {
            // `drawTrend()` w oryginale — w Compose trend jest reaktywny (S.hist)
            1 -> { loadRange(rangeSec) }              // loadTelemetryRange + updateChartCanvas
            2 -> refreshWeatherTab()                  // refreshWeatherTab()
        }
    }

    /** Odśwież przy wejściu, gdy dane są starsze niż 30 minut lub ich brak. */
    fun refreshWeatherTab() {
        refreshWeather(false)
    }

    // ─────────────────────────  mapowanie UI (PULPIT → arkusze) ─────────────────────────
    /** `#sysSub` z renderDashboard (Piec.html:4330-4345). */
    fun sysStripSub(): String {
        val source = when {
            isFbFresh && S.online -> "telemetria ESP32 · IP: " + (if (S.hasData("ip")) S.ip else "—")
            connected -> "Firebase połączone · oczekiwanie na rzeczywiste dane centrali"
            lastFetchTs > 0L -> "Ostatnie dane sterownika są nieaktualne"
            else -> "oczekiwanie na połączenie z Firebase"
        }
        return if (S.sym.isNotEmpty()) "$source · symulacja zgłoszona przez sterownik" else source
    }

    /** kafelki bez pozycji w `MENUS` nie otwierają arkusza (openMenu = () => {}). */
    fun menuForTile(id: String): String? = when (id) {
        "zewn", "bojler", "pokoj", "cisnienie", "wilgotnosc", "ogrz_powrot", "ogrz_trociny", "dym",
        "czujniki", "ogrz", "panel", "pompa", "serwo", "mieszadlo", "czas", "alarmy" -> id
        "powrot" -> "ogrz_powrot"
        "trociny" -> "ogrz_trociny"
        "ogrz_sr" -> "ogrz"
        else -> null
    }

    /** `numInput(...)` → `ustaw <key> <v>` + walidacja zakresu (`NumRow` err). */
    fun commitNum(name: String, key: String, min: Int, max: Int, v: Int) {
        if (v < min || v > max) {
            showToast("Ustawienia", "$name: zakres $min–$max", "err")
            return
        }
        send("ustaw $key $v")
    }

    /** `checkbox(...)` → `ustaw <key> 1|0`; widok zmienia się po rzeczywistym odczycie. */
    fun commitBool(name: String, key: String, v: Boolean) {
        send("ustaw $key ${if (v) 1 else 0}")
    }

    // ── Dziennik nastaw: zgodność ze starymi kluczami oraz v3.61.1 event_id. ──
    /** Zdarzenie zmiany; snapshoty startowe są używane przez eksport, nie wyświetlane jako zmiany. */
    data class UstLogWpis(val data: String, val godzina: String, val pole: String, val wartosc: Long, val zrodlo: String, val fw: String, val ts: Long, val poprzednia: Long = Long.MIN_VALUE)

    val ustLog = mutableStateListOf<UstLogWpis>()
    var ustLogStatus by mutableStateOf("")
    var ustLogLoading by mutableStateOf(false)
    var ustLogDni by mutableIntStateOf(7)

    /** Pobiera ostatnie `dni` dni dziennika (klucze dni są datami, więc `orderBy=$key` + `limitToLast` wystarczy, bez indeksu). */
    fun loadUstLog(dni: Int = ustLogDni) = scope.launch {
        if (ustLogLoading) return@launch
        ustLogLoading = true
        ustLogDni = dni
        ustLogStatus = "Pobieram…"
        try {
            val r = Rtdb.get("/piec/ustawienia_log.json", mapOf("orderBy" to "\"\$key\"", "limitToLast" to dni.toString()))
            if (!r.ok) {
                ustLogStatus = "Nie udało się pobrać dziennika (${r.error ?: "HTTP error"})."
                return@launch
            }
            val root = if (r.body.isBlank() || r.body == "null") JSONObject() else JSONObject(r.body)
            val lista = ArrayList<UstLogWpis>()
            val hourFmt = java.text.SimpleDateFormat("HH:mm:ss", java.util.Locale.US)
            for (dzien in root.keys()) {
                val wpisy = root.optJSONObject(dzien) ?: continue
                for (klucz in wpisy.keys()) {
                    val o = wpisy.optJSONObject(klucz) ?: continue
                    if (o.optString("kind", "change") == "snapshot") continue
                    val ts = o.optLong("ts", 0)
                    // Stare klucze miały godzinę w nazwie; nowe mają unikalne ID,
                    // więc czas lokalny wyświetlamy z UTC epoch w rekordzie.
                    val legacyHour = klucz.length >= 8 && klucz[2] == '-' && klucz[5] == '-'
                    val godz = when {
                        legacyHour -> klucz.substring(0, 8).replace('-', ':')
                        ts > 0 -> hourFmt.format(java.util.Date(ts * 1000L))
                        else -> "bez czasu"
                    }
                    lista += UstLogWpis(
                        data = dzien, godzina = godz,
                        pole = o.optString("pole", klucz.substringAfterLast('-')),
                        wartosc = o.optLong("wartosc", Long.MIN_VALUE),
                        zrodlo = o.optString("zrodlo", "?"), fw = o.optString("fw", ""), ts = ts,
                        poprzednia = o.optLong("poprzednia", Long.MIN_VALUE)
                    )
                }
            }
            // Najnowsze na górze po epoch; starsze wpisy bez ts sortujemy po kluczu dnia.
            lista.sortWith(compareByDescending<UstLogWpis> { it.ts }.thenByDescending { it.data }.thenByDescending { it.godzina })
            ustLog.clear(); ustLog.addAll(lista)
            ustLogStatus = if (lista.isEmpty()) "Brak wpisów. Dziennik zapisuje centrala od wersji 3.58.36 — pojawi się po pierwszej zmianie nastawy."
                else "Wpisów: ${lista.size} (ostatnie $dni dni z zapisami)."
        } catch (e: Exception) {
            ustLogStatus = "Błąd odczytu dziennika: ${e.message ?: e.javaClass.simpleName}"
        } finally {
            ustLogLoading = false
        }
    }
}
