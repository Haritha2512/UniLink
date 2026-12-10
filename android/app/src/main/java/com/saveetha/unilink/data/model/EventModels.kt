package com.saveetha.unilink.data.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class EventResponse(
    val id: String,
    val title: String,
    val description: String,
    @SerialName("event_type") val eventType: String,
    @SerialName("event_date") val eventDate: String,
    val venue: String,
    val organizer: String,
    @SerialName("organizer_id") val organizerId: String,
    @SerialName("registration_link") val registrationLink: String? = null,
    @SerialName("banner_url") val bannerUrl: String? = null,
    @SerialName("max_participants") val maxParticipants: Int? = null,
    @SerialName("registration_count") val registrationCount: Int = 0,
    @SerialName("is_registered") val isRegistered: Boolean = false,
    @SerialName("is_organizer") val isOrganizer: Boolean = false,
    @SerialName("created_at") val createdAt: String,
    @SerialName("updated_at") val updatedAt: String,
)

@Serializable
data class EventSearchResponse(
    val items: List<EventResponse> = emptyList(),
    val total: Int = 0,
    val page: Int = 1,
    val pages: Int = 1,
)

@Serializable
data class EventRegistrationResponse(
    val id: String,
    @SerialName("event_id") val eventId: String,
    @SerialName("user_id") val userId: String,
    @SerialName("registered_at") val registeredAt: String,
    val event: EventResponse,
)
