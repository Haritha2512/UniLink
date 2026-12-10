package com.saveetha.unilink.data.api

import com.saveetha.unilink.data.model.EventRegistrationResponse
import com.saveetha.unilink.data.model.EventResponse
import com.saveetha.unilink.data.model.EventSearchResponse
import retrofit2.http.*

interface EventApiService {

    @GET("api/v1/events/list")
    suspend fun listEvents(
        @Query("event_type") eventType: String? = null,
        @Query("upcoming_only") upcomingOnly: Boolean = true,
        @Query("query") query: String? = null,
        @Query("page") page: Int = 1,
        @Query("limit") limit: Int = 12,
    ): EventSearchResponse

    @GET("api/v1/events/my-registrations")
    suspend fun getMyRegistrations(): List<EventRegistrationResponse>

    @GET("api/v1/events/{id}")
    suspend fun getEventDetail(@Path("id") id: String): EventResponse

    @POST("api/v1/events/{id}/register")
    suspend fun registerForEvent(@Path("id") id: String): EventResponse

    @DELETE("api/v1/events/{id}/register")
    suspend fun cancelRegistration(@Path("id") id: String): Map<String, String>
}
