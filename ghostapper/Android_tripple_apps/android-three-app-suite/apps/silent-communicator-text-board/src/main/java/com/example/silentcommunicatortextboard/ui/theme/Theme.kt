package com.example.silentcommunicatortextboard.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable

private val DarkColorScheme = darkColorScheme(
    primary = AccentBlue,
    onPrimary = WhiteText,
    background = BlackBackground,
    onBackground = WhiteText
)

private val LightColorScheme = lightColorScheme(
    primary = AccentBlue,
    onPrimary = WhiteText,
    background = BlackBackground,
    onBackground = WhiteText
)

@Composable
fun SilentCommunicatorTextBoardTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    val colorScheme = if (darkTheme) DarkColorScheme else LightColorScheme

    MaterialTheme(
        colorScheme = colorScheme,
        typography = Typography,
        content = content
    )
}
