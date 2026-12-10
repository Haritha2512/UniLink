package com.saveetha.unilink.data.repository

import com.saveetha.unilink.data.api.ChatApiService
import com.saveetha.unilink.data.local.ChatDao
import com.saveetha.unilink.data.local.ConversationEntity
import com.saveetha.unilink.data.local.MessageEntity
import com.saveetha.unilink.data.model.*
import com.saveetha.unilink.utils.Result
import com.saveetha.unilink.utils.safeApiCall
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.asRequestBody
import java.io.File
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class ChatRepository @Inject constructor(
    private val api: ChatApiService,
    private val chatDao: ChatDao,
) {

    suspend fun getOrCreateConversation(targetUserId: String): Result<ConversationResponse> =
        safeApiCall { api.getOrCreateConversation(ConversationCreateRequest(participantUserId = targetUserId)) }

    suspend fun listMyConversations(): Result<List<ConversationResponse>> {
        val result = safeApiCall { api.listMyConversations() }
        if (result is Result.Success) {
            cacheConversations(result.data)
        }
        return result
    }

    suspend fun getMessages(conversationId: String, limit: Int = 50): Result<List<MessageResponse>> {
        val result = safeApiCall { api.getMessages(conversationId, limit) }
        if (result is Result.Success) {
            cacheMessages(result.data)
        }
        return result
    }

    suspend fun sendMessageRest(conversationId: String, content: String, attachments: List<String> = emptyList()): Result<MessageResponse> =
        safeApiCall { api.sendMessageRest(conversationId, MessageCreateRequest(content, attachments)) }

    suspend fun updateMessage(conversationId: String, messageId: String, content: String, attachments: List<String>? = null): Result<MessageResponse> =
        safeApiCall { api.updateMessage(conversationId, messageId, MessageUpdateRequest(content, attachments)) }

    suspend fun deleteMessage(conversationId: String, messageId: String): Result<Map<String, String>> =
        safeApiCall { api.deleteMessage(conversationId, messageId) }

    suspend fun markRead(conversationId: String): Result<Map<String, String>> =
        safeApiCall { api.markRead(conversationId) }

    suspend fun uploadAttachment(file: File): Result<Map<String, String>> = safeApiCall {
        val reqFile = file.asRequestBody("application/octet-stream".toMediaTypeOrNull())
        val body = MultipartBody.Part.createFormData("file", file.name, reqFile)
        api.uploadAttachment(body)
    }

    // Room Caching Helpers
    private suspend fun cacheConversations(convs: List<ConversationResponse>) {
        val entities = convs.map { c ->
            ConversationEntity(
                id = c.id,
                type = c.type,
                name = c.name,
                unreadCount = c.unreadCount,
                lastMessageContent = c.lastMessage?.content,
                updatedAt = c.updatedAt,
            )
        }
        chatDao.insertConversations(entities)
    }

    private suspend fun cacheMessages(messages: List<MessageResponse>) {
        val entities = messages.map { m ->
            MessageEntity(
                id = m.id,
                conversationId = m.conversationId,
                senderId = m.senderId,
                senderName = m.senderName,
                content = m.content,
                isMine = m.isMine,
                createdAt = m.createdAt,
            )
        }
        chatDao.insertMessages(entities)
    }
}
