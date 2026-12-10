package com.saveetha.unilink.data.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class ProfileRequest(
    val department: String,
    @SerialName("year_of_study") val yearOfStudy: Int,
    val bio: String? = null,
    val subjects: List<String> = emptyList(),
    @SerialName("academic_interests") val academicInterests: List<String> = emptyList(),
    val skills: List<String> = emptyList(),
    @SerialName("career_interests") val careerInterests: List<String> = emptyList(),
    val availability: Map<String, String> = emptyMap(),
)

@Serializable
data class ProfileResponse(
    val id: String,
    @SerialName("user_id") val userId: String,
    val name: String,
    val email: String,
    val department: String,
    @SerialName("year_of_study") val yearOfStudy: Int,
    val bio: String? = null,
    @SerialName("profile_picture_url") val profilePictureUrl: String? = null,
    val subjects: List<String> = emptyList(),
    @SerialName("academic_interests") val academicInterests: List<String> = emptyList(),
    val skills: List<String> = emptyList(),
    @SerialName("career_interests") val careerInterests: List<String> = emptyList(),
    val availability: Map<String, String> = emptyMap(),
    @SerialName("created_at") val createdAt: String,
    @SerialName("updated_at") val updatedAt: String,
)
