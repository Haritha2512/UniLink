package com.saveetha.unilink.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.saveetha.unilink.BuildConfig
import com.saveetha.unilink.data.local.TokenManager
import com.saveetha.unilink.data.model.*
import com.saveetha.unilink.data.repository.ChatRepository
import com.saveetha.unilink.utils.Result
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import okhttp3.WebSocket
import okhttp3.WebSocketListener
import java.io.File
import javax.inject.Inject

data class ChatUiState(
    val isLoading: Boolean = false,
    val conversations: List<ConversationResponse> = emptyList(),
    val selectedConv: ConversationResponse? = null,
    val messages: List<MessageResponse> = emptyList(),
    val typingUser: String? = null,
    val isConnected: Boolean = false,
    val error: String? = null,
)

@HiltViewModel
class ChatViewModel @Inject constructor(
    private val repo: ChatRepository,
    private val tokenManager: TokenManager,
    private val json: Json,
) : ViewModel() {

    private val _uiState = MutableStateFlow(ChatUiState())
    val uiState: StateFlow<ChatUiState> = _uiState.asStateFlow()

    private var webSocket: WebSocket? = null
    private val okHttpClient = OkHttpClient()

    init {
        loadConversations()
    }

    fun loadConversations() {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            when (val res = repo.listMyConversations()) {
                is Result.Success -> _uiState.update { it.copy(isLoading = false, conversations = res.data) }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun openDirectChat(targetUserId: String, onDone: (String) -> Unit) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true) }
            when (val res = repo.getOrCreateConversation(targetUserId)) {
                is Result.Success -> {
                    _uiState.update { it.copy(isLoading = false, selectedConv = res.data) }
                    loadConversations()
                    onDone(res.data.id)
                }
                is Result.Error -> _uiState.update { it.copy(isLoading = false, error = res.message) }
                Result.Loading -> Unit
            }
        }
    }

    fun selectConversation(convId: String) {
        val conv = _uiState.value.conversations.find { it.id == convId }
        _uiState.update { it.copy(selectedConv = conv) }
        loadMessages(convId)
        connectWebSocket(convId)
    }

    fun loadMessages(convId: String) {
        viewModelScope.launch {
            when (val res = repo.getMessages(convId)) {
                is Result.Success -> _uiState.update { it.copy(messages = res.data) }
                else -> Unit
            }
            repo.markRead(convId)
        }
    }

    fun sendMessage(convId: String, content: String, attachments: List<String> = emptyList()) {
        if (webSocket != null && _uiState.value.isConnected) {
            val payload = mapOf("type" to "message", "content" to content)
            webSocket?.send(json.encodeToString(kotlinx.serialization.serializer(), payload))
        } else {
            viewModelScope.launch {
                when (val res = repo.sendMessageRest(convId, content, attachments)) {
                    is Result.Success -> {
                        _uiState.update { it.copy(messages = it.messages + res.data) }
                    }
                    else -> Unit
                }
            }
        }
    }

    fun updateMessage(convId: String, messageId: String, newContent: String) {
        if (webSocket != null && _uiState.value.isConnected) {
            val payload = mapOf("type" to "message_edit", "message_id" to messageId, "content" to newContent)
            webSocket?.send(json.encodeToString(kotlinx.serialization.serializer(), payload))
        } else {
            viewModelScope.launch {
                repo.updateMessage(convId, messageId, newContent)
            }
        }
    }

    fun deleteMessage(convId: String, messageId: String) {
        if (webSocket != null && _uiState.value.isConnected) {
            val payload = mapOf("type" to "message_delete", "message_id" to messageId)
            webSocket?.send(json.encodeToString(kotlinx.serialization.serializer(), payload))
        } else {
            viewModelScope.launch {
                repo.deleteMessage(convId, messageId)
            }
        }
    }

    fun uploadAndSendFile(convId: String, file: File) {
        viewModelScope.launch {
            when (val res = repo.uploadAttachment(file)) {
                is Result.Success -> {
                    val fileUrl = res.data["file_url"]
                    if (fileUrl != null) {
                        sendMessage(convId, "Attachment", listOf(fileUrl))
                    }
                }
                else -> Unit
            }
        }
    }

    private fun connectWebSocket(convId: String) {
        webSocket?.close(1000, "Switching room")
        val token = tokenManager.getAccessToken() ?: return

        val wsUrl = BuildConfig.BASE_URL.replace("http", "ws") + "api/v1/chat/ws/$convId?token=$token"
        val request = Request.Builder().url(wsUrl).build()

        webSocket = okHttpClient.newWebSocket(request, object : WebSocketListener() {
            override fun onOpen(webSocket: WebSocket, response: Response) {
                _uiState.update { it.copy(isConnected = true) }
            }

            override fun onMessage(webSocket: WebSocket, text: String) {
                try {
                    val jsonElem = json.parseToJsonElement(text).jsonObject
                    val type = jsonElem["type"]?.jsonPrimitive?.content
                    if (type == "new_message") {
                        val msgObj = jsonElem["message"]
                        if (msgObj != null) {
                            val msg = json.decodeFromJsonElement(MessageResponse.serializer(), msgObj)
                            _uiState.update { state ->
                                if (state.messages.any { it.id == msg.id }) state
                                else state.copy(messages = state.messages + msg)
                            }
                        }
                    } else if (type == "message_edit") {
                        val msgObj = jsonElem["message"]
                        if (msgObj != null) {
                            val msg = json.decodeFromJsonElement(MessageResponse.serializer(), msgObj)
                            _uiState.update { state ->
                                state.copy(messages = state.messages.map { if (it.id == msg.id) msg else it })
                            }
                        }
                    } else if (type == "message_delete") {
                        val msgId = jsonElem["message_id"]?.jsonPrimitive?.content
                        if (msgId != null) {
                            _uiState.update { state ->
                                state.copy(messages = state.messages.filter { it.id != msgId })
                            }
                        }
                    } else if (type == "typing") {
                        val userName = jsonElem["user_name"]?.jsonPrimitive?.content
                        val isTyping = jsonElem["is_typing"]?.jsonPrimitive?.content == "true"
                        _uiState.update { it.copy(typingUser = if (isTyping) userName else null) }
                    }
                } catch (e: Exception) {
                    e.printStackTrace()
                }
            }

            override fun onClosed(webSocket: WebSocket, code: Int, reason: String) {
                _uiState.update { it.copy(isConnected = false) }
            }

            override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?) {
                _uiState.update { it.copy(isConnected = false) }
            }
        })
    }

    override fun onCleared() {
        super.onCleared()
        webSocket?.close(1000, "ViewModel cleared")
    }

    fun clearError() = _uiState.update { it.copy(error = null) }
}
