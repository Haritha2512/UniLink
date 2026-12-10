package com.saveetha.unilink.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.saveetha.unilink.data.model.ConnectionItem
import com.saveetha.unilink.data.model.PartnerCardData
import com.saveetha.unilink.data.repository.PartnerRepository
import com.saveetha.unilink.utils.Result
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class PartnerSearchFilter(
    val department: String? = null,
    val yearOfStudy: Int? = null,
    val subject: String? = null,
    val skill: String? = null,
    val query: String? = null,
)

data class PartnerUiState(
    val isLoading: Boolean = false,
    val recommendations: List<PartnerCardData> = emptyList(),
    val partners: List<PartnerCardData> = emptyList(),
    val activeConnections: List<ConnectionItem> = emptyList(),
    val incomingPending: List<ConnectionItem> = emptyList(),
    val outgoingPending: List<ConnectionItem> = emptyList(),
    val filter: PartnerSearchFilter = PartnerSearchFilter(),
    val total: Int = 0,
    val page: Int = 1,
    val pages: Int = 1,
    val error: String? = null,
    val actionMessage: String? = null,
)

@HiltViewModel
class PartnerViewModel @Inject constructor(
    private val repo: PartnerRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow(PartnerUiState())
    val uiState: StateFlow<PartnerUiState> = _uiState.asStateFlow()

    init {
        loadRecommendations()
        searchPartners()
    }

    fun loadRecommendations() {
        viewModelScope.launch {
            when (val res = repo.getTopRecommendations(5)) {
                is Result.Success -> _uiState.update { it.copy(recommendations = res.data.items) }
                else -> Unit
            }
        }
    }

    fun searchPartners(newFilter: PartnerSearchFilter? = null, page: Int = 1) {
        val currentFilter = newFilter ?: _uiState.value.filter
        _uiState.update { it.copy(isLoading = true, error = null, filter = currentFilter, page = page) }

        viewModelScope.launch {
            when (val res = repo.searchPartners(
                department = currentFilter.department,
                yearOfStudy = currentFilter.yearOfStudy,
                subject = currentFilter.subject,
                skill = currentFilter.skill,
                query = currentFilter.query,
                page = page,
                limit = 10,
            )) {
                is Result.Success -> {
                    _uiState.update {
                        it.copy(
                            isLoading = false,
                            partners = res.data.items,
                            total = res.data.total,
                            page = res.data.page,
                            pages = res.data.pages,
                        )
                    }
                }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun sendConnectionRequest(receiverId: String, onDone: () -> Unit = {}) {
        viewModelScope.launch {
            when (val res = repo.sendConnectionRequest(receiverId)) {
                is Result.Success -> {
                    _uiState.update { it.copy(actionMessage = "Connection request sent!") }
                    searchPartners()
                    onDone()
                }
                is Result.Error -> _uiState.update { it.copy(error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun respondToRequest(connectionId: String, status: String, onDone: () -> Unit = {}) {
        viewModelScope.launch {
            when (val res = repo.respondToRequest(connectionId, status)) {
                is Result.Success -> {
                    _uiState.update { it.copy(actionMessage = "Request $status.") }
                    loadConnections()
                    searchPartners()
                    onDone()
                }
                is Result.Error -> _uiState.update { it.copy(error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun loadConnections() {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            val myRes = repo.getMyConnections()
            val pendRes = repo.getPendingRequests()

            _uiState.update { state ->
                state.copy(
                    isLoading = false,
                    activeConnections = if (myRes is Result.Success) myRes.data else state.activeConnections,
                    incomingPending = if (pendRes is Result.Success) pendRes.data.incoming else state.incomingPending,
                    outgoingPending = if (pendRes is Result.Success) pendRes.data.outgoing else state.outgoingPending,
                )
            }
        }
    }

    fun clearError() = _uiState.update { it.copy(error = null, actionMessage = null) }
}
