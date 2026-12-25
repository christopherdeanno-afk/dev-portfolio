package com.aichatbuddy.app.data

import com.aichatbuddy.app.db.*
import com.aichatbuddy.app.network.*
import java.util.UUID

class ChatRepository(private val dao: ChatDao, private val api: BackendApi) {
    fun conversations() = dao.conversations()
    fun messages(id: String) = dao.messages(id)
    suspend fun messagesNow(id: String) = dao.messagesNow(id)

    suspend fun newConversation(title: String = "New chat"): String {
        val now = System.currentTimeMillis()
        val id = UUID.randomUUID().toString()
        dao.upsertConversation(ConversationEntity(id, title, now, now))
        return id
    }

    suspend fun renameConversation(id: String, title: String) {
        dao.renameConversation(id, title.take(120), System.currentTimeMillis())
    }

    private suspend fun saveChatHistoryEnabled(): Boolean = dao.settingValue("save_chat_history")?.toBooleanStrictOrNull() ?: true
    private suspend fun dataSharingOptOut(): Boolean = dao.settingValue("data_sharing_opt_out")?.toBooleanStrictOrNull() ?: true
    private suspend fun adsPersonalizationOptOut(): Boolean = dao.settingValue("ads_personalization_opt_out")?.toBooleanStrictOrNull() ?: true

    private fun safeTrim(value: String, max: Int): String = value.replace(Regex("\\s+"), " ").trim().take(max)

    private suspend fun buildRecentLocalContext(conversationId: String): List<Map<String, String>> {
        if (!saveChatHistoryEnabled()) return emptyList()
        val memory = dao.localMemoryNow(conversationId, 10).asReversed().map {
            mapOf("role" to "user", "content" to "Local device memory note: ${safeTrim(it.summary, 700)}")
        }
        val recentMessages = dao.recentMessagesNow(conversationId, 12).asReversed().map {
            mapOf("role" to it.role, "content" to safeTrim(it.content, 900))
        }
        return (memory + recentMessages).takeLast(22)
    }

    private suspend fun rememberLocalContext(conversationId: String, userText: String, assistantText: String) {
        if (!saveChatHistoryEnabled()) return
        val summary = "User asked: ${safeTrim(userText, 420)} | Buddy replied: ${safeTrim(assistantText, 520)}"
        dao.insertLocalMemory(LocalContextMemoryEntity(UUID.randomUUID().toString(), conversationId, summary, createdAt = System.currentTimeMillis()))
        dao.trimLocalMemory(conversationId, 40)
    }

    suspend fun send(token: String, conversationId: String, text: String): Result<ChatResponse> {
        val now = System.currentTimeMillis()
        val shouldSave = saveChatHistoryEnabled()
        val existing = dao.conversationNow(conversationId)
        if (existing == null) {
            dao.upsertConversation(ConversationEntity(conversationId, text.take(60).ifBlank { "New chat" }, now, now))
        } else {
            dao.upsertConversation(existing.copy(updatedAt = now))
        }
        val userMessageId = UUID.randomUUID().toString()
        val user = MessageEntity(userMessageId, conversationId, "user", text, now, true, "SENDING")
        if (shouldSave) dao.insertMessage(user)
        return runCatching {
            val response = api.chat(
                "Bearer $token",
                ChatRequest(
                    conversation_id = conversationId,
                    user_message = text,
                    recent_local_context = buildRecentLocalContext(conversationId),
                    data_sharing_opt_out = dataSharingOptOut(),
                    ads_enabled = !adsPersonalizationOptOut()
                )
            )
            if (shouldSave) {
                dao.insertMessage(user.copy(sendStatus = "SENT"))
                dao.insertMessage(
                    MessageEntity(
                        UUID.randomUUID().toString(),
                        conversationId,
                        "assistant",
                        response.assistant_message,
                        System.currentTimeMillis(),
                        true,
                        "RECEIVED"
                    )
                )
                rememberLocalContext(conversationId, text, response.assistant_message)
            }
            response
        }.onFailure {
            if (shouldSave) {
                dao.insertMessage(user.copy(sendStatus = "FAILED"))
                dao.insertMessage(
                    MessageEntity(
                        UUID.randomUUID().toString(),
                        conversationId,
                        "assistant",
                        "Backend request failed: ${it.message ?: it::class.java.simpleName}",
                        System.currentTimeMillis(),
                        true,
                        "ERROR"
                    )
                )
            }
        }
    }

    suspend fun clearConversation(id: String) {
        dao.clearConversation(id)
        dao.clearLocalMemory(id)
    }

    suspend fun deleteConversation(id: String) {
        dao.clearConversation(id)
        dao.clearLocalMemory(id)
        dao.deleteConversation(id)
    }

    suspend fun deleteAllData() {
        dao.deleteAllMessages()
        dao.deleteAllLocalMemory()
        dao.deleteAllConversations()
    }
}

class AuthRepository(private val api: BackendApi) {
    suspend fun login(email: String, password: String) = api.login(LoginRequest(email, password))
    suspend fun register(email: String, password: String) = api.register(RegisterRequest(email, password))
    suspend fun me(token: String) = api.me("Bearer $token")
}
