package com.aichatbuddy.app.network

import retrofit2.http.*

interface BackendApi {
    @POST("/api/auth/register") suspend fun register(@Body req: RegisterRequest): AuthResponse
    @POST("/api/auth/login") suspend fun login(@Body req: LoginRequest): AuthResponse
    @GET("/api/auth/me") suspend fun me(@Header("Authorization") auth: String): Map<String, Any>
    @GET("/api/conversations") suspend fun conversations(@Header("Authorization") auth: String): List<ConversationDto>
    @POST("/api/conversations") suspend fun createConversation(@Header("Authorization") auth: String, @Body req: ConversationCreateRequest): ConversationDto
    @PATCH("/api/conversations/{id}") suspend fun renameConversation(@Header("Authorization") auth: String, @Path("id") id: String, @Body req: ConversationRenameRequest): ConversationDto
    @DELETE("/api/conversations/{id}") suspend fun deleteConversation(@Header("Authorization") auth: String, @Path("id") id: String): Map<String, Any>
    @POST("/api/chat") suspend fun chat(@Header("Authorization") auth: String, @Body req: ChatRequest): ChatResponse
    @GET("/api/ads/personal-banner") suspend fun personalBanner(): AdBannerDto
    @GET("/api/self-check") suspend fun selfCheck(): Map<String, Any>
    @POST("/api/billing/verify") suspend fun verifyBilling(@Header("Authorization") auth: String, @Body req: BillingVerifyRequest): Map<String, Any>
}
