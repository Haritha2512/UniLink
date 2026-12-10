package com.saveetha.unilink.data.repository

import com.saveetha.unilink.data.api.ProfileApiService
import com.saveetha.unilink.data.model.ProfileRequest
import com.saveetha.unilink.data.model.ProfileResponse
import com.saveetha.unilink.utils.Result
import com.saveetha.unilink.utils.safeApiCall
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.asRequestBody
import java.io.File
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class ProfileRepository @Inject constructor(
    private val api: ProfileApiService,
) {

    suspend fun getDepartments(): Result<List<String>> =
        safeApiCall { api.getDepartments() }

    suspend fun getMyProfile(): Result<ProfileResponse> =
        safeApiCall { api.getMyProfile() }

    suspend fun getUserProfile(userId: String): Result<ProfileResponse> =
        safeApiCall { api.getUserProfile(userId) }

    suspend fun createProfile(request: ProfileRequest): Result<ProfileResponse> =
        safeApiCall { api.createProfile(request) }

    suspend fun updateProfile(request: ProfileRequest): Result<ProfileResponse> =
        safeApiCall { api.updateProfile(request) }

    suspend fun uploadProfilePicture(file: File): Result<String> =
        safeApiCall {
            val reqFile = file.asRequestBody("image/*".toMediaTypeOrNull())
            val body = MultipartBody.Part.createFormData("file", file.name, reqFile)
            val res = api.uploadProfilePicture(body)
            res["profile_picture_url"] ?: ""
        }
}
