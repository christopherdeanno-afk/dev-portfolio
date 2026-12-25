package com.example.localfirsthabittracker.data

import androidx.room.ColumnInfo
import androidx.room.Entity
import androidx.room.ForeignKey
import androidx.room.Index
import androidx.room.PrimaryKey

/**
 * One completion/check-in for a habit on one local calendar day.
 *
 * dateEpochDay uses java.time.LocalDate.toEpochDay() so the record is timezone-safe
 * after it has been created. The UI intentionally stores one row per habit/day.
 */
@Entity(
    tableName = "habit_check_ins",
    foreignKeys = [
        ForeignKey(
            entity = Habit::class,
            parentColumns = ["id"],
            childColumns = ["habit_id"],
            onDelete = ForeignKey.CASCADE
        )
    ],
    indices = [
        Index(value = ["habit_id"]),
        Index(value = ["habit_id", "date_epoch_day"], unique = true)
    ]
)
data class HabitCheckIn(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    @ColumnInfo(name = "habit_id") val habitId: Long,
    @ColumnInfo(name = "date_epoch_day") val dateEpochDay: Long,
    @ColumnInfo(name = "created_at") val createdAtMillis: Long = System.currentTimeMillis()
)
