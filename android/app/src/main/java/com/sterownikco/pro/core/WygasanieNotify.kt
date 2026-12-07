package com.sterownikco.pro.core

import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Context
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat

/** [0.31.131] Ordinary informational warning; deliberately separate from the smoke/overheat alarm loop. */
internal object WygasanieNotify {
    private const val CHANNEL_ID = "mozliwe_wygasanie"
    private const val NOTIFICATION_ID = 0x584743

    fun post(ctx: Context) {
        val manager = ctx.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        if (Build.VERSION.SDK_INT >= 26) {
            manager.createNotificationChannel(
                NotificationChannel(
                    CHANNEL_ID,
                    "Możliwe wygasanie",
                    NotificationManager.IMPORTANCE_DEFAULT
                ).apply {
                    description = "Pojedyncze informacyjne ostrzeżenie o możliwym słabnięciu paleniska. Nie jest alarmem bezpieczeństwa."
                    setShowBadge(true)
                }
            )
        }
        val notification = NotificationCompat.Builder(ctx, CHANNEL_ID)
            .setSmallIcon(android.R.drawable.stat_sys_warning)
            .setContentTitle("Możliwe wygasanie — dołóż")
            .setContentText("Sprawdź palenisko i dołóż paliwa, jeśli potrzeba.")
            .setStyle(
                NotificationCompat.BigTextStyle().bigText(
                    "Sprawdź palenisko i dołóż paliwa, jeśli potrzeba. To ostrzeżenie, nie potwierdzenie zgaśnięcia; nie oznacza alarmu dymu ani przegrzania."
                )
            )
            .setCategory(NotificationCompat.CATEGORY_STATUS)
            .setPriority(NotificationCompat.PRIORITY_DEFAULT)
            .setVisibility(NotificationCompat.VISIBILITY_PRIVATE)
            .setAutoCancel(true)
            .setOnlyAlertOnce(false) // a realna hourly repeat increments wygasanie_seq
            .build()
        try {
            NotificationManagerCompat.from(ctx).notify(NOTIFICATION_ID, notification)
        } catch (_: SecurityException) {
            // The dashboard banner remains available when notifications are disabled.
        }
    }

    fun cancel(ctx: Context) {
        NotificationManagerCompat.from(ctx).cancel(NOTIFICATION_ID)
    }
}
