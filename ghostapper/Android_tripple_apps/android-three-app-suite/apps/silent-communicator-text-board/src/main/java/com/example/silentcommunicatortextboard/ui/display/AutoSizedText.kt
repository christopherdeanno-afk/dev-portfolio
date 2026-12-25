package com.example.silentcommunicatortextboard.ui.display

import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.text.TextMeasurer
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.material3.Text

/**
 * Text composable that attempts to scale the font size so the content fits within
 * the available box, within a [minFontSize]..[maxFontSize] range.
 *
 * This is a best-effort implementation and is NOT_VERIFIED on real devices yet,
 * but is designed to be conservative and avoid microscopic text.
 */
@Composable
fun AutoSizedText(
    text: String,
    modifier: Modifier = Modifier,
    minFontSize: TextUnit = 32.sp,
    maxFontSize: TextUnit = 160.sp,
    textStyle: TextStyle = TextStyle(fontWeight = FontWeight.Bold),
    textAlign: TextAlign = TextAlign.Center
) {
    if (text.isBlank()) {
        Text(
            text = "",
            modifier = modifier,
            style = textStyle,
            textAlign = textAlign
        )
        return
    }

    BoxWithConstraints(modifier = modifier) {
        val measurer = rememberTextMeasurer()
        val density = LocalDensity.current

        val availableWidthPx = with(density) { maxWidth.coerceAtLeast(1.dp).toPx() }
        val availableHeightPx = with(density) { maxHeight.coerceAtLeast(1.dp).toPx() }

        val chosenFontSize = remember(text, availableWidthPx, availableHeightPx) {
            calculateBestFontSize(
                text = text,
                measurer = measurer,
                availableWidthPx = availableWidthPx,
                availableHeightPx = availableHeightPx,
                minFontSizeSp = minFontSize.value,
                maxFontSizeSp = maxFontSize.value,
                baseStyle = textStyle,
                textAlign = textAlign
            ).sp
        }

        Text(
            text = text,
            modifier = Modifier.fillMaxSize(),
            style = textStyle.copy(fontSize = chosenFontSize),
            textAlign = textAlign
        )
    }
}

private fun calculateBestFontSize(
    text: String,
    measurer: TextMeasurer,
    availableWidthPx: Float,
    availableHeightPx: Float,
    minFontSizeSp: Float,
    maxFontSizeSp: Float,
    baseStyle: TextStyle,
    textAlign: TextAlign
): Float {
    if (availableWidthPx <= 0f || availableHeightPx <= 0f) {
        return minFontSizeSp
    }

    var low = minFontSizeSp
    var high = maxFontSizeSp
    var best = minFontSizeSp

    val widthInt = availableWidthPx.toInt().coerceAtLeast(1)
    val heightInt = availableHeightPx.toInt().coerceAtLeast(1)

    repeat(10) {
        val candidate = (low + high) / 2f
        val layoutResult = measurer.measure(
            text = AnnotatedString(text),
            style = baseStyle.copy(fontSize = candidate.sp, textAlign = textAlign),
            constraints = Constraints(maxWidth = widthInt, maxHeight = heightInt)
        )

        val fitsWidth = layoutResult.size.width <= widthInt
        val fitsHeight = layoutResult.size.height <= heightInt

        if (fitsWidth && fitsHeight) {
            best = candidate
            low = candidate // try larger
        } else {
            high = candidate // too big, shrink
        }
    }

    return best.coerceIn(minFontSizeSp, maxFontSizeSp)
}
