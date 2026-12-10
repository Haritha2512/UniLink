package com.saveetha.unilink.data.api

import com.saveetha.unilink.data.model.ProfileRequest
import com.saveetha.unilink.data.model.ProfileResponse
import okhttp3.MultipartBody
import retrofit2.http.*

interface ProfileApiService {

    @GET("api/v1/profile/departments")
    suspend fun getDepartments(): List<String>

    @GET("api/v1/profile/me")
    suspend fun getMyProfile(): ProfileResponse

    @GET("api/v1/profile/{user_id}")
    suspend fun getUserProfile(@Path("user_id") userId: String): ProfileResponse

    @POST("api/v1/profile")
    suspend fun createProfile(@Body body: ProfileRequest): ProfileResponse

    @PUT("api/v1/profile/me")
    suspend fun updateProfile(@Body body: ProfileRequest): ProfileResponse

    @Multipart
    @POST("api/v1/profile/picture")
    suspend fun uploadProfilePicture(@Part file: MultipartBody.Part): Map<String, String>
}
