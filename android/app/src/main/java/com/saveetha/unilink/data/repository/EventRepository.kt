package com.saveetha.unilink.data.repository

import com.saveetha.unilink.data.api.EventApiService
import com.saveetha.unilink.data.model.EventRegistrationResponse
import com.saveetha.unilink.data.model.EventResponse
import com.saveetha.unilink.data.model.EventSearchResponse
import javax.inject.Inject

class EventRepository @Inject constructor(
    private val apiService: EventApiService
) {
    suspend fun listEvents(
        eventType: String? = null,
        upcomingOnly: Boolean = true,
        query: String? = null,
        page: Int = 1,
        limit: Int = 12
    ): EventSearchResponse {
        return apiService.listEvents(eventType, upcomingOnly, query, page, limit)
    }

    suspend fun getMyRegistrations(): List<EventRegistrationResponse> {
        return apiService.getMyRegistrations()
    }

    suspend fun getEventDetail(id: String): EventResponse {
        return apiService.getEventDetail(id)
    }

    suspend fun registerForEvent(id: String): EventResponse {
        return apiService.registerForEvent(id)
    }

    suspend fun cancelRegistration(id: String): Map<String, String> {
        return apiService.cancelRegistration(id)
    }
}
