package com.saveetha.unilink.data.repository

import com.saveetha.unilink.data.api.NotificationApiService
import com.saveetha.unilink.data.model.*
import com.saveetha.unilink.utils.Result
import com.saveetha.unilink.utils.safeApiCall
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class NotificationRepository @Inject constructor(
    private val api: NotificationApiService,
) {

    suspend fun registerDeviceToken(fcmToken: String): Result<Map<String, String>> =
        safeApiCall { api.registerDeviceToken(DeviceTokenRequest(fcmToken)) }

    suspend fun listMyNotifications(limit: Int = 50): Result<List<NotificationResponse>> =
        safeApiCall { api.listMyNotifications(limit) }

    suspend fun markRead(id: String): Result<Map<String, String>> =
        safeApiCall { api.markRead(id) }

    suspend fun markAllRead(): Result<Map<String, String>> =
        safeApiCall { api.markAllRead() }

    suspend fun getUnreadCount(): Result<NotificationCountResponse> =
        safeApiCall { api.getUnreadCount() }
}
