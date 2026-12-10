package com.saveetha.unilink.data.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class GroupCreateRequest(
    val name: String,
    val description: String,
    val department: String,
    val subject: String,
)

@Serializable
data class GroupResponse(
    val id: String,
    val name: String,
    val description: String,
    val department: String,
    val subject: String,
    @SerialName("admin_id") val adminId: String,
    @SerialName("admin_name") val adminName: String,
    @SerialName("member_count") val memberCount: Int = 1,
    @SerialName("is_member") val isMember: Boolean = false,
    @SerialName("is_admin") val isAdmin: Boolean = false,
    @SerialName("created_at") val createdAt: String,
    @SerialName("updated_at") val updatedAt: String,
)

@Serializable
data class GroupSearchResponse(
    val items: List<GroupResponse> = emptyList(),
    val total: Int = 0,
    val page: Int = 1,
    val pages: Int = 1,
)

@Serializable
data class PostCreateRequest(
    val content: String,
    val attachments: List<String> = emptyList(),
)

@Serializable
data class PostUpdateRequest(
    val content: String,
    val attachments: List<String>? = null,
)

@Serializable
data class PostReactionRequest(
    val emoji: String,
)

@Serializable
data class PostResponse(
    val id: String,
    @SerialName("group_id") val groupId: String,
    @SerialName("author_id") val authorId: String,
    @SerialName("author_name") val authorName: String,
    @SerialName("author_avatar") val authorAvatar: String? = null,
    val content: String,
    val attachments: List<String> = emptyList(),
    val reactions: Map<String, List<String>> = emptyMap(),
    @SerialName("reaction_counts") val reactionCounts: Map<String, Int> = emptyMap(),
    @SerialName("user_reacted_emoji") val userReactedEmoji: String? = null,
    @SerialName("is_mine") val isMine: Boolean = false,
    @SerialName("is_edited") val isEdited: Boolean = false,
    @SerialName("created_at") val createdAt: String,
)

@Serializable
data class ResourceResponse(
    val id: String,
    @SerialName("group_id") val groupId: String,
    @SerialName("uploader_id") val uploaderId: String,
    @SerialName("uploader_name") val uploaderName: String,
    val title: String,
    val description: String? = null,
    @SerialName("file_url") val fileUrl: String,
    @SerialName("file_type") val fileType: String = "pdf",
    @SerialName("file_size") val fileSize: Long = 0,
    @SerialName("created_at") val createdAt: String,
)

@Serializable
data class GroupMemberResponse(
    @SerialName("user_id") val userId: String,
    val name: String,
    val email: String,
    @SerialName("avatar_url") val avatarUrl: String? = null,
    val role: String,
    @SerialName("joined_at") val joinedAt: String,
)
