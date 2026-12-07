package com.sterownikco.pro.core

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.media.AudioAttributes
import android.net.Uri
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import com.sterownikco.pro.R
import com.sterownikco.pro.WygasanieActivity

/** Full-screen informational warning, separate from smoke/overheat safety alarm loops. */
internal object WygasanieNotify {
    private const val CHANNEL_ID = "mozliwe_wygasanie_fullscreen_v1"
    private const val NOTIFICATION_ID = 0x584743
    const val ACTION_CLOSE = "com.sterownikco.pro.WYGASANIE_CLOSED"
    private const val PREFS = "wygasanie_notify"

    /** Dedupe foreground and background polling; one server event creates one alert per phone. */
    fun onStatus(ctx: Context, active: Boolean, muted: Boolean, sequence: Long?) {
        synchronized(this) {
            val prefs = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            val hadState = prefs.contains("active")
            val wasActive = prefs.getBoolean("active", false)
            val wasMuted = prefs.getBoolean("muted", false)
            val hadSequence = prefs.contains("sequence")
            val previousSequence = prefs.getLong("sequence", Long.MIN_VALUE)
            if (!active || muted) {
                cancel(ctx)
                val editor = prefs.edit().putBoolean("active", active).putBoolean("muted", muted)
                if (sequence != null) editor.putLong("sequence", sequence)
                editor.commit()
                return
            }
            val isNewEvent = !hadState || !wasActive || wasMuted ||
                (sequence != null && (!hadSequence || sequence != previousSequence))
            if (isNewEvent) post(ctx, sequence ?: 0L)
            val editor = prefs.edit().putBoolean("active", true).putBoolean("muted", false)
            if (sequence != null) editor.putLong("sequence", sequence)
            editor.commit()
        }
    }

    private fun post(ctx: Context, sequence: Long) {
        val manager = ctx.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        val soundUri = Uri.parse("android.resource://${ctx.packageName}/${R.raw.wygasanie_4pikniecia}")
        val soundAttributes = AudioAttributes.Builder()
            .setUsage(AudioAttributes.USAGE_ALARM)
            .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
            .build()
        if (Build.VERSION.SDK_INT >= 26) {
            manager.createNotificationChannel(
                NotificationChannel(
                    CHANNEL_ID,
                    "Możliwe wygasanie — 4 piknięcia",
                    NotificationManager.IMPORTANCE_HIGH
                ).apply {
                    description = "Pełnoekranowe przypomnienie informacyjne co 15 min, dopóki ktoś go nie wyłączy."
                    setShowBadge(true)
                    setSound(soundUri, soundAttributes)
                }
            )
        }

        val fullScreen = PendingIntent.getActivity(
            ctx,
            0x584743,
            Intent(ctx, WygasanieActivity::class.java)
                .setAction("com.sterownikco.pro.SHOW_WYGASANIE")
                .setData(Uri.parse("sterownikco://wygasanie/$sequence"))
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_SINGLE_TOP),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val notification = NotificationCompat.Builder(ctx, CHANNEL_ID)
            .setSmallIcon(android.R.drawable.stat_sys_warning)
            .setContentTitle("MOŻLIWE WYGASANIE — DOŁÓŻ")
            .setContentText("Sprawdź palenisko. To ostrzeżenie, nie alarm bezpieczeństwa.")
            .setStyle(
                NotificationCompat.BigTextStyle().bigText(
                    "Sprawdź palenisko i dołóż paliwa, jeśli potrzeba. To ostrzeżenie, nie potwierdzenie zgaśnięcia ani alarm dymu/przegrzania."
                )
            )
            .setCategory(NotificationCompat.CATEGORY_ALARM)
            .setPriority(NotificationCompat.PRIORITY_MAX)
            .setVisibility(NotificationCompat.VISIBILITY_PUBLIC)
            .setAutoCancel(false)
            .setOngoing(true)
            .setOnlyAlertOnce(false)
            .setContentIntent(fullScreen)
            .setFullScreenIntent(fullScreen, AlarmNotify.canFullScreen(ctx))
            .build()
        try {
            NotificationManagerCompat.from(ctx).notify(NOTIFICATION_ID, notification)
        } catch (_: SecurityException) {
            // The dashboard banner remains visible if Android notifications are disabled.
        }
    }

    /** Called after the controller accepted the shared mute, or when its status confirms it. */
    fun finishLocally(ctx: Context) = cancel(ctx)

    private fun cancel(ctx: Context) {
        try { NotificationManagerCompat.from(ctx).cancel(NOTIFICATION_ID) } catch (_: Exception) { /* ignore */ }
        try { ctx.sendBroadcast(Intent(ACTION_CLOSE).setPackage(ctx.packageName)) } catch (_: Exception) { /* ignore */ }
    }
}
