package com.example.silentcommunicatortextboard

import android.content.pm.ActivityInfo
import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextField
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.silentcommunicatortextboard.compliance.PlayCompliancePlaceholderPanel
import com.example.silentcommunicatortextboard.data.FeatureConfig
import com.example.silentcommunicatortextboard.data.rememberPhraseHistoryRepository
import com.example.silentcommunicatortextboard.ui.display.AutoSizedText
import com.example.silentcommunicatortextboard.ui.theme.SilentCommunicatorTextBoardTheme

class MainActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            SilentCommunicatorTextBoardTheme {
                SilentBoardApp(
                    onEnterDisplayMode = { enableDisplayMode() },
                    onExitDisplayMode = { disableDisplayMode() }
                )
            }
        }
    }

    private fun enableDisplayMode() {
        // Orientation and brightness handling: ACTIVE but NOT_VERIFIED.
        requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        val lp = window.attributes
        lp.screenBrightness = WindowManager.LayoutParams.BRIGHTNESS_OVERRIDE_FULL
        window.attributes = lp
    }

    private fun disableDisplayMode() {
        requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED
        window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        val lp = window.attributes
        lp.screenBrightness = WindowManager.LayoutParams.BRIGHTNESS_OVERRIDE_NONE
        window.attributes = lp
    }
}

@Composable
fun SilentBoardApp(
    onEnterDisplayMode: () -> Unit,
    onExitDisplayMode: () -> Unit
) {
    val historyRepository = rememberPhraseHistoryRepository()
    val isDisplayMode = remember { mutableStateOf(false) }
    val isSettings = remember { mutableStateOf(false) }
    val message = remember { mutableStateOf("") }
    val historyState = remember { mutableStateOf(historyRepository.loadHistory()) }

    LaunchedEffect(isDisplayMode.value) {
        if (isDisplayMode.value) onEnterDisplayMode() else onExitDisplayMode()
    }

    if (isDisplayMode.value) {
        SilentBoardDisplayScreen(
            text = message.value,
            onExit = {
                isDisplayMode.value = false
            }
        )
    } else if (isSettings.value) {
        SilentBoardSettingsScreen(onBack = { isSettings.value = false })
    } else {
        SilentBoardInputScreen(
            message = message.value,
            onMessageChange = { message.value = it },
            onDisplay = {
                if (message.value.isNotBlank()) {
                    historyState.value = historyRepository.addPhrase(
                        message.value,
                        maxSize = FeatureConfig.effectiveHistoryMax
                    )
                    isDisplayMode.value = true
                }
            },
            history = historyState.value,
            onSelectHistory = { selected ->
                message.value = selected
            },
            onClearHistory = {
                historyRepository.clearHistory()
                historyState.value = emptyList()
            },
            onOpenSettings = { isSettings.value = true }
        )
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SilentBoardInputScreen(
    message: String,
    onMessageChange: (String) -> Unit,
    onDisplay: () -> Unit,
    history: List<String>,
    onSelectHistory: (String) -> Unit,
    onClearHistory: () -> Unit,
    onOpenSettings: () -> Unit
) {
    Scaffold(
        topBar = {
            TopAppBar(title = { Text("Silent Communicator Text Board (MVP Scaffold)") })
        }
    ) { innerPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
                .padding(16.dp),
            verticalArrangement = Arrangement.Center,
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            TextField(
                value = message,
                onValueChange = onMessageChange,
                label = { Text("Type your message") },
                supportingText = { Text("${message.length} characters") },
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(bottom = 16.dp)
            )
            Button(onClick = onDisplay, enabled = message.isNotBlank()) {
                Text("Display")
            }
            Button(onClick = onOpenSettings, modifier = Modifier.padding(top = 8.dp)) {
                Text("Open Settings")
            }
            Text(
                text = "Brightness/orientation and text sizing are ACTIVE but NOT_VERIFIED on real devices.",
                style = MaterialTheme.typography.bodySmall,
                modifier = Modifier.padding(top = 16.dp)
            )

            if (history.isNotEmpty()) {
                Spacer(modifier = Modifier.height(24.dp))
                Text(
                    text = "Recent messages",
                    style = MaterialTheme.typography.titleMedium,
                    modifier = Modifier.align(Alignment.Start)
                )
                Spacer(modifier = Modifier.height(8.dp))
                Button(
                    onClick = onClearHistory,
                    modifier = Modifier.align(Alignment.Start)
                ) {
                    Text("Clear history")
                }
                Spacer(modifier = Modifier.height(8.dp))
                LazyColumn(
                    modifier = Modifier
                        .fillMaxWidth()
                        .weight(1f)
                        .padding(top = 4.dp)
                ) {
                    items(history) { phrase ->
                        Text(
                            text = phrase,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis,
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(vertical = 4.dp)
                                .clickable { onSelectHistory(phrase) },
                            style = MaterialTheme.typography.bodyMedium
                        )
                    }
                }
            }
        }
    }
}


@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SilentBoardSettingsScreen(onBack: () -> Unit) {
    Scaffold(
        topBar = { TopAppBar(title = { Text("Silent Communicator – Settings") }) }
    ) { innerPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
                .padding(16.dp)
        ) {
            PlayCompliancePlaceholderPanel()
            Button(onClick = onBack, modifier = Modifier.padding(top = 16.dp)) {
                Text("Back to Board")
            }
        }
    }
}

@Composable
fun SilentBoardDisplayScreen(
    text: String,
    onExit: () -> Unit
) {
    // NOTE: Text sizing uses a best-effort AutoSizedText algorithm. Behavior is ACTIVE but NOT_VERIFIED on real devices.
    Box(
        modifier = Modifier
            .fillMaxSize()
            .clickable { onExit() },
        contentAlignment = Alignment.Center
    ) {
        AutoSizedText(
            text = text,
            modifier = Modifier
                .fillMaxSize()
                .padding(16.dp),
            textAlign = TextAlign.Center
        )
    }
}
