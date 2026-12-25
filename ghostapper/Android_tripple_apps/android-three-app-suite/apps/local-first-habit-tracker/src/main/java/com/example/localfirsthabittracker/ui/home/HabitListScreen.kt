package com.example.localfirsthabittracker.ui.home

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.AssistChip
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.example.localfirsthabittracker.data.Habit
import com.example.localfirsthabittracker.data.HabitRepository
import kotlinx.coroutines.launch
import java.time.LocalDate

@Composable
fun HabitListScreen(modifier: Modifier = Modifier) {
    val context = LocalContext.current
    val repository = remember(context) { HabitRepository.create(context) }
    val scope = rememberCoroutineScope()
    val today = remember { LocalDate.now() }

    val habits by repository.activeHabits.collectAsState(initial = emptyList())
    val checkIns by repository.observeCheckInsForDate(today).collectAsState(initial = emptyList())
    val completedToday = remember(checkIns) { checkIns.map { it.habitId }.toSet() }

    var newHabitName by remember { mutableStateOf("") }

    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(16.dp)
    ) {
        Text(
            text = "Habits",
            style = MaterialTheme.typography.titleMedium
        )
        Text(
            text = "Local-only tracker. Tap Done when you complete a habit today.",
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.secondary
        )

        OutlinedTextField(
            value = newHabitName,
            onValueChange = { newHabitName = it },
            label = { Text("New habit name") },
            singleLine = true,
            modifier = Modifier
                .fillMaxWidth()
                .padding(top = 8.dp)
        )

        Button(
            onClick = {
                scope.launch {
                    repository.addHabit(newHabitName)
                    newHabitName = ""
                }
            },
            enabled = newHabitName.isNotBlank(),
            modifier = Modifier
                .align(Alignment.End)
                .padding(top = 8.dp)
        ) {
            Text(text = "Add habit")
        }

        Spacer(modifier = Modifier.height(16.dp))

        if (habits.isEmpty()) {
            Text(
                text = "No active habits yet. Add one above to get started.",
                style = MaterialTheme.typography.bodyMedium
            )
        } else {
            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                items(habits, key = { it.id }) { habit ->
                    HabitRow(
                        habit = habit,
                        isDoneToday = completedToday.contains(habit.id),
                        onDoneClick = {
                            scope.launch {
                                if (completedToday.contains(habit.id)) {
                                    repository.undoDoneForDate(habit, today)
                                } else {
                                    repository.markDoneForDate(habit, today)
                                }
                            }
                        },
                        onArchiveClick = {
                            scope.launch {
                                repository.archiveHabit(habit)
                            }
                        }
                    )
                }
            }
        }
    }
}

@Composable
private fun HabitRow(
    habit: Habit,
    isDoneToday: Boolean,
    onDoneClick: () -> Unit,
    onArchiveClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Row(
        modifier = modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Column(
            modifier = Modifier.weight(1f)
        ) {
            Text(
                text = habit.name,
                style = MaterialTheme.typography.bodyLarge
            )
            if (habit.description.isNotBlank()) {
                Text(
                    text = habit.description,
                    style = MaterialTheme.typography.bodySmall
                )
            }
            if (isDoneToday) {
                AssistChip(
                    onClick = onDoneClick,
                    label = { Text("Done today") },
                    modifier = Modifier.padding(top = 4.dp)
                )
            }
        }
        Column(horizontalAlignment = Alignment.End) {
            if (isDoneToday) {
                OutlinedButton(onClick = onDoneClick) {
                    Text(text = "Undo")
                }
            } else {
                Button(onClick = onDoneClick) {
                    Text(text = "Done")
                }
            }
            TextButton(onClick = onArchiveClick) {
                Text(text = "Archive")
            }
        }
    }
}
