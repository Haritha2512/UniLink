package com.saveetha.unilink.data.api

import com.saveetha.unilink.data.model.*
import okhttp3.MultipartBody
import okhttp3.RequestBody
import retrofit2.http.*

interface GroupApiService {

    @POST("api/v1/groups/create")
    suspend fun createGroup(@Body body: GroupCreateRequest): GroupResponse

    @GET("api/v1/groups/discover")
    suspend fun discoverGroups(
        @Query("department") department: String? = null,
        @Query("subject") subject: String? = null,
        @Query("query") query: String? = null,
        @Query("page") page: Int = 1,
        @Query("limit") limit: Int = 12,
    ): GroupSearchResponse

    @GET("api/v1/groups/my")
    suspend fun getMyGroups(): List<GroupResponse>

    @GET("api/v1/groups/{id}")
    suspend fun getGroupDetail(@Path("id") id: String): GroupResponse

    @POST("api/v1/groups/{id}/join")
    suspend fun joinGroup(@Path("id") id: String): GroupResponse

    @POST("api/v1/groups/{id}/leave")
    suspend fun leaveGroup(@Path("id") id: String): Map<String, String>

    // Feed
    @GET("api/v1/groups/{id}/posts")
    suspend fun getGroupPosts(@Path("id") groupId: String): List<PostResponse>

    @POST("api/v1/groups/{id}/posts")
    suspend fun createGroupPost(
        @Path("id") groupId: String,
        @Body body: PostCreateRequest,
    ): PostResponse

    @PUT("api/v1/groups/{id}/posts/{post_id}")
    suspend fun updateGroupPost(
        @Path("id") groupId: String,
        @Path("post_id") postId: String,
        @Body body: PostUpdateRequest,
    ): PostResponse

    @DELETE("api/v1/groups/{id}/posts/{post_id}")
    suspend fun deleteGroupPost(
        @Path("id") groupId: String,
        @Path("post_id") postId: String,
    ): Map<String, String>

    @POST("api/v1/groups/{id}/posts/{post_id}/react")
    suspend fun reactToPost(
        @Path("id") groupId: String,
        @Path("post_id") postId: String,
        @Body body: PostReactionRequest,
    ): PostResponse

    // Resources
    @GET("api/v1/groups/{id}/resources")
    suspend fun getGroupResources(@Path("id") groupId: String): List<ResourceResponse>

    @Multipart
    @POST("api/v1/groups/{id}/resources")
    suspend fun uploadResource(
        @Path("id") groupId: String,
        @Part("title") title: RequestBody,
        @Part("description") description: RequestBody?,
        @Part file: MultipartBody.Part,
    ): ResourceResponse

    @GET("api/v1/groups/{id}/members")
    suspend fun getGroupMembers(@Path("id") groupId: String): List<GroupMemberResponse>
}
