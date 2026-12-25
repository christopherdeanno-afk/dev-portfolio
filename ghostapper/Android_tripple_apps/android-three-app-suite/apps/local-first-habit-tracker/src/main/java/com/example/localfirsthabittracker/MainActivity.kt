package com.example.localfirsthabittracker

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.runtime.Composable
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.example.localfirsthabittracker.compliance.PlayCompliancePlaceholderPanel
import com.example.localfirsthabittracker.ui.home.HabitListScreen
import com.example.localfirsthabittracker.ui.theme.LocalFirstHabitTrackerTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            LocalFirstHabitTrackerTheme {
                HabitTrackerAppRoot()
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HabitTrackerAppRoot() {
    val isSettings = remember { mutableStateOf(false) }

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Text(
                        text = if (isSettings.value) {
                            "Local-First Habit Tracker – Settings"
                        } else {
                            "Local-First Habit Tracker (MVP Scaffold)"
                        }
                    )
                }
            )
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
                Text(
                    text = "Settings screen also remains the future home for local backup/export and app options.",
                    style = MaterialTheme.typography.bodyLarge,
                    modifier = Modifier.padding(top = 16.dp)
                )
            } else {
                HabitListScreen(
                    modifier = Modifier
                        .weight(1f)
                        .fillMaxWidth()
                )
            }
            Button(
                onClick = { isSettings.value = !isSettings.value },
                modifier = Modifier.padding(top = 16.dp)
            ) {
                Text(text = if (isSettings.value) "Back to Home" else "Open Settings")
            }
        }
    }
}
