package com.saveetha.unilink.data.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class PartnerCardData(
    val id: String,
    val name: String,
    val email: String,
    @SerialName("profile_picture_url") val profilePictureUrl: String? = null,
    val department: String,
    @SerialName("year_of_study") val yearOfStudy: Int,
    val bio: String? = null,
    val subjects: List<String> = emptyList(),
    @SerialName("academic_interests") val academicInterests: List<String> = emptyList(),
    val skills: List<String> = emptyList(),
    @SerialName("career_interests") val careerInterests: List<String> = emptyList(),
    val availability: Map<String, String> = emptyMap(),
    @SerialName("match_percentage") val matchPercentage: Int = 0,
    @SerialName("overlapping_skills") val overlappingSkills: List<String> = emptyList(),
    @SerialName("overlapping_subjects") val overlappingSubjects: List<String> = emptyList(),
    @SerialName("connection_status") val connectionStatus: String = "none",
    @SerialName("connection_id") val connectionId: String? = null,
)

@Serializable
data class PartnerSearchResponse(
    val items: List<PartnerCardData> = emptyList(),
    val total: Int = 0,
    val page: Int = 1,
    val pages: Int = 1,
)

@Serializable
data class ConnectionRequest(
    @SerialName("receiver_id") val receiverId: String,
)

@Serializable
data class ConnectionRespondRequest(
    val status: String, // "accepted" or "rejected"
)

@Serializable
data class ConnectionItem(
    val id: String,
    val status: String,
    @SerialName("created_at") val createdAt: String,
    @SerialName("other_user") val otherUser: PartnerCardData,
)

@Serializable
data class PendingConnectionsResponse(
    val incoming: List<ConnectionItem> = emptyList(),
    val outgoing: List<ConnectionItem> = emptyList(),
)
