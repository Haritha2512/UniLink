package com.saveetha.unilink.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.saveetha.unilink.data.model.ProfileRequest
import com.saveetha.unilink.data.model.ProfileResponse
import com.saveetha.unilink.data.repository.ProfileRepository
import com.saveetha.unilink.utils.Result
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.io.File
import javax.inject.Inject

data class ProfileUiState(
    val isLoading: Boolean = false,
    val profile: ProfileResponse? = null,
    val departments: List<String> = emptyList(),
    val error: String? = null,
    val isCreated: Boolean = false,
    val isUpdated: Boolean = false,
)

@HiltViewModel
class ProfileViewModel @Inject constructor(
    private val repo: ProfileRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow(ProfileUiState())
    val uiState: StateFlow<ProfileUiState> = _uiState.asStateFlow()

    init {
        fetchDepartments()
    }

    fun fetchDepartments() {
        viewModelScope.launch {
            when (val res = repo.getDepartments()) {
                is Result.Success -> _uiState.update { it.copy(departments = res.data) }
                else -> Unit
            }
        }
    }

    fun fetchMyProfile(onNotFound: () -> Unit = {}) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            when (val res = repo.getMyProfile()) {
                is Result.Success -> _uiState.update { it.copy(isLoading = false, profile = res.data) }
                is Result.Error -> {
                    _uiState.update { it.copy(isLoading = false, error = res.message) }
                    if (res.code == 404) onNotFound()
                }
                Result.Loading -> Unit
            }
        }
    }

    fun createProfile(request: ProfileRequest, onSuccess: () -> Unit) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            when (val res = repo.createProfile(request)) {
                is Result.Success -> {
                    _uiState.update { it.copy(isLoading = false, profile = res.data, isCreated = true) }
                    onSuccess()
                }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun updateProfile(request: ProfileRequest, onSuccess: () -> Unit) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            when (val res = repo.updateProfile(request)) {
                is Result.Success -> {
                    _uiState.update { it.copy(isLoading = false, profile = res.data, isUpdated = true) }
                    onSuccess()
                }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun uploadAvatar(file: File) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true) }
            when (val res = repo.uploadProfilePicture(file)) {
                is Result.Success -> {
                    _uiState.value.profile?.let { p ->
                        val updated = p.copy(profilePictureUrl = res.data)
                        _uiState.update { it.copy(isLoading = false, profile = updated) }
                    }
                }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun clearError() = _uiState.update { it.copy(error = null) }
}
