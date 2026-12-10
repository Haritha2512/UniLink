package com.saveetha.unilink.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.saveetha.unilink.data.repository.AuthRepository
import com.saveetha.unilink.utils.Result
import com.saveetha.unilink.utils.isValidPassword
import com.saveetha.unilink.utils.isValidSaveethaMail
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

// ─── UI State ─────────────────────────────────────────────────────────────────
data class AuthUiState(
    val isLoading: Boolean      = false,
    val error: String?          = null,
    val successMessage: String? = null,
)

@HiltViewModel
class AuthViewModel @Inject constructor(
    private val repo: AuthRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow(AuthUiState())
    val uiState: StateFlow<AuthUiState> = _uiState.asStateFlow()

    private val _isLoggedIn = MutableStateFlow(repo.isLoggedIn())
    val isLoggedIn: StateFlow<Boolean> = _isLoggedIn.asStateFlow()

    val userName: String?  get() = repo.getUserName()
    val userEmail: String? get() = repo.getUserEmail()

    // ── Register ──────────────────────────────────────────────
    fun register(
        name: String,
        email: String,
        password: String,
        onSuccess: (String) -> Unit,
    ) {
        // Client-side validation
        if (name.isBlank() || name.length < 2) {
            _uiState.update { it.copy(error = "Name must be at least 2 characters.") }
            return
        }
        if (!email.isValidSaveethaMail()) {
            _uiState.update { it.copy(error = "Only @saveetha.com emails are allowed.") }
            return
        }
        if (!password.isValidPassword()) {
            _uiState.update { it.copy(error = "Password needs 8+ chars, 1 uppercase, 1 number.") }
            return
        }

        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            when (val res = repo.register(name, email, password)) {
                is Result.Success -> {
                    _uiState.update { it.copy(isLoading = false, successMessage = res.data.message) }
                    onSuccess(email)
                }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading   -> Unit
            }
        }
    }

    // ── Verify OTP ────────────────────────────────────────────
    fun verifyOtp(email: String, otp: String, onSuccess: () -> Unit) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            when (val res = repo.verifyOtp(email, otp)) {
                is Result.Success -> {
                    _isLoggedIn.value = true
                    _uiState.update { it.copy(isLoading = false) }
                    onSuccess()
                }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading   -> Unit
            }
        }
    }

    // ── Login ─────────────────────────────────────────────────
    fun login(
        email: String,
        password: String,
        onSuccess: () -> Unit,
        onNeedsOtp: (String) -> Unit,
    ) {
        if (!email.isValidSaveethaMail()) {
            _uiState.update { it.copy(error = "Only @saveetha.com emails are allowed.") }
            return
        }
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            when (val res = repo.login(email, password)) {
                is Result.Success -> {
                    _isLoggedIn.value = true
                    _uiState.update { it.copy(isLoading = false) }
                    onSuccess()
                }
                is Result.Error -> {
                    // 403 with OTP message → redirect to verify screen
                    if (res.code == 403 && res.message.contains("OTP", ignoreCase = true)) {
                        _uiState.update { it.copy(isLoading = false, error = null) }
                        onNeedsOtp(email)
                    } else {
                        _uiState.update { it.copy(isLoading = false, error = res.message) }
                    }
                }
                Result.Loading   -> Unit
            }
        }
    }

    // ── Logout ────────────────────────────────────────────────
    fun logout(onDone: () -> Unit) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true) }
            repo.logout()
            _isLoggedIn.value = false
            _uiState.update { it.copy(isLoading = false) }
            onDone()
        }
    }

    // ── FCM Token ─────────────────────────────────────────────
    fun updateFcmToken(token: String) {
        viewModelScope.launch { repo.updateFcmToken(token) }
    }

    fun clearError() = _uiState.update { it.copy(error = null) }
}
