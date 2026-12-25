package com.example.freetimewidget

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Button
import androidx.compose.runtime.Composable
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import com.example.freetimewidget.compliance.PlayCompliancePlaceholderPanel
import com.example.freetimewidget.ui.screens.FreeTimeScreen
import com.example.freetimewidget.ui.theme.FreeTimeCalendarWidgetTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            FreeTimeCalendarWidgetTheme {
                FreeTimeAppRoot()
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FreeTimeAppRoot() {
    val isSettings = remember { mutableStateOf(false) }

    Scaffold(
        topBar = {
            TopAppBar(title = { Text(text = if (isSettings.value) "Free Time Calendar Widget – Settings" else "Free Time Calendar Widget") })
        }
    ) { innerPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
                .padding(16.dp)
        ) {
            if (isSettings.value) {
                PlayCompliancePlaceholderPanel()
            } else {
                FreeTimeScreen(
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxWidth()
                )
            }
            Button(onClick = { isSettings.value = !isSettings.value }) {
                Text(text = if (isSettings.value) "Back to Calendar" else "Open Settings")
            }
        }
    }
}
