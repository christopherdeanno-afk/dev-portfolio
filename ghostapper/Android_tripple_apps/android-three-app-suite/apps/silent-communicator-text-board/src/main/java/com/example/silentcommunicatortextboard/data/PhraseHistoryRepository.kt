package com.example.silentcommunicatortextboard.data

import android.content.Context
import android.content.SharedPreferences
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.platform.LocalContext

/**
 * Very small, local-only persistence layer for phrase history.
 *
 * Implementation intentionally simple: a single newline-separated string in SharedPreferences.
 */
class PhraseHistoryRepository(private val sharedPreferences: SharedPreferences) {

    private val keyPhrases = "phrases"

    fun loadHistory(): List<String> {
        val raw = sharedPreferences.getString(keyPhrases, null) ?: return emptyList()
        return raw.split('\n').map { it.trim() }.filter { it.isNotEmpty() }
    }

    fun saveHistory(history: List<String>) {
        val value = history.joinToString(separator = "\n")
        val saved = sharedPreferences.edit().putString(keyPhrases, value).commit()
        check(saved) { "Failed to persist silent-board phrase history to SharedPreferences" }
    }

    fun addPhrase(phrase: String, maxSize: Int = SimplePhraseHistory.DEFAULT_MAX_SIZE): List<String> {
        val current = loadHistory()
        val updated = SimplePhraseHistory.addPhrase(current, phrase, maxSize)
        saveHistory(updated)
        return updated
    }

    fun clearHistory() {
        val cleared = sharedPreferences.edit().remove(keyPhrases).commit()
        check(cleared) { "Failed to clear silent-board phrase history from SharedPreferences" }
    }
}

@Composable
fun rememberPhraseHistoryRepository(): PhraseHistoryRepository {
    val context: Context = LocalContext.current
    return remember {
        val prefs = context.getSharedPreferences("silent_board_history", Context.MODE_PRIVATE)
        PhraseHistoryRepository(prefs)
    }
}
