package com.saveetha.unilink.ui.screens.chat

import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.background
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material.icons.filled.AttachFile
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Close
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import com.saveetha.unilink.ui.theme.*
import com.saveetha.unilink.viewmodel.ChatViewModel
import java.io.File

@OptIn(ExperimentalMaterial3Api::class, ExperimentalFoundationApi::class)
@Composable
fun ChatConversationScreen(
    conversationId: String,
    onBack: () -> Unit,
    viewModel: ChatViewModel = hiltViewModel(),
) {
    val context = LocalContext.current
    val uiState by viewModel.uiState.collectAsState()
    var inputContent by remember { mutableStateOf("") }
    
    // Edit state
    var editingMessageId by remember { mutableStateOf<String?>(null) }
    var showMenuForMessageId by remember { mutableStateOf<String?>(null) }

    val filePickerLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent()
    ) { uri: Uri? ->
        if (uri != null) {
            val stream = context.contentResolver.openInputStream(uri)
            val tempFile = File.createTempFile("chat_file_", ".tmp", context.cacheDir)
            stream?.use { input -> tempFile.outputStream().use { output -> input.copyTo(output) } }
            viewModel.uploadAndSendFile(conversationId, tempFile)
        }
    }

    LaunchedEffect(conversationId) {
        viewModel.selectConversation(conversationId)
    }

    val title = uiState.selectedConv?.name ?: (uiState.selectedConv?.participants?.firstOrNull()?.name ?: "Chat Room")

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text(title, color = TextPrimary, fontWeight = FontWeight.Bold)
                        Box(
                            modifier = Modifier
                                .size(8.dp)
                                .clip(CircleShape)
                                .background(if (uiState.isConnected) Success else Color(0xFFF59E0B))
                        )
                    }
                },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Back", tint = TextPrimary)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = BgSurface),
            )
        },
        containerColor = BgBase,
    ) { padding ->

        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding),
        ) {
            // Message List
            LazyColumn(
                modifier = Modifier
                    .weight(1f)
                    .fillMaxWidth()
                    .padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                items(uiState.messages) { msg ->
                    val isMine = msg.isMine
                    var expanded by remember { mutableStateOf(false) }

                    Column(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalAlignment = if (isMine) Alignment.End else Alignment.Start,
                    ) {
                        Box {
                            Surface(
                            shape = RoundedCornerShape(
                                topStart = 16.dp,
                                topEnd = 16.dp,
                                bottomStart = if (isMine) 16.dp else 4.dp,
                                bottomEnd = if (isMine) 4.dp else 16.dp,
                            ),
                            color = if (isMine) Primary else BgElevated,
                            modifier = Modifier
                                .widthIn(max = 280.dp)
                                .combinedClickable(
                                    onClick = {},
                                    onLongClick = { if (isMine) expanded = true }
                                ),
                        ) {
                            Column(modifier = Modifier.padding(12.dp)) {
                                if (!isMine) {
                                    Text(msg.senderName, color = PrimaryLight, fontSize = 11.sp, fontWeight = FontWeight.Bold)
                                    Spacer(Modifier.height(2.dp))
                                }
                                Text(msg.content, color = Color.White, fontSize = 14.sp, lineHeight = 18.sp)
                                if (msg.isEdited) {
                                    Text("(edited)", color = Color.White.copy(alpha = 0.7f), fontSize = 10.sp, modifier = Modifier.align(Alignment.End))
                                }
                            }
                        }

                        DropdownMenu(
                            expanded = expanded,
                            onDismissRequest = { expanded = false }
                        ) {
                            DropdownMenuItem(
                                text = { Text("Edit") },
                                onClick = {
                                    expanded = false
                                    editingMessageId = msg.id
                                    inputContent = msg.content
                                }
                            )
                            DropdownMenuItem(
                                text = { Text("Delete", color = MaterialTheme.colorScheme.error) },
                                onClick = {
                                    expanded = false
                                    viewModel.deleteMessage(conversationId, msg.id)
                                }
                            )
                        }
                        }
                    }
                }

                item {
                    if (uiState.typingUser != null) {
                        Text("✏️ ${uiState.typingUser} is typing...", color = PrimaryLight, fontSize = 12.sp)
                    }
                }
            }

            // Input Composer
            Surface(
                color = BgSurface,
                border = androidx.compose.foundation.BorderStroke(1.dp, BorderDefault),
                modifier = Modifier.fillMaxWidth(),
            ) {
                Row(
                    modifier = Modifier
                        .padding(12.dp)
                        .fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    if (editingMessageId == null) {
                        IconButton(onClick = { filePickerLauncher.launch("*/*") }) {
                            Icon(Icons.Default.AttachFile, contentDescription = "Attach", tint = TextMuted)
                        }
                    } else {
                        IconButton(onClick = { 
                            editingMessageId = null
                            inputContent = ""
                        }) {
                            Icon(Icons.Default.Close, contentDescription = "Cancel Edit", tint = MaterialTheme.colorScheme.error)
                        }
                    }

                    OutlinedTextField(
                        value = inputContent,
                        onValueChange = { inputContent = it },
                        placeholder = { Text("Type message...", color = TextMuted, fontSize = 13.sp) },
                        modifier = Modifier.weight(1f),
                        shape = RoundedCornerShape(20.dp),
                        singleLine = true,
                    )

                    IconButton(
                        onClick = {
                            if (inputContent.isNotBlank()) {
                                if (editingMessageId != null) {
                                    viewModel.updateMessage(conversationId, editingMessageId!!, inputContent)
                                    editingMessageId = null
                                } else {
                                    viewModel.sendMessage(conversationId, inputContent)
                                }
                                inputContent = ""
                            }
                        },
                        modifier = Modifier
                            .size(44.dp)
                            .background(Primary, CircleShape),
                    ) {
                        Icon(
                            if (editingMessageId != null) Icons.Default.Check else Icons.AutoMirrored.Filled.Send, 
                            contentDescription = "Send", 
                            tint = Color.White
                        )
                    }
                }
            }
        }
    }
}
