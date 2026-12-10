package com.saveetha.unilink.data.local

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "cached_conversations")
data class ConversationEntity(
    @PrimaryKey val id: String,
    val type: String,
    val name: String?,
    val unreadCount: Int,
    val lastMessageContent: String?,
    val updatedAt: String,
)

@Entity(tableName = "cached_messages")
data class MessageEntity(
    @PrimaryKey val id: String,
    val conversationId: String,
    val senderId: String,
    val senderName: String,
    val content: String,
    val isMine: Boolean,
    val createdAt: String,
)
