package com.sterownikco.pro

import android.app.Activity
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.graphics.Color
import android.graphics.Typeface
import android.os.Build
import android.os.Bundle
import android.view.Gravity
import android.view.WindowManager
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import androidx.core.content.ContextCompat
import com.sterownikco.pro.core.WygasanieNotify
import com.sterownikco.pro.service.AlarmMonitorService

/** Informational full-screen notice; deliberately does not share the safety-alarm screen or loop. */
class WygasanieActivity : Activity() {
    private var receiverRegistered = false
    private lateinit var muteButton: Button
    private lateinit var status: TextView
    private var waitingForController = false
    private var warunek: String = ""   // [0.31.134] „kocioł 57,4 °C … deficyt 7,6 °C (próg 7 °C)"

    private val closeReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            finish()
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // [0.31.134] Podsumowanie warunku przychodzi z powiadomienia (extra), żeby ekran
        // pokazywał TE SAME liczby, na których centrala uzbroiła ostrzeżenie.
        warunek = intent?.getStringExtra(EXTRA_WARUNEK).orEmpty()
        if (Build.VERSION.SDK_INT >= 27) {
            setShowWhenLocked(true)
            setTurnScreenOn(true)
        } else {
            @Suppress("DEPRECATION")
            window.addFlags(
                WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED or
                    WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON
            )
        }
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        window.statusBarColor = Color.rgb(18, 22, 28)
        window.navigationBarColor = Color.rgb(18, 22, 28)
        window.setBackgroundDrawableResource(android.R.color.transparent)
        setFinishOnTouchOutside(false)
        registerCloseReceiver()
        setContentView(buildContent())
    }

    private fun registerCloseReceiver() {
        val filter = IntentFilter(WygasanieNotify.ACTION_CLOSE)
        ContextCompat.registerReceiver(this, closeReceiver, filter, ContextCompat.RECEIVER_NOT_EXPORTED)
        receiverRegistered = true
    }

    private fun buildContent(): android.view.View {
        val amber = Color.rgb(246, 210, 138)
        val pale = Color.rgb(230, 240, 247)
        val dim = Color.rgb(142, 166, 186)
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(dp(26), dp(34), dp(26), dp(34))
            setBackgroundColor(Color.rgb(6, 13, 24))
        }
        val icon = TextView(this).apply {
            text = "🪵"
            textSize = 46f
            gravity = Gravity.CENTER
        }
        root.addView(icon, matchWrap())
        val heading = TextView(this).apply {
            text = "MOŻLIWE WYGASANIE"
            textSize = 23f
            setTextColor(amber)
            typeface = Typeface.DEFAULT_BOLD
            gravity = Gravity.CENTER
            setPadding(0, dp(18), 0, dp(10))
        }
        root.addView(heading, matchWrap())
        val message = TextView(this).apply {
            text = "Sprawdź palenisko i dołóż paliwa, jeśli potrzeba.\n\nTo ostrzeżenie informacyjne — nie potwierdza zgaśnięcia i nie jest alarmem dymu ani przegrzania."
            textSize = 16f
            setTextColor(pale)
            gravity = Gravity.CENTER
            setLineSpacing(dp(5).toFloat(), 1f)
        }
        root.addView(message, matchWrap())
        if (warunek.isNotEmpty()) {
            val szczegol = TextView(this).apply {
                text = warunek
                textSize = 14f
                setTextColor(Color.rgb(246, 210, 138))
                gravity = Gravity.CENTER
                setPadding(dp(14), dp(16), dp(14), dp(16))
                setBackgroundColor(Color.rgb(16, 28, 44))
            }
            root.addView(szczegol, matchWrap())
        }
        status = TextView(this).apply {
            text = "Powiadomienie powtórzy się za 15 min, jeśli nikt go nie wyłączy."
            textSize = 13f
            setTextColor(dim)
            gravity = Gravity.CENTER
            setPadding(0, dp(22), 0, dp(24))
        }
        root.addView(status, matchWrap())
        muteButton = Button(this).apply {
            text = "WYŁĄCZ POWIADOMIENIA DLA WSZYSTKICH"
            textSize = 13f
            isAllCaps = false
            setTextColor(Color.rgb(28, 28, 28))
            setBackgroundColor(amber)
            setOnClickListener { requestGlobalMute() }
        }
        root.addView(muteButton, LinearLayout.LayoutParams(-1, dp(58)))
        val footer = TextView(this).apply {
            text = "Wyciszenie zatwierdza centrala. Baner na pulpicie pozostanie do końca warunku."
            textSize = 11f
            setTextColor(dim)
            gravity = Gravity.CENTER
            setPadding(0, dp(18), 0, 0)
        }
        root.addView(footer, matchWrap())
        return root
    }

    private fun requestGlobalMute() {
        if (waitingForController) return
        waitingForController = true
        muteButton.isEnabled = false
        muteButton.text = "WYSYŁAM POTWIERDZENIE DO CENTRALI…"
        status.text = "Po potwierdzeniu przez centralę przypomnienia ucichną na wszystkich telefonach."
        AlarmMonitorService.requestControllerWygasanieMute(this)
        muteButton.postDelayed({
            if (!isFinishing && waitingForController) {
                waitingForController = false
                muteButton.isEnabled = true
                muteButton.text = "PONÓW WYŁĄCZENIE POWIADOMIEŃ"
                status.text = "Nie otrzymałem jeszcze potwierdzenia. Sprawdź połączenie i spróbuj ponownie."
            }
        }, 15_000L)
    }

    companion object {
        /** [0.31.134] Klucz extra z podsumowaniem warunku ostrzeżenia. */
        const val EXTRA_WARUNEK = "com.sterownikco.pro.WARUNEK"
    }

    private fun dp(value: Int): Int = (value * resources.displayMetrics.density + .5f).toInt()
    private fun matchWrap() = LinearLayout.LayoutParams(-1, -2)

    override fun onDestroy() {
        if (receiverRegistered) {
            try { unregisterReceiver(closeReceiver) } catch (_: Exception) { /* ignore */ }
            receiverRegistered = false
        }
        super.onDestroy()
    }
}
