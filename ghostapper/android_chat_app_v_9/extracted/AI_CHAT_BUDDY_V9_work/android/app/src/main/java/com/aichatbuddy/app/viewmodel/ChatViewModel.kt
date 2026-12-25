package com.aichatbuddy.app.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.aichatbuddy.app.data.AuthRepository
import com.aichatbuddy.app.data.ChatRepository
import com.aichatbuddy.app.db.ConversationEntity
import com.aichatbuddy.app.db.MessageEntity
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.flatMapLatest
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

sealed class AuthState {
    data object LoggedOut : AuthState()
    data class LoggedIn(val token: String, val userId: Int) : AuthState()
}

data class UiStatus(
    val busy: Boolean = false,
    val message: String = "Ready",
    val backendConfigured: Boolean = false
)

class ChatViewModel(
    private val authRepository: AuthRepository,
    private val chatRepository: ChatRepository
) : ViewModel() {
    private val _authState = MutableStateFlow<AuthState>(AuthState.LoggedOut)
    val authState: StateFlow<AuthState> = _authState

    private val _selectedConversationId = MutableStateFlow<String?>(null)
    val selectedConversationId: StateFlow<String?> = _selectedConversationId

    private val _status = MutableStateFlow(UiStatus())
    val status: StateFlow<UiStatus> = _status

    val conversations: StateFlow<List<ConversationEntity>> = chatRepository.conversations()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    val messages: StateFlow<List<MessageEntity>> = _selectedConversationId
        .flatMapLatest { id ->
            if (id == null) kotlinx.coroutines.flow.flowOf(emptyList()) else chatRepository.messages(id)
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    fun login(email: String, password: String) = viewModelScope.launch {
        _status.value = UiStatus(busy = true, message = "Logging in…")
        runCatching { authRepository.login(email.trim(), password) }
            .onSuccess {
                _authState.value = AuthState.LoggedIn(it.token, it.user_id)
                ensureConversation()
                _status.value = UiStatus(message = "Logged in", backendConfigured = true)
            }
            .onFailure { _status.value = UiStatus(message = "Login failed: ${it.message ?: it::class.java.simpleName}") }
    }

    fun register(email: String, password: String) = viewModelScope.launch {
        _status.value = UiStatus(busy = true, message = "Creating account…")
        runCatching { authRepository.register(email.trim(), password) }
            .onSuccess {
                _authState.value = AuthState.LoggedIn(it.token, it.user_id)
                ensureConversation()
                _status.value = UiStatus(message = "Account created", backendConfigured = true)
            }
            .onFailure { _status.value = UiStatus(message = "Registration failed: ${it.message ?: it::class.java.simpleName}") }
    }

    fun openReadOnlyDevMode() = viewModelScope.launch {
        ensureConversation()
        _status.value = UiStatus(message = "Read-only dev mode: login required before real backend chat.")
    }

    fun logout() {
        _authState.value = AuthState.LoggedOut
        _status.value = UiStatus(message = "Logged out. Token removed from memory.")
    }

    fun newConversation(title: String = "New chat") = viewModelScope.launch {
        _selectedConversationId.value = chatRepository.newConversation(title)
    }

    fun selectConversation(id: String) {
        _selectedConversationId.value = id
    }

    fun renameCurrent(title: String) = viewModelScope.launch {
        val id = _selectedConversationId.value ?: return@launch
        chatRepository.renameConversation(id, title)
    }

    fun deleteCurrent() = viewModelScope.launch {
        val id = _selectedConversationId.value ?: return@launch
        chatRepository.deleteConversation(id)
        _selectedConversationId.value = conversations.value.firstOrNull { it.id != id }?.id
    }

    fun clearCurrent() = viewModelScope.launch {
        _selectedConversationId.value?.let { chatRepository.clearConversation(it) }
    }

    fun deleteAllLocalData() = viewModelScope.launch {
        chatRepository.deleteAllData()
        _selectedConversationId.value = null
        _status.value = UiStatus(message = "All local conversations/messages deleted.")
    }

    fun send(text: String) = viewModelScope.launch {
        val clean = text.trim()
        if (clean.isBlank()) return@launch
        val auth = _authState.value
        if (auth !is AuthState.LoggedIn) {
            _status.value = UiStatus(message = "Login required before sending real chat messages.")
            return@launch
        }
        val conversationId = _selectedConversationId.value ?: chatRepository.newConversation(clean.take(60)).also { _selectedConversationId.value = it }
        _status.value = UiStatus(busy = true, message = "Sending…", backendConfigured = true)
        chatRepository.send(auth.token, conversationId, clean)
            .onSuccess { _status.value = UiStatus(message = "Reply received", backendConfigured = true) }
            .onFailure { _status.value = UiStatus(message = "Send failed: ${it.message ?: it::class.java.simpleName}", backendConfigured = true) }
    }

    private suspend fun ensureConversation() {
        if (_selectedConversationId.value == null) {
            _selectedConversationId.value = conversations.value.firstOrNull()?.id ?: chatRepository.newConversation()
        }
    }
}

class ChatViewModelFactory(
    private val authRepository: AuthRepository,
    private val chatRepository: ChatRepository
) : ViewModelProvider.Factory {
    @Suppress("UNCHECKED_CAST")
    override fun <T : ViewModel> create(modelClass: Class<T>): T {
        return ChatViewModel(authRepository, chatRepository) as T
    }
}
