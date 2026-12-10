package com.saveetha.unilink.data.repository

import com.saveetha.unilink.data.api.AuthApiService
import com.saveetha.unilink.data.local.TokenManager
import com.saveetha.unilink.data.model.*
import com.saveetha.unilink.utils.Result
import com.saveetha.unilink.utils.safeApiCall
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class AuthRepository @Inject constructor(
    private val api: AuthApiService,
    private val tokenManager: TokenManager,
) {

    suspend fun register(name: String, email: String, password: String): Result<AuthMessageResponse> =
        safeApiCall { api.register(RegisterRequest(name, email, password)) }

    suspend fun verifyOtp(email: String, otp: String): Result<AuthResponse> {
        val result = safeApiCall { api.verifyOtp(VerifyOtpRequest(email, otp)) }
        if (result is Result.Success) {
            tokenManager.saveTokens(
                result.data.tokens.accessToken,
                result.data.tokens.refreshToken,
            )
            tokenManager.saveUser(
                result.data.user.id,
                result.data.user.name,
                result.data.user.email,
            )
        }
        return result
    }

    suspend fun login(email: String, password: String): Result<AuthResponse> {
        val result = safeApiCall { api.login(LoginRequest(email, password)) }
        if (result is Result.Success) {
            tokenManager.saveTokens(
                result.data.tokens.accessToken,
                result.data.tokens.refreshToken,
            )
            tokenManager.saveUser(
                result.data.user.id,
                result.data.user.name,
                result.data.user.email,
            )
        }
        return result
    }

    suspend fun logout(): Result<AuthMessageResponse> {
        val refreshToken = tokenManager.getRefreshToken()
        val result = safeApiCall { api.logout(refreshToken) }
        tokenManager.clear()
        return result
    }

    suspend fun updateFcmToken(fcmToken: String): Result<AuthMessageResponse> =
        safeApiCall { api.updateFcmToken(FcmTokenRequest(fcmToken)) }

    fun isLoggedIn(): Boolean = tokenManager.isLoggedIn()
    fun getAccessToken(): String? = tokenManager.getAccessToken()
    fun getUserName(): String? = tokenManager.getUserName()
    fun getUserEmail(): String? = tokenManager.getUserEmail()
}
