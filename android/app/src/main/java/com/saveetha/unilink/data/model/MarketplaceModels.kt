package com.saveetha.unilink.data.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class ListingResponse(
    val id: String,
    val title: String,
    val description: String,
    val category: String,
    val price: Double,
    val condition: String,
    val images: List<String> = emptyList(),
    @SerialName("seller_id") val sellerId: String,
    @SerialName("seller_name") val sellerName: String,
    @SerialName("seller_email") val sellerEmail: String,
    val status: String = "available",
    @SerialName("is_seller") val isSeller: Boolean = false,
    @SerialName("created_at") val createdAt: String,
    @SerialName("updated_at") val updatedAt: String,
)

@Serializable
data class ListingSearchResponse(
    val items: List<ListingResponse> = emptyList(),
    val total: Int = 0,
    val page: Int = 1,
    val pages: Int = 1,
)

@Serializable
data class ListingUpdateRequest(
    val title: String? = null,
    val description: String? = null,
    val category: String? = null,
    val price: Double? = null,
    val condition: String? = null,
    val status: String? = null,
)
