package com.saveetha.unilink.data.api

import com.saveetha.unilink.data.model.*
import retrofit2.http.*

interface NotificationApiService {

    @POST("api/v1/notifications/device-token")
    suspend fun registerDeviceToken(@Body body: DeviceTokenRequest): Map<String, String>

    @GET("api/v1/notifications/my")
    suspend fun listMyNotifications(@Query("limit") limit: Int = 50): List<NotificationResponse>

    @PUT("api/v1/notifications/{id}/read")
    suspend fun markRead(@Path("id") notificationId: String): Map<String, String>

    @PUT("api/v1/notifications/read-all")
    suspend fun markAllRead(): Map<String, String>

    @GET("api/v1/notifications/unread-count")
    suspend fun getUnreadCount(): NotificationCountResponse
}
