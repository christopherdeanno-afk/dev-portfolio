package com.example.freetimewidget

import com.example.freetimewidget.domain.FreeTimeCalculator
import com.example.freetimewidget.domain.TimeInterval
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class FreeTimeCalculatorTest {

    @Test
    fun noBusyEvents_returnsWholeDayFree() {
        val result = FreeTimeCalculator.computeFreeTime(
            busy = emptyList(),
            dayStartMinute = 0,
            dayEndMinute = 24 * 60,
            minFreeMinutes = 0
        )

        assertTrue(result.mergedBusy.isEmpty())
        assertEquals(1, result.free.size)
        assertEquals(0, result.free[0].startMinute)
        assertEquals(24 * 60, result.free[0].endMinute)
    }

    @Test
    fun singleBusyEvent_insideDay_producesTwoFreeBlocks() {
        val busy = listOf(
            TimeInterval(startMinute = 9 * 60, endMinute = 10 * 60)
        )

        val result = FreeTimeCalculator.computeFreeTime(
            busy = busy,
            dayStartMinute = 8 * 60,
            dayEndMinute = 12 * 60,
            minFreeMinutes = 0
        )

        assertEquals(1, result.mergedBusy.size)
        assertEquals(2, result.free.size)

        val morning = result.free[0]
        val afternoon = result.free[1]

        assertEquals(8 * 60, morning.startMinute)
        assertEquals(9 * 60, morning.endMinute)

        assertEquals(10 * 60, afternoon.startMinute)
        assertEquals(12 * 60, afternoon.endMinute)
    }

    @Test
    fun overlappingBusyEvents_areMerged() {
        val busy = listOf(
            TimeInterval(startMinute = 9 * 60, endMinute = 10 * 60),
            TimeInterval(startMinute = 9 * 60 + 30, endMinute = 11 * 60),
            TimeInterval(startMinute = 13 * 60, endMinute = 14 * 60)
        )

        val result = FreeTimeCalculator.computeFreeTime(
            busy = busy,
            dayStartMinute = 8 * 60,
            dayEndMinute = 18 * 60,
            minFreeMinutes = 0
        )

        assertEquals(2, result.mergedBusy.size)

        val first = result.mergedBusy[0]
        val second = result.mergedBusy[1]

        assertEquals(9 * 60, first.startMinute)
        assertEquals(11 * 60, first.endMinute)

        assertEquals(13 * 60, second.startMinute)
        assertEquals(14 * 60, second.endMinute)
    }

    @Test
    fun eventsOutsideDay_areClampedOrDiscarded() {
        val busy = listOf(
            TimeInterval(startMinute = -60, endMinute = 60), // overlaps day start
            TimeInterval(startMinute = 23 * 60, endMinute = 25 * 60), // overlaps day end
            TimeInterval(startMinute = -120, endMinute = -60) // completely before day
        )

        val result = FreeTimeCalculator.computeFreeTime(
            busy = busy,
            dayStartMinute = 0,
            dayEndMinute = 24 * 60,
            minFreeMinutes = 0
        )

        assertEquals(2, result.mergedBusy.size)

        val first = result.mergedBusy[0]
        val second = result.mergedBusy[1]

        assertEquals(0, first.startMinute)
        assertEquals(60, first.endMinute)

        assertEquals(23 * 60, second.startMinute)
        assertEquals(24 * 60, second.endMinute)
    }

    @Test
    fun minFreeMinutes_filtersShortGaps() {
        val busy = listOf(
            TimeInterval(startMinute = 9 * 60, endMinute = 10 * 60),
            TimeInterval(startMinute = 10 * 60 + 5, endMinute = 11 * 60)
        )

        val result = FreeTimeCalculator.computeFreeTime(
            busy = busy,
            dayStartMinute = 9 * 60,
            dayEndMinute = 12 * 60,
            minFreeMinutes = 30
        )

        assertEquals(1, result.free.size)
        val free = result.free[0]
        assertEquals(11 * 60, free.startMinute)
        assertEquals(12 * 60, free.endMinute)
    }
}
