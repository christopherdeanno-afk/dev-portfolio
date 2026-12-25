package com.example.localfirsthabittracker.data

import androidx.room.Dao
import androidx.room.Delete
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Update
import kotlinx.coroutines.flow.Flow

@Dao
interface HabitDao {
    @Query("SELECT * FROM habits WHERE is_archived = 0 ORDER BY created_at DESC")
    fun observeActiveHabits(): Flow<List<Habit>>

    @Query("SELECT * FROM habit_check_ins WHERE date_epoch_day = :dateEpochDay")
    fun observeCheckInsForDate(dateEpochDay: Long): Flow<List<HabitCheckIn>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertHabit(habit: Habit): Long

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertCheckIn(checkIn: HabitCheckIn): Long

    @Update
    suspend fun updateHabit(habit: Habit)

    @Delete
    suspend fun deleteHabit(habit: Habit)

    @Query("UPDATE habits SET is_archived = 1 WHERE id = :habitId")
    suspend fun archiveHabit(habitId: Long)

    @Query("DELETE FROM habit_check_ins WHERE habit_id = :habitId AND date_epoch_day = :dateEpochDay")
    suspend fun deleteCheckInForDate(habitId: Long, dateEpochDay: Long)
}
