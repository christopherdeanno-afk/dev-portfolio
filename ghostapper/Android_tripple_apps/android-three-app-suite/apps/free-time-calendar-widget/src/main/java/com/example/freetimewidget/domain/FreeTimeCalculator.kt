package com.example.freetimewidget.domain

data class TimeInterval(
    val startMinute: Int,
    val endMinute: Int
) {
    init {
        require(endMinute >= startMinute) { "endMinute must be >= startMinute" }
    }

    val durationMinutes: Int
        get() = endMinute - startMinute
}

data class FreeTimeResult(
    val mergedBusy: List<TimeInterval>,
    val free: List<TimeInterval>
)

object FreeTimeCalculator {

    fun computeFreeTime(
        busy: List<TimeInterval>,
        dayStartMinute: Int = 0,
        dayEndMinute: Int = 24 * 60,
        minFreeMinutes: Int = 0
    ): FreeTimeResult {
        require(dayStartMinute < dayEndMinute) { "dayStartMinute must be < dayEndMinute" }

        val clamped = busy
            .mapNotNull { clampToDay(it, dayStartMinute, dayEndMinute) }
            .sortedBy { it.startMinute }

        if (clamped.isEmpty()) {
            val fullDayInterval = TimeInterval(dayStartMinute, dayEndMinute)
            val free = if (fullDayInterval.durationMinutes >= minFreeMinutes) {
                listOf(fullDayInterval)
            } else {
                emptyList()
            }
            return FreeTimeResult(mergedBusy = emptyList(), free = free)
        }

        val mergedBusy = mergeBusyIntervals(clamped)

        val free = mutableListOf<TimeInterval>()
        var cursor = dayStartMinute

        for (interval in mergedBusy) {
            if (interval.startMinute > cursor) {
                val candidate = TimeInterval(cursor, interval.startMinute)
                if (candidate.durationMinutes >= minFreeMinutes) {
                    free.add(candidate)
                }
            }
            if (interval.endMinute > cursor) {
                cursor = interval.endMinute
            }
        }

        if (cursor < dayEndMinute) {
            val candidate = TimeInterval(cursor, dayEndMinute)
            if (candidate.durationMinutes >= minFreeMinutes) {
                free.add(candidate)
            }
        }

        return FreeTimeResult(mergedBusy = mergedBusy, free = free)
    }

    private fun clampToDay(
        interval: TimeInterval,
        dayStartMinute: Int,
        dayEndMinute: Int
    ): TimeInterval? {
        val start = maxOf(interval.startMinute, dayStartMinute)
        val end = minOf(interval.endMinute, dayEndMinute)
        return if (end <= start) null else TimeInterval(start, end)
    }

    private fun mergeBusyIntervals(intervals: List<TimeInterval>): List<TimeInterval> {
        if (intervals.isEmpty()) return emptyList()

        val result = mutableListOf<TimeInterval>()
        var current = intervals[0]

        for (i in 1 until intervals.size) {
            val next = intervals[i]
            if (next.startMinute <= current.endMinute) {
                current = TimeInterval(
                    startMinute = current.startMinute,
                    endMinute = maxOf(current.endMinute, next.endMinute)
                )
            } else {
                result.add(current)
                current = next
            }
        }

        result.add(current)
        return result
    }
}

object IntervalFormatter {

    fun formatHourMinute(minuteOfDay: Int): String {
        val clamped = minuteOfDay.coerceIn(0, 24 * 60)
        val hours = clamped / 60
        val minutes = clamped % 60
        return "%02d:%02d".format(hours, minutes)
    }

    fun formatRange(interval: TimeInterval): String {
        return "${formatHourMinute(interval.startMinute)}–${formatHourMinute(interval.endMinute)}"
    }
}
