package com.saveetha.unilink.data.api

import com.saveetha.unilink.data.model.*
import retrofit2.http.*

interface PartnerApiService {

    @GET("api/v1/partners/search")
    suspend fun searchPartners(
        @Query("department") department: String? = null,
        @Query("year_of_study") yearOfStudy: Int? = null,
        @Query("subject") subject: String? = null,
        @Query("skill") skill: String? = null,
        @Query("query") query: String? = null,
        @Query("page") page: Int = 1,
        @Query("limit") limit: Int = 12,
    ): PartnerSearchResponse

    @GET("api/v1/partners/recommendations")
    suspend fun getTopRecommendations(
        @Query("limit") limit: Int = 6,
    ): PartnerSearchResponse

    @POST("api/v1/connections/request")
    suspend fun sendConnectionRequest(@Body body: ConnectionRequest): Map<String, String>

    @PUT("api/v1/connections/{connection_id}/respond")
    suspend fun respondToRequest(
        @Path("connection_id") connectionId: String,
        @Body body: ConnectionRespondRequest,
    ): Map<String, String>

    @GET("api/v1/connections/my")
    suspend fun getMyConnections(): List<ConnectionItem>

    @GET("api/v1/connections/pending")
    suspend fun getPendingRequests(): PendingConnectionsResponse
}
