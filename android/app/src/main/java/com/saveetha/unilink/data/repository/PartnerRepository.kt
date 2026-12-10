package com.saveetha.unilink.data.repository

import com.saveetha.unilink.data.api.PartnerApiService
import com.saveetha.unilink.data.model.*
import com.saveetha.unilink.utils.Result
import com.saveetha.unilink.utils.safeApiCall
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class PartnerRepository @Inject constructor(
    private val api: PartnerApiService,
) {

    suspend fun searchPartners(
        department: String? = null,
        yearOfStudy: Int? = null,
        subject: String? = null,
        skill: String? = null,
        query: String? = null,
        page: Int = 1,
        limit: Int = 12,
    ): Result<PartnerSearchResponse> = safeApiCall {
        api.searchPartners(
            department = department,
            yearOfStudy = yearOfStudy,
            subject = subject,
            skill = skill,
            query = query,
            page = page,
            limit = limit,
        )
    }

    suspend fun getTopRecommendations(limit: Int = 6): Result<PartnerSearchResponse> =
        safeApiCall { api.getTopRecommendations(limit) }

    suspend fun sendConnectionRequest(receiverId: String): Result<Map<String, String>> =
        safeApiCall { api.sendConnectionRequest(ConnectionRequest(receiverId)) }

    suspend fun respondToRequest(connectionId: String, status: String): Result<Map<String, String>> =
        safeApiCall { api.respondToRequest(connectionId, ConnectionRespondRequest(status)) }

    suspend fun getMyConnections(): Result<List<ConnectionItem>> =
        safeApiCall { api.getMyConnections() }

    suspend fun getPendingRequests(): Result<PendingConnectionsResponse> =
        safeApiCall { api.getPendingRequests() }
}
