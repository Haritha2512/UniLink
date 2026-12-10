package com.saveetha.unilink.data.repository

import com.saveetha.unilink.data.api.MarketplaceApiService
import com.saveetha.unilink.data.model.*
import com.saveetha.unilink.utils.Result
import com.saveetha.unilink.utils.safeApiCall
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.asRequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import java.io.File
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class MarketplaceRepository @Inject constructor(
    private val api: MarketplaceApiService,
) {

    suspend fun listItems(
        category: String? = null,
        condition: String? = null,
        itemStatus: String = "available",
        minPrice: Double? = null,
        maxPrice: Double? = null,
        query: String? = null,
        page: Int = 1,
        limit: Int = 12,
    ): Result<ListingSearchResponse> = safeApiCall {
        api.listItems(
            category = category,
            condition = condition,
            itemStatus = itemStatus,
            minPrice = minPrice,
            maxPrice = maxPrice,
            query = query,
            page = page,
            limit = limit,
        )
    }

    suspend fun getMyListings(): Result<List<ListingResponse>> =
        safeApiCall { api.getMyListings() }

    suspend fun getItemDetail(listingId: String): Result<ListingResponse> =
        safeApiCall { api.getItemDetail(listingId) }

    suspend fun markAsSold(listingId: String): Result<ListingResponse> =
        safeApiCall { api.markAsSold(listingId) }

    suspend fun deleteListing(listingId: String): Result<Map<String, String>> =
        safeApiCall { api.deleteListing(listingId) }

    suspend fun createListing(
        title: String,
        description: String,
        category: String,
        price: Double,
        condition: String,
        imageFiles: List<File>? = null,
    ): Result<ListingResponse> = safeApiCall {
        val t = title.toRequestBody("text/plain".toMediaTypeOrNull())
        val d = description.toRequestBody("text/plain".toMediaTypeOrNull())
        val c = category.toRequestBody("text/plain".toMediaTypeOrNull())
        val p = price.toString().toRequestBody("text/plain".toMediaTypeOrNull())
        val cond = condition.toRequestBody("text/plain".toMediaTypeOrNull())

        val parts = imageFiles?.map { file ->
            val reqFile = file.asRequestBody("image/*".toMediaTypeOrNull())
            MultipartBody.Part.createFormData("image_files", file.name, reqFile)
        }

        api.createListing(t, d, c, p, cond, parts)
    }
}
