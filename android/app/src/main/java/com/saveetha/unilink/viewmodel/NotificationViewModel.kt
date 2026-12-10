package com.saveetha.unilink.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.saveetha.unilink.data.model.NotificationResponse
import com.saveetha.unilink.data.repository.NotificationRepository
import com.saveetha.unilink.utils.Result
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class NotificationUiState(
    val isLoading: Boolean = false,
    val notifications: List<NotificationResponse> = emptyList(),
    val unreadCount: Int = 0,
    val error: String? = null,
)

@HiltViewModel
class NotificationViewModel @Inject constructor(
    private val repo: NotificationRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow(NotificationUiState())
    val uiState: StateFlow<NotificationUiState> = _uiState.asStateFlow()

    init {
        loadNotifications()
        loadUnreadCount()
    }

    fun loadNotifications() {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            when (val res = repo.listMyNotifications()) {
                is Result.Success -> _uiState.update { it.copy(isLoading = false, notifications = res.data) }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun loadUnreadCount() {
        viewModelScope.launch {
            when (val res = repo.getUnreadCount()) {
                is Result.Success -> _uiState.update { it.copy(unreadCount = res.data.unreadCount) }
                else -> Unit
            }
        }
    }

    fun markRead(id: String) {
        viewModelScope.launch {
            when (repo.markRead(id)) {
                is Result.Success -> {
                    _uiState.update { state ->
                        state.copy(
                            notifications = state.notifications.map { n -> if (n.id == id) n.copy(isRead = true) else n },
                            unreadCount = maxOf(0, state.unreadCount - 1),
                        )
                    }
                }
                else -> Unit
            }
        }
    }

    fun markAllRead() {
        viewModelScope.launch {
            when (repo.markAllRead()) {
                is Result.Success -> {
                    _uiState.update { state ->
                        state.copy(
                            notifications = state.notifications.map { it.copy(isRead = true) },
                            unreadCount = 0,
                        )
                    }
                }
                else -> Unit
            }
        }
    }

    fun registerFcmToken(fcmToken: String) {
        viewModelScope.launch {
            repo.registerDeviceToken(fcmToken)
        }
    }

    fun clearError() = _uiState.update { it.copy(error = null) }
}
