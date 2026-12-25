package com.aichatbuddy.app.db

import androidx.room.*
import kotlinx.coroutines.flow.Flow

@Entity(tableName = "conversations")
data class ConversationEntity(
    @PrimaryKey val id: String,
    val title: String,
    val createdAt: Long,
    val updatedAt: Long
)

@Entity(tableName = "messages", indices = [Index("conversationId")])
data class MessageEntity(
    @PrimaryKey val id: String,
    val conversationId: String,
    val role: String,
    val content: String,
    val createdAt: Long,
    val localOnly: Boolean = true,
    val sendStatus: String = "LOCAL",
    val tokenEstimate: Int? = null
)

@Entity(tableName = "local_context_memory", indices = [Index("conversationId"), Index("createdAt")])
data class LocalContextMemoryEntity(
    @PrimaryKey val id: String,
    val conversationId: String,
    val summary: String,
    val source: String = "LOCAL_ROLLING_CONTEXT",
    val createdAt: Long
)

@Entity(tableName = "app_settings")
data class AppSettingEntity(@PrimaryKey val key: String, val value: String)

@Entity(tableName = "subscription_cache")
data class SubscriptionCacheEntity(
    @PrimaryKey val id: String = "current",
    val tier: String = "unknown",
    val adsEnabled: Boolean = true,
    val status: String = "NOT_CONFIGURED",
    val updatedAt: Long = 0
)

@Dao
interface ChatDao {
    @Query("SELECT * FROM conversations ORDER BY updatedAt DESC")
    fun conversations(): Flow<List<ConversationEntity>>

    @Query("SELECT * FROM conversations ORDER BY updatedAt DESC")
    suspend fun conversationsNow(): List<ConversationEntity>

    @Query("SELECT * FROM messages WHERE conversationId=:id ORDER BY createdAt ASC")
    fun messages(id: String): Flow<List<MessageEntity>>

    @Query("SELECT * FROM messages WHERE conversationId=:id ORDER BY createdAt ASC")
    suspend fun messagesNow(id: String): List<MessageEntity>

    @Query("SELECT * FROM messages WHERE conversationId=:id ORDER BY createdAt DESC LIMIT :limit")
    suspend fun recentMessagesNow(id: String, limit: Int): List<MessageEntity>

    @Query("SELECT * FROM conversations WHERE id=:id LIMIT 1")
    suspend fun conversationNow(id: String): ConversationEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertConversation(c: ConversationEntity)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertMessage(m: MessageEntity)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertLocalMemory(m: LocalContextMemoryEntity)

    @Query("SELECT * FROM local_context_memory WHERE conversationId=:conversationId ORDER BY createdAt DESC LIMIT :limit")
    suspend fun localMemoryNow(conversationId: String, limit: Int): List<LocalContextMemoryEntity>

    @Query("DELETE FROM local_context_memory WHERE conversationId=:conversationId AND id NOT IN (SELECT id FROM local_context_memory WHERE conversationId=:conversationId ORDER BY createdAt DESC LIMIT :keep)")
    suspend fun trimLocalMemory(conversationId: String, keep: Int)

    @Query("DELETE FROM local_context_memory WHERE conversationId=:id")
    suspend fun clearLocalMemory(id: String)

    @Query("DELETE FROM local_context_memory")
    suspend fun deleteAllLocalMemory()

    @Query("UPDATE conversations SET title=:title, updatedAt=:updatedAt WHERE id=:id")
    suspend fun renameConversation(id: String, title: String, updatedAt: Long)

    @Query("DELETE FROM messages WHERE conversationId=:id")
    suspend fun clearConversation(id: String)

    @Query("DELETE FROM messages")
    suspend fun deleteAllMessages()

    @Query("DELETE FROM conversations")
    suspend fun deleteAllConversations()

    @Query("DELETE FROM conversations WHERE id=:id")
    suspend fun deleteConversation(id: String)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertSetting(setting: AppSettingEntity)

    @Query("SELECT value FROM app_settings WHERE key=:key LIMIT 1")
    suspend fun settingValue(key: String): String?
}

@Database(
    entities = [ConversationEntity::class, MessageEntity::class, LocalContextMemoryEntity::class, AppSettingEntity::class, SubscriptionCacheEntity::class],
    version = 4,
    exportSchema = true
)
abstract class AppDatabase : RoomDatabase() {
    abstract fun chatDao(): ChatDao
}
