package com.saveetha.unilink.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.saveetha.unilink.data.model.ListingResponse
import com.saveetha.unilink.data.repository.MarketplaceRepository
import com.saveetha.unilink.utils.Result
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.io.File
import javax.inject.Inject

data class MarketplaceUiState(
    val isLoading: Boolean = false,
    val items: List<ListingResponse> = emptyList(),
    val myListings: List<ListingResponse> = emptyList(),
    val selectedItem: ListingResponse? = null,
    val selectedCategory: String = "all",
    val searchQuery: String? = null,
    val maxPriceFilter: Double? = null,
    val error: String? = null,
    val actionMessage: String? = null,
)

@HiltViewModel
class MarketplaceViewModel @Inject constructor(
    private val repo: MarketplaceRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow(MarketplaceUiState())
    val uiState: StateFlow<MarketplaceUiState> = _uiState.asStateFlow()

    init {
        loadItems()
        loadMyListings()
    }

    fun loadItems(category: String? = _uiState.value.selectedCategory, query: String? = _uiState.value.searchQuery, maxPrice: Double? = _uiState.value.maxPriceFilter) {
        val targetCat = category ?: "all"
        _uiState.update { it.copy(isLoading = true, error = null, selectedCategory = targetCat, searchQuery = query, maxPriceFilter = maxPrice) }

        viewModelScope.launch {
            when (val res = repo.listItems(category = if (targetCat == "all") null else targetCat, query = query, maxPrice = maxPrice)) {
                is Result.Success -> _uiState.update { it.copy(isLoading = false, items = res.data.items) }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun loadMyListings() {
        viewModelScope.launch {
            when (val res = repo.getMyListings()) {
                is Result.Success -> _uiState.update { it.copy(myListings = res.data) }
                else -> Unit
            }
        }
    }

    fun loadItemDetail(listingId: String) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            when (val res = repo.getItemDetail(listingId)) {
                is Result.Success -> _uiState.update { it.copy(isLoading = false, selectedItem = res.data) }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun markAsSold(listingId: String) {
        viewModelScope.launch {
            when (val res = repo.markAsSold(listingId)) {
                is Result.Success -> {
                    _uiState.update { it.copy(actionMessage = "Item marked as sold!") }
                    loadItemDetail(listingId)
                    loadItems()
                    loadMyListings()
                }
                is Result.Error -> _uiState.update { it.copy(error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun deleteListing(listingId: String, onDone: () -> Unit = {}) {
        viewModelScope.launch {
            when (val res = repo.deleteListing(listingId)) {
                is Result.Success -> {
                    loadItems()
                    loadMyListings()
                    onDone()
                }
                is Result.Error -> _uiState.update { it.copy(error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun createListing(
        title: String,
        description: String,
        category: String,
        price: Double,
        condition: String,
        imageFiles: List<File>? = null,
        onDone: (String) -> Unit,
    ) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            when (val res = repo.createListing(title, description, category, price, condition, imageFiles)) {
                is Result.Success -> {
                    _uiState.update { it.copy(isLoading = false, selectedItem = res.data) }
                    loadItems()
                    loadMyListings()
                    onDone(res.data.id)
                }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun clearError() = _uiState.update { it.copy(error = null, actionMessage = null) }
}
