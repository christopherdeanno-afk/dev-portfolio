package com.example.silentcommunicatortextboard

import com.example.silentcommunicatortextboard.data.SimplePhraseHistory
import org.junit.Assert.assertEquals
import org.junit.Test

class SimplePhraseHistoryTest {

    @Test
    fun addPhrase_insertsAtFrontAndTruncates() {
        val initial = listOf("HELLO", "WORLD")
        val updated = SimplePhraseHistory.addPhrase(initial, "NEW", maxSize = 3)
        assertEquals(listOf("NEW", "HELLO", "WORLD"), updated)
    }

    @Test
    fun addPhrase_movesExistingToFront() {
        val initial = listOf("ONE", "TWO", "THREE")
        val updated = SimplePhraseHistory.addPhrase(initial, "TWO", maxSize = 5)
        assertEquals(listOf("TWO", "ONE", "THREE"), updated)
    }

    @Test
    fun addPhrase_ignoresBlank() {
        val initial = listOf("HELLO")
        val updated = SimplePhraseHistory.addPhrase(initial, "   ")
        assertEquals(initial, updated)
    }

    @Test
    fun addPhrase_respectsMaxSize() {
        val initial = listOf("ONE", "TWO", "THREE")
        val updated = SimplePhraseHistory.addPhrase(initial, "FOUR", maxSize = 3)
        // FOUR added at front, oldest (THREE) dropped
        assertEquals(listOf("FOUR", "ONE", "TWO"), updated)
    }

    @Test
    fun addPhrase_multipleAddsMaintainOrderAndLimit() {
        var history: List<String> = emptyList()
        history = SimplePhraseHistory.addPhrase(history, "ONE", maxSize = 3)
        history = SimplePhraseHistory.addPhrase(history, "TWO", maxSize = 3)
        history = SimplePhraseHistory.addPhrase(history, "THREE", maxSize = 3)
        history = SimplePhraseHistory.addPhrase(history, "FOUR", maxSize = 3)

        // Expect last three unique phrases in most-recent-first order
        assertEquals(listOf("FOUR", "THREE", "TWO"), history)
    }
}
