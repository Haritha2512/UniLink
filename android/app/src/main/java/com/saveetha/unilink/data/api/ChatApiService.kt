package com.saveetha.unilink.data.api

import com.saveetha.unilink.data.model.*
import okhttp3.MultipartBody
import retrofit2.http.*

interface ChatApiService {

    @POST("api/v1/chat/conversations")
    suspend fun getOrCreateConversation(@Body body: ConversationCreateRequest): ConversationResponse

    @GET("api/v1/chat/conversations")
    suspend fun listMyConversations(): List<ConversationResponse>

    @GET("api/v1/chat/conversations/{id}/messages")
    suspend fun getMessages(
        @Path("id") conversationId: String,
        @Query("limit") limit: Int = 50,
    ): List<MessageResponse>

    @POST("api/v1/chat/conversations/{id}/messages")
    suspend fun sendMessageRest(
        @Path("id") conversationId: String,
        @Body body: MessageCreateRequest,
    ): MessageResponse

    @PUT("api/v1/chat/conversations/{id}/messages/{message_id}")
    suspend fun updateMessage(
        @Path("id") conversationId: String,
        @Path("message_id") messageId: String,
        @Body body: MessageUpdateRequest,
    ): MessageResponse

    @DELETE("api/v1/chat/conversations/{id}/messages/{message_id}")
    suspend fun deleteMessage(
        @Path("id") conversationId: String,
        @Path("message_id") messageId: String,
    ): Map<String, String>

    @POST("api/v1/chat/conversations/{id}/read")
    suspend fun markRead(@Path("id") conversationId: String): Map<String, String>

    @Multipart
    @POST("api/v1/chat/upload")
    suspend fun uploadAttachment(@Part file: MultipartBody.Part): Map<String, String>
}
