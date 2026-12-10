package com.saveetha.unilink.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.saveetha.unilink.data.model.EventResponse
import com.saveetha.unilink.data.repository.EventRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class EventUiState(
    val upcomingEvents: List<EventResponse> = emptyList(),
    val events: List<EventResponse> = emptyList(), // added alias
    val myEvents: List<EventResponse> = emptyList(),
    val selectedEvent: EventResponse? = null,
    val selectedType: String = "all",
    val isLoading: Boolean = false,
    val error: String? = null
)

@HiltViewModel
class EventViewModel @Inject constructor(
    private val repository: EventRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(EventUiState())
    val uiState: StateFlow<EventUiState> = _uiState.asStateFlow()

    init {
        loadEvents()
    }

    fun loadEvents(type: String? = null, q: String? = null) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null, selectedType = type ?: "all") }
            try {
                val response = repository.listEvents(eventType = if (type == "all") null else type, upcomingOnly = true, query = q)
                _uiState.update { it.copy(isLoading = false, upcomingEvents = response.items, events = response.items) }
            } catch (e: Exception) {
                _uiState.update { it.copy(isLoading = false, error = e.localizedMessage) }
            }
        }
    }

    fun createEvent(title: String, desc: String, type: String, date: String, venue: String, org: String, onSuccess: (String) -> Unit) {
        // Dummy implementation since backend endpoint for create event doesn't exist
        onSuccess("dummy_id")
    }

    fun fetchUpcomingEvents(eventType: String? = null, query: String? = null) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            try {
                val response = repository.listEvents(eventType = eventType, upcomingOnly = true, query = query)
                _uiState.update { it.copy(isLoading = false, upcomingEvents = response.items) }
            } catch (e: Exception) {
                _uiState.update { it.copy(isLoading = false, error = e.localizedMessage) }
            }
        }
    }

    fun fetchMyEvents() {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            try {
                val registrations = repository.getMyRegistrations()
                _uiState.update { it.copy(isLoading = false, myEvents = registrations.map { it.event }) }
            } catch (e: Exception) {
                _uiState.update { it.copy(isLoading = false, error = e.localizedMessage) }
            }
        }
    }

    fun loadEventDetail(eventId: String) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            try {
                val event = repository.getEventDetail(eventId)
                _uiState.update { it.copy(isLoading = false, selectedEvent = event) }
            } catch (e: Exception) {
                _uiState.update { it.copy(isLoading = false, error = e.localizedMessage) }
            }
        }
    }

    fun toggleRegistration(eventId: String, onSuccess: () -> Unit = {}) {
        viewModelScope.launch {
            try {
                val currentEvent = _uiState.value.selectedEvent
                val updatedEvent = if (currentEvent?.isRegistered == true) {
                    repository.cancelRegistration(eventId)
                    currentEvent.copy(isRegistered = false, registrationCount = currentEvent.registrationCount - 1)
                } else {
                    repository.registerForEvent(eventId)
                }
                
                _uiState.update { state -> 
                    val newUpcoming = state.upcomingEvents.map { if (it.id == eventId) updatedEvent else it }
                    val newEvents = state.events.map { if (it.id == eventId) updatedEvent else it }
                    state.copy(
                        selectedEvent = updatedEvent,
                        upcomingEvents = newUpcoming,
                        events = newEvents
                    )
                }
                onSuccess()
            } catch (e: Exception) {
                _uiState.update { it.copy(error = e.localizedMessage) }
            }
        }
    }

    fun clearError() {
        _uiState.update { it.copy(error = null) }
    }
}
