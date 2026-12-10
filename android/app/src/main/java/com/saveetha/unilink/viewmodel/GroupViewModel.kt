package com.saveetha.unilink.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.saveetha.unilink.data.model.*
import com.saveetha.unilink.data.repository.GroupRepository
import com.saveetha.unilink.utils.Result
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.io.File
import javax.inject.Inject

data class GroupUiState(
    val isLoading: Boolean = false,
    val groups: List<GroupResponse> = emptyList(),
    val myGroups: List<GroupResponse> = emptyList(),
    val selectedGroup: GroupResponse? = null,
    val posts: List<PostResponse> = emptyList(),
    val resources: List<ResourceResponse> = emptyList(),
    val members: List<GroupMemberResponse> = emptyList(),
    val error: String? = null,
    val actionMessage: String? = null,
)

@HiltViewModel
class GroupViewModel @Inject constructor(
    private val repo: GroupRepository,
) : ViewModel() {

    private val _uiState = MutableStateFlow(GroupUiState())
    val uiState: StateFlow<GroupUiState> = _uiState.asStateFlow()

    init {
        discoverGroups()
        loadMyGroups()
    }

    fun discoverGroups(department: String? = null, subject: String? = null, query: String? = null) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            when (val res = repo.discoverGroups(department = department, subject = subject, query = query)) {
                is Result.Success -> _uiState.update { it.copy(isLoading = false, groups = res.data.items) }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun loadMyGroups() {
        viewModelScope.launch {
            when (val res = repo.getMyGroups()) {
                is Result.Success -> _uiState.update { it.copy(myGroups = res.data) }
                else -> Unit
            }
        }
    }

    fun createGroup(name: String, description: String, department: String, subject: String, onDone: (String) -> Unit) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            when (val res = repo.createGroup(GroupCreateRequest(name, description, department, subject))) {
                is Result.Success -> {
                    _uiState.update { it.copy(isLoading = false, selectedGroup = res.data) }
                    loadMyGroups()
                    discoverGroups()
                    onDone(res.data.id)
                }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun loadGroupDetail(groupId: String) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            when (val res = repo.getGroupDetail(groupId)) {
                is Result.Success -> _uiState.update { it.copy(isLoading = false, selectedGroup = res.data) }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading -> Unit
            }
            loadPosts(groupId)
            loadResources(groupId)
            loadMembers(groupId)
        }
    }

    fun joinGroup(groupId: String) {
        viewModelScope.launch {
            when (val res = repo.joinGroup(groupId)) {
                is Result.Success -> {
                    _uiState.update { it.copy(selectedGroup = res.data) }
                    loadMyGroups()
                    discoverGroups()
                }
                is Result.Error -> _uiState.update { it.copy(error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun leaveGroup(groupId: String, onDone: () -> Unit = {}) {
        viewModelScope.launch {
            when (val res = repo.leaveGroup(groupId)) {
                is Result.Success -> {
                    loadMyGroups()
                    discoverGroups()
                    onDone()
                }
                is Result.Error -> _uiState.update { it.copy(error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun loadPosts(groupId: String) {
        viewModelScope.launch {
            when (val res = repo.getGroupPosts(groupId)) {
                is Result.Success -> _uiState.update { it.copy(posts = res.data) }
                else -> Unit
            }
        }
    }

    fun createPost(groupId: String, content: String) {
        viewModelScope.launch {
            when (val res = repo.createGroupPost(groupId, content)) {
                is Result.Success -> loadPosts(groupId)
                is Result.Error -> _uiState.update { it.copy(error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun updatePost(groupId: String, postId: String, content: String) {
        viewModelScope.launch {
            when (val res = repo.updateGroupPost(groupId, postId, content)) {
                is Result.Success -> loadPosts(groupId)
                is Result.Error -> _uiState.update { it.copy(error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun deletePost(groupId: String, postId: String) {
        viewModelScope.launch {
            when (val res = repo.deleteGroupPost(groupId, postId)) {
                is Result.Success -> loadPosts(groupId)
                is Result.Error -> _uiState.update { it.copy(error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun reactToPost(groupId: String, postId: String, emoji: String) {
        viewModelScope.launch {
            when (val res = repo.reactToPost(groupId, postId, emoji)) {
                is Result.Success -> loadPosts(groupId)
                else -> Unit
            }
        }
    }

    fun loadResources(groupId: String) {
        viewModelScope.launch {
            when (val res = repo.getGroupResources(groupId)) {
                is Result.Success -> _uiState.update { it.copy(resources = res.data) }
                else -> Unit
            }
        }
    }

    fun uploadResource(groupId: String, file: File, title: String, description: String? = null) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true) }
            when (val res = repo.uploadResource(groupId, file, title, description)) {
                is Result.Success -> {
                    _uiState.update { it.copy(isLoading = false, actionMessage = "Resource uploaded!") }
                    loadResources(groupId)
                }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun loadMembers(groupId: String) {
        viewModelScope.launch {
            when (val res = repo.getGroupMembers(groupId)) {
                is Result.Success -> _uiState.update { it.copy(members = res.data) }
                else -> Unit
            }
        }
    }

    fun clearError() = _uiState.update { it.copy(error = null, actionMessage = null) }
}
