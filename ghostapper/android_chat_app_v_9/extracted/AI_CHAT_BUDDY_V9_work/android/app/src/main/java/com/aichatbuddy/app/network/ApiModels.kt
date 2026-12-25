package com.aichatbuddy.app.network

data class LoginRequest(val email: String, val password: String)
data class RegisterRequest(val email: String, val password: String)
data class AuthResponse(val token: String, val user_id: Int, val status: String = "SUCCESS")
data class ConversationDto(val id: String, val title: String, val created_at: String, val updated_at: String)
data class ConversationCreateRequest(val title: String = "New chat")
data class ConversationRenameRequest(val title: String)
data class ChatRequest(
    val conversation_id: String,
    val user_message: String,
    val recent_local_context: List<Map<String, String>>,
    val client_app_version: String = "9.0.0",
    val subscription_tier: String = "unknown",
    val ads_enabled: Boolean = true,
    val data_sharing_opt_out: Boolean = true
)
data class ChatResponse(
    val assistant_message: String,
    val model_used: String,
    val usage: Map<String, Any>? = null,
    val request_id: String,
    val conversation_id: String = "",
    val server_timestamp: String = ""
)
data class AdBannerDto(
    val active: Boolean = false,
    val status: String = "NOT_CONFIGURED",
    val title: String? = null,
    val image_url: String? = null,
    val click_url: String? = null
)


data class BillingVerifyRequest(val product_id: String, val purchase_token: String, val package_name: String = "com.aichatbuddy.app", val product_type: String = "subs")
