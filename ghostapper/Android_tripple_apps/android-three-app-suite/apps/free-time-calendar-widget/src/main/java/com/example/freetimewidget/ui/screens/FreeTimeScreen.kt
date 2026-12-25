package com.example.freetimewidget.ui.screens

import android.Manifest
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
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
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.example.freetimewidget.data.CalendarRepository
import com.example.freetimewidget.domain.FreeTimeCalculator
import com.example.freetimewidget.domain.IntervalFormatter
import com.example.freetimewidget.domain.TimeInterval
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.time.LocalDate

private sealed interface CalendarUiState {
    data object NeedsPermission : CalendarUiState
    data object Loading : CalendarUiState
    data class Loaded(
        val date: LocalDate,
        val busy: List<TimeInterval>,
        val free: List<TimeInterval>
    ) : CalendarUiState
    data class Failed(val message: String) : CalendarUiState
}

@Composable
fun FreeTimeScreen(modifier: Modifier = Modifier) {
    val context = LocalContext.current
    val repository = remember(context) { CalendarRepository(context) }
    val today = remember { LocalDate.now() }

    var hasPermission by remember { mutableStateOf(repository.hasReadCalendarPermission()) }
    var refreshToken by remember { mutableStateOf(0) }
    var uiState: CalendarUiState by remember {
        mutableStateOf(
            if (hasPermission) CalendarUiState.Loading else CalendarUiState.NeedsPermission
        )
    }

    val permissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { granted ->
        hasPermission = granted
        uiState = if (granted) CalendarUiState.Loading else CalendarUiState.NeedsPermission
    }

    LaunchedEffect(hasPermission, today, refreshToken) {
        if (!hasPermission) return@LaunchedEffect

        uiState = CalendarUiState.Loading
        uiState = runCatching {
            withContext(Dispatchers.IO) {
                val busy = repository.getBusyIntervalsForDate(today)
                val result = FreeTimeCalculator.computeFreeTime(
                    busy = busy,
                    dayStartMinute = 8 * 60,
                    dayEndMinute = 22 * 60,
                    minFreeMinutes = 15
                )
                CalendarUiState.Loaded(
                    date = today,
                    busy = result.mergedBusy,
                    free = result.free
                )
            }
        }.getOrElse { throwable ->
            CalendarUiState.Failed(
                message = throwable.message ?: throwable::class.java.simpleName
            )
        }
    }

    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(16.dp)
    ) {
        Text(
            text = "Free time today",
            style = MaterialTheme.typography.titleMedium
        )
        Text(
            text = "Reads your local Android calendars and shows open blocks from 08:00–22:00.",
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.secondary
        )
        Spacer(modifier = Modifier.height(16.dp))

        when (val state = uiState) {
            CalendarUiState.NeedsPermission -> {
                Text(
                    text = "Calendar permission is required to calculate real free time. Without it the app refuses to show fake availability.",
                    style = MaterialTheme.typography.bodyMedium
                )
                Button(
                    onClick = { permissionLauncher.launch(Manifest.permission.READ_CALENDAR) },
                    modifier = Modifier.padding(top = 12.dp)
                ) {
                    Text("Grant calendar permission")
                }
            }

            CalendarUiState.Loading -> {
                Text(
                    text = "Loading calendar events…",
                    style = MaterialTheme.typography.bodyMedium
                )
            }

            is CalendarUiState.Failed -> {
                Text(
                    text = "Calendar read failed: ${state.message}",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.error
                )
                OutlinedButton(
                    onClick = { refreshToken++ },
                    modifier = Modifier.padding(top = 12.dp)
                ) {
                    Text("Retry")
                }
            }

            is CalendarUiState.Loaded -> {
                Text(
                    text = "Busy blocks found: ${state.busy.size}",
                    style = MaterialTheme.typography.bodyMedium
                )
                Spacer(modifier = Modifier.height(8.dp))

                if (state.free.isEmpty()) {
                    Text(
                        text = "No free blocks of at least 15 minutes found between 08:00 and 22:00.",
                        style = MaterialTheme.typography.bodyMedium
                    )
                } else {
                    Text(
                        text = "Open blocks",
                        style = MaterialTheme.typography.titleSmall
                    )
                    LazyColumn(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(top = 8.dp)
                    ) {
                        items(state.free) { interval ->
                            Text(
                                text = IntervalFormatter.formatRange(interval),
                                style = MaterialTheme.typography.bodyLarge,
                                modifier = Modifier.padding(vertical = 4.dp)
                            )
                        }
                    }
                }
            }
        }
    }
}
