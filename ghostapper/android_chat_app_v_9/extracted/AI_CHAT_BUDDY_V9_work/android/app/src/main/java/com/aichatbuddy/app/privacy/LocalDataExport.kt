package com.aichatbuddy.app.privacy

import com.aichatbuddy.app.db.ChatDao
import org.json.JSONArray
import org.json.JSONObject

class LocalDataExport(private val dao: ChatDao) {
    suspend fun exportConversation(conversationId: String): String {
        val messages = dao.messagesNow(conversationId)
        val arr = JSONArray()
        messages.forEach {
            arr.put(JSONObject()
                .put("id", it.id)
                .put("conversation_id", it.conversationId)
                .put("role", it.role)
                .put("content", it.content)
                .put("created_at", it.createdAt)
                .put("local_only", it.localOnly)
                .put("send_status", it.sendStatus))
        }
        return JSONObject()
            .put("status", "SUCCESS")
            .put("scope", "single_conversation")
            .put("conversation_id", conversationId)
            .put("messages", arr)
            .toString(2)
    }

    suspend fun exportAllLocalChat(): String {
        val conversations = dao.conversationsNow()
        val root = JSONObject().put("status", "SUCCESS").put("scope", "all_local_chat")
        val convs = JSONArray()
        conversations.forEach { c ->
            val msgs = JSONArray()
            dao.messagesNow(c.id).forEach {
                msgs.put(JSONObject().put("role", it.role).put("content", it.content).put("created_at", it.createdAt))
            }
            convs.put(JSONObject().put("id", c.id).put("title", c.title).put("created_at", c.createdAt).put("updated_at", c.updatedAt).put("messages", msgs))
        }
        return root.put("conversations", convs).toString(2)
    }
}
