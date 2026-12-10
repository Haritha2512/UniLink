package com.saveetha.unilink.data.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class MessageResponse(
    val id: String,
    @SerialName("conversation_id") val conversationId: String,
    @SerialName("sender_id") val senderId: String,
    @SerialName("sender_name") val senderName: String,
    @SerialName("sender_avatar") val senderAvatar: String? = null,
    val content: String,
    val attachments: List<String> = emptyList(),
    @SerialName("read_at") val readAt: String? = null,
    @SerialName("is_mine") val isMine: Boolean = false,
    @SerialName("is_edited") val isEdited: Boolean = false,
    @SerialName("created_at") val createdAt: String,
)

@Serializable
data class ParticipantResponse(
    @SerialName("user_id") val userId: String,
    val name: String,
    val email: String,
    @SerialName("avatar_url") val avatarUrl: String? = null,
    @SerialName("last_read_at") val lastReadAt: String,
)

@Serializable
data class ConversationCreateRequest(
    @SerialName("participant_user_id") val participantUserId: String? = null,
    @SerialName("participant_ids") val participantIds: List<String>? = null,
    val name: String? = null,
)

@Serializable
data class MessageCreateRequest(
    val content: String,
    val attachments: List<String> = emptyList(),
)

@Serializable
data class MessageUpdateRequest(
    val content: String,
    val attachments: List<String>? = null,
)

@Serializable
data class ConversationResponse(
    val id: String,
    val type: String,
    val name: String? = null,
    val participants: List<ParticipantResponse> = emptyList(),
    @SerialName("unread_count") val unreadCount: Int = 0,
    @SerialName("last_message") val lastMessage: MessageResponse? = null,
    @SerialName("created_at") val createdAt: String,
    @SerialName("updated_at") val updatedAt: String,
)
