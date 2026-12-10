package com.saveetha.unilink.data.api

import com.saveetha.unilink.data.model.*
import okhttp3.MultipartBody
import okhttp3.RequestBody
import retrofit2.http.*

interface MarketplaceApiService {

    @GET("api/v1/marketplace/list")
    suspend fun listItems(
        @Query("category") category: String? = null,
        @Query("condition") condition: String? = null,
        @Query("item_status") itemStatus: String = "available",
        @Query("min_price") minPrice: Double? = null,
        @Query("max_price") maxPrice: Double? = null,
        @Query("query") query: String? = null,
        @Query("page") page: Int = 1,
        @Query("limit") limit: Int = 12,
    ): ListingSearchResponse

    @GET("api/v1/marketplace/my-listings")
    suspend fun getMyListings(): List<ListingResponse>

    @GET("api/v1/marketplace/{id}")
    suspend fun getItemDetail(@Path("id") id: String): ListingResponse

    @PUT("api/v1/marketplace/{id}/mark-sold")
    suspend fun markAsSold(@Path("id") id: String): ListingResponse

    @DELETE("api/v1/marketplace/{id}")
    suspend fun deleteListing(@Path("id") id: String): Map<String, String>

    @Multipart
    @POST("api/v1/marketplace/create")
    suspend fun createListing(
        @Part("title") title: RequestBody,
        @Part("description") description: RequestBody,
        @Part("category") category: RequestBody,
        @Part("price") price: RequestBody,
        @Part("condition") condition: RequestBody,
        @Part imageFiles: List<MultipartBody.Part>?,
    ): ListingResponse
}
