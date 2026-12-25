package com.example.freetimewidget.data

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.provider.CalendarContract
import androidx.core.content.ContextCompat
import com.example.freetimewidget.domain.TimeInterval
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId

/**
 * Local CalendarContract-backed repository for the free-time app.
 *
 * This reads visible calendar instances for one local day and converts them into
 * minutes-from-midnight busy intervals. It intentionally throws on programmer or
 * platform failures instead of pretending the calendar is empty.
 */
class CalendarRepository(
    private val context: Context
) {

    fun hasReadCalendarPermission(): Boolean {
        return ContextCompat.checkSelfPermission(
            context,
            Manifest.permission.READ_CALENDAR
        ) == PackageManager.PERMISSION_GRANTED
    }

    /**
     * Returns busy intervals for [date] in minutes-from-midnight.
     *
     * Fail-fast behavior:
     * - throws [SecurityException] if READ_CALENDAR has not been granted.
     * - throws [IllegalStateException] if the Android calendar provider query fails.
     */
    fun getBusyIntervalsForDate(
        date: LocalDate = LocalDate.now(),
        zoneId: ZoneId = ZoneId.systemDefault()
    ): List<TimeInterval> {
        check(hasReadCalendarPermission()) {
            "READ_CALENDAR permission is required before querying CalendarContract"
        }

        val startMillis = date.atStartOfDay(zoneId).toInstant().toEpochMilli()
        val endMillis = date.plusDays(1).atStartOfDay(zoneId).toInstant().toEpochMilli()

        val uri = CalendarContract.Instances.CONTENT_URI.buildUpon()
            .appendPath(startMillis.toString())
            .appendPath(endMillis.toString())
            .build()

        val projection = arrayOf(
            CalendarContract.Instances.BEGIN,
            CalendarContract.Instances.END,
            CalendarContract.Instances.ALL_DAY,
            CalendarContract.Instances.EVENT_ID,
            CalendarContract.Instances.TITLE,
            CalendarContract.Instances.CALENDAR_DISPLAY_NAME
        )

        val intervals = mutableListOf<TimeInterval>()

        val cursor = context.contentResolver.query(
            uri,
            projection,
            null,
            null,
            "${CalendarContract.Instances.BEGIN} ASC"
        ) ?: error("CalendarContract query returned null cursor for $date")

        cursor.use {
            val beginIndex = it.getColumnIndexOrThrow(CalendarContract.Instances.BEGIN)
            val endIndex = it.getColumnIndexOrThrow(CalendarContract.Instances.END)
            val allDayIndex = it.getColumnIndexOrThrow(CalendarContract.Instances.ALL_DAY)

            while (it.moveToNext()) {
                val isAllDay = it.getInt(allDayIndex) == 1
                val beginMillis = it.getLong(beginIndex)
                val rawEndMillis = it.getLong(endIndex)
                val endForMath = if (rawEndMillis <= beginMillis) beginMillis else rawEndMillis

                if (isAllDay) {
                    intervals.add(TimeInterval(0, MINUTES_PER_DAY))
                } else {
                    toIntervalForDay(
                        beginMillis = beginMillis,
                        endMillis = endForMath,
                        dayStartMillis = startMillis,
                        dayEndMillis = endMillis,
                        zoneId = zoneId
                    )?.let(intervals::add)
                }
            }
        }

        return intervals
    }

    private fun toIntervalForDay(
        beginMillis: Long,
        endMillis: Long,
        dayStartMillis: Long,
        dayEndMillis: Long,
        zoneId: ZoneId
    ): TimeInterval? {
        val clampedStart = maxOf(beginMillis, dayStartMillis)
        val clampedEnd = minOf(endMillis, dayEndMillis)

        if (clampedEnd <= clampedStart) return null

        val startLocal = Instant.ofEpochMilli(clampedStart)
            .atZone(zoneId)
            .toLocalTime()
        val endLocal = Instant.ofEpochMilli(clampedEnd)
            .atZone(zoneId)
            .toLocalTime()

        val startMinute = startLocal.hour * 60 + startLocal.minute
        val endMinute = if (clampedEnd >= dayEndMillis) {
            MINUTES_PER_DAY
        } else {
            endLocal.hour * 60 + endLocal.minute
        }

        return TimeInterval(
            startMinute = startMinute.coerceIn(0, MINUTES_PER_DAY),
            endMinute = endMinute.coerceIn(0, MINUTES_PER_DAY)
        ).takeIf { it.endMinute > it.startMinute }
    }

    companion object {
        private const val MINUTES_PER_DAY = 24 * 60
    }
}
