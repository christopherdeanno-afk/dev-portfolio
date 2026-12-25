package com.example.localfirsthabittracker.data

import android.content.Context
import kotlinx.coroutines.flow.Flow
import java.time.LocalDate

/**
 * Minimal repository sitting on top of HabitDao.
 *
 * This is intentionally small and direct so contractors can replace or extend it
 * without hunting through layers of abstraction.
 */
class HabitRepository private constructor(
    private val habitDao: HabitDao
) {

    /** Flow of active (non-archived) habits, newest first. */
    val activeHabits: Flow<List<Habit>> = habitDao.observeActiveHabits()

    fun observeCheckInsForDate(date: LocalDate = LocalDate.now()): Flow<List<HabitCheckIn>> {
        return habitDao.observeCheckInsForDate(date.toEpochDay())
    }

    /**
     * Insert a new habit with the given name/description.
     *
     * Fail-fast rule: blank names are programmer/user-flow errors at repository level.
     * The UI prevents blank submits, but this method also refuses them loudly for tests
     * and future call sites.
     */
    suspend fun addHabit(name: String, description: String = "") {
        val trimmedName = name.trim()
        require(trimmedName.isNotEmpty()) { "Habit name must not be blank" }

        val habit = Habit(
            name = trimmedName,
            description = description.trim()
        )
        habitDao.upsertHabit(habit)
    }

    /** Archive the given habit by id. */
    suspend fun archiveHabit(habit: Habit) {
        require(habit.id > 0L) { "Cannot archive a habit before Room assigns an id" }
        habitDao.archiveHabit(habit.id)
    }

    suspend fun markDoneForDate(habit: Habit, date: LocalDate = LocalDate.now()) {
        require(habit.id > 0L) { "Cannot check in a habit before Room assigns an id" }
        habitDao.insertCheckIn(
            HabitCheckIn(
                habitId = habit.id,
                dateEpochDay = date.toEpochDay()
            )
        )
    }

    suspend fun undoDoneForDate(habit: Habit, date: LocalDate = LocalDate.now()) {
        require(habit.id > 0L) { "Cannot undo a check-in before Room assigns an id" }
        habitDao.deleteCheckInForDate(habit.id, date.toEpochDay())
    }

    companion object {
        fun create(context: Context): HabitRepository {
            val db = HabitDatabase.getInstance(context)
            return HabitRepository(db.habitDao())
        }
    }
}
