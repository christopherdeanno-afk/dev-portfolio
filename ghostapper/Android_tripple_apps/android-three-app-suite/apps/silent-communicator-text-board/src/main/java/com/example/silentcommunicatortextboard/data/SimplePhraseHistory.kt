package com.example.silentcommunicatortextboard.data

/**
 * Pure, testable utilities for managing a small list of recent phrases.
 *
 * All logic here is JVM-only so unit tests can run without Android.
 */
object SimplePhraseHistory {

    const val DEFAULT_MAX_SIZE: Int = 50

    /**
     * Returns a new history list with [newPhrase] inserted at the front.
     *
     * - Trims whitespace.
     * - Ignores empty phrases.
     * - De-duplicates by removing any existing identical entry.
     * - Enforces [maxSize] by truncating oldest entries.
     */
    fun addPhrase(
        current: List<String>,
        newPhrase: String,
        maxSize: Int = DEFAULT_MAX_SIZE
    ): List<String> {
        val normalized = newPhrase.trim()
        if (normalized.isEmpty()) return current

        val withoutDuplicate = current.filterNot { it == normalized }
        val updated = listOf(normalized) + withoutDuplicate

        return if (updated.size > maxSize) updated.take(maxSize) else updated
    }
}
