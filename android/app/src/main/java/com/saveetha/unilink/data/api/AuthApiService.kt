package com.saveetha.unilink.data.api

import com.saveetha.unilink.data.model.*
import retrofit2.http.*

interface AuthApiService {

    @POST("api/v1/auth/register")
    suspend fun register(@Body body: RegisterRequest): AuthMessageResponse

    @POST("api/v1/auth/verify-otp")
    suspend fun verifyOtp(@Body body: VerifyOtpRequest): AuthResponse

    @POST("api/v1/auth/login")
    suspend fun login(@Body body: LoginRequest): AuthResponse

    @POST("api/v1/auth/refresh")
    suspend fun refresh(@Body body: RefreshRequest): TokenResponse

    @POST("api/v1/auth/logout")
    suspend fun logout(
        @Header("X-Refresh-Token") refreshToken: String? = null,
    ): AuthMessageResponse

    @GET("api/v1/auth/me")
    suspend fun me(): UserResponse

    @PUT("api/v1/auth/fcm-token")
    suspend fun updateFcmToken(@Body body: FcmTokenRequest): AuthMessageResponse
}
