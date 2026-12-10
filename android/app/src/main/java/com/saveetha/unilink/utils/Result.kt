package com.saveetha.unilink.utils

sealed class Result<out T> {
    data class Success<T>(val data: T) : Result<T>()
    data class Error(val message: String, val code: Int? = null) : Result<Nothing>()
    data object Loading : Result<Nothing>()
}

suspend fun <T> safeApiCall(block: suspend () -> T): Result<T> {
    return try {
        Result.Success(block())
    } catch (e: retrofit2.HttpException) {
        val body = e.response()?.errorBody()?.string()
        val msg = try {
            org.json.JSONObject(body ?: "{}").optString("detail", "Server error")
        } catch (_: Exception) { "Server error (${e.code()})" }
        Result.Error(msg, e.code())
    } catch (e: java.net.UnknownHostException) {
        Result.Error("No internet connection. Please check your network.")
    } catch (e: java.net.SocketTimeoutException) {
        Result.Error("Request timed out. Please try again.")
    } catch (e: Exception) {
        Result.Error(e.localizedMessage ?: "An unexpected error occurred.")
    }
}
