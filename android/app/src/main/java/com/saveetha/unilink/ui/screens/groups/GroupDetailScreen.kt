package com.saveetha.unilink.ui.screens.groups

import android.content.Intent
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.Send
import androidx.compose.material.icons.filled.UploadFile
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
import com.saveetha.unilink.BuildConfig
import com.saveetha.unilink.ui.theme.*
import com.saveetha.unilink.viewmodel.GroupViewModel
import java.io.File

private val EMOJIS = listOf("👍", "❤️", "🚀", "💡", "🔥")

@OptIn(ExperimentalMaterial3Api::class, ExperimentalLayoutApi::class)
@Composable
fun GroupDetailScreen(
    groupId: String,
    onBack: () -> Unit,
    viewModel: GroupViewModel = hiltViewModel(),
) {
    val context = LocalContext.current
    val uiState by viewModel.uiState.collectAsState()
    var selectedTab by remember { mutableIntStateOf(0) }
    var newPostContent by remember { mutableStateOf("") }

    // Upload resource states
    var resourceTitle by remember { mutableStateOf("") }
    var showUploadDialog by remember { mutableStateOf(false) }
    var selectedFileUri by remember { mutableStateOf<Uri?>(null) }
    
    // Post editing state
    var editingPostId by remember { mutableStateOf<String?>(null) }

    val filePickerLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent()
    ) { uri ->
        selectedFileUri = uri
        if (uri != null) showUploadDialog = true
    }

    LaunchedEffect(groupId) {
        viewModel.loadGroupDetail(groupId)
    }

    val group = uiState.selectedGroup

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(group?.name ?: "Study Group", color = TextPrimary, fontWeight = FontWeight.Bold) },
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

        if (uiState.isLoading && group == null) {
            Box(modifier = Modifier.fillMaxSize().padding(padding), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = Primary)
            }
        } else if (group != null) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(padding),
            ) {
                // Header Banner
                Surface(
                    shape = RoundedCornerShape(0.dp),
                    color = BgElevated,
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Surface(shape = CircleShape, color = Color(0x306366F1)) {
                                Text("📖 ${group.subject}", color = PrimaryLight, fontSize = 11.sp, fontWeight = FontWeight.SemiBold, modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp))
                            }

                            if (group.isMember) {
                                OutlinedButton(
                                    onClick = { viewModel.leaveGroup(group.id, onDone = onBack) },
                                    shape = RoundedCornerShape(10.dp),
                                    contentPadding = PaddingValues(horizontal = 12.dp, vertical = 4.dp),
                                ) {
                                    Text("Leave Group", fontSize = 12.sp)
                                }
                            } else {
                                Button(
                                    onClick = { viewModel.joinGroup(group.id) },
                                    shape = RoundedCornerShape(10.dp),
                                    contentPadding = PaddingValues(horizontal = 12.dp, vertical = 4.dp),
                                ) {
                                    Text("➕ Join Group", fontSize = 12.sp)
                                }
                            }
                        }

                        Text(group.name, color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 18.sp)
                        Text(group.description, color = TextSecondary, fontSize = 13.sp, lineHeight = 18.sp)
                    }
                }

                // Tabs
                TabRow(
                    selectedTabIndex = selectedTab,
                    containerColor = BgSurface,
                    contentColor = PrimaryLight,
                ) {
                    Tab(selected = selectedTab == 0, onClick = { selectedTab = 0 }, text = { Text("Feed", fontWeight = FontWeight.SemiBold) })
                    Tab(selected = selectedTab == 1, onClick = { selectedTab = 1 }, text = { Text("Resources", fontWeight = FontWeight.SemiBold) })
                    Tab(selected = selectedTab == 2, onClick = { selectedTab = 2 }, text = { Text("Members", fontWeight = FontWeight.SemiBold) })
                }

                when (selectedTab) {
                    0 -> {
                        // FEED TAB
                        Column(
                            modifier = Modifier
                                .fillMaxSize()
                                .padding(16.dp),
                            verticalArrangement = Arrangement.spacedBy(14.dp),
                        ) {
                            if (group.isMember) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                                    verticalAlignment = Alignment.CenterVertically,
                                ) {
                                    OutlinedTextField(
                                        value = newPostContent,
                                        onValueChange = { newPostContent = it },
                                        placeholder = { Text("Post a question or note...", color = TextMuted, fontSize = 13.sp) },
                                        modifier = Modifier.weight(1f),
                                        shape = RoundedCornerShape(12.dp),
                                    )

                                    if (editingPostId != null) {
                                        IconButton(onClick = { 
                                            editingPostId = null
                                            newPostContent = ""
                                        }) {
                                            Icon(Icons.Default.Close, contentDescription = "Cancel", tint = MaterialTheme.colorScheme.error)
                                        }
                                    }

                                    IconButton(
                                        onClick = {
                                            if (newPostContent.isNotBlank()) {
                                                if (editingPostId != null) {
                                                    viewModel.updatePost(group.id, editingPostId!!, newPostContent)
                                                    editingPostId = null
                                                } else {
                                                    viewModel.createPost(group.id, newPostContent)
                                                }
                                                newPostContent = ""
                                            }
                                        },
                                        modifier = Modifier.size(48.dp).background(Primary, RoundedCornerShape(12.dp)),
                                    ) {
                                        Icon(if (editingPostId != null) Icons.Default.Check else Icons.Default.Send, contentDescription = "Post", tint = Color.White)
                                    }
                                }
                            }

                            LazyColumn(
                                verticalArrangement = Arrangement.spacedBy(12.dp),
                                modifier = Modifier.fillMaxSize(),
                            ) {
                                items(uiState.posts) { post ->
                                    Surface(
                                        shape = RoundedCornerShape(14.dp),
                                        color = BgElevated,
                                        modifier = Modifier.fillMaxWidth(),
                                    ) {
                                        Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                            Row(horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()) {
                                                Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
                                                    Box(
                                                        modifier = Modifier.size(36.dp).clip(CircleShape).background(Primary),
                                                        contentAlignment = Alignment.Center,
                                                    ) {
                                                        Text(post.authorName.take(2).uppercase(), color = Color.White, fontWeight = FontWeight.Bold, fontSize = 13.sp)
                                                    }
                                                    Text(post.authorName, color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 14.sp)
                                                }

                                                if (post.isMine) {
                                                    var expanded by remember { mutableStateOf(false) }
                                                    Box {
                                                        IconButton(onClick = { expanded = true }) {
                                                            Icon(Icons.Default.MoreVert, contentDescription = "Options", tint = TextMuted)
                                                        }
                                                        DropdownMenu(
                                                            expanded = expanded,
                                                            onDismissRequest = { expanded = false }
                                                        ) {
                                                            DropdownMenuItem(
                                                                text = { Text("Edit") },
                                                                onClick = {
                                                                    expanded = false
                                                                    editingPostId = post.id
                                                                    newPostContent = post.content
                                                                }
                                                            )
                                                            DropdownMenuItem(
                                                                text = { Text("Delete", color = MaterialTheme.colorScheme.error) },
                                                                onClick = {
                                                                    expanded = false
                                                                    viewModel.deletePost(group.id, post.id)
                                                                }
                                                            )
                                                        }
                                                    }
                                                }
                                            }

                                            Text(post.content, color = TextSecondary, fontSize = 13.sp, lineHeight = 18.sp)
                                            if (post.isEdited) {
                                                Text("(edited)", color = TextMuted, fontSize = 10.sp)
                                            }

                                            // Emoji Reactions Bar
                                            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                                EMOJIS.forEach { emoji ->
                                                    val count = post.reactionCounts[emoji] ?: 0
                                                    val isReacted = post.userReactedEmoji == emoji
                                                    Surface(
                                                        shape = CircleShape,
                                                        color = if (isReacted) Color(0x406366F1) else BgSurface,
                                                        border = androidx.compose.foundation.BorderStroke(1.dp, if (isReacted) Primary else BorderDefault),
                                                        modifier = Modifier.clickable { viewModel.reactToPost(group.id, post.id, emoji) },
                                                    ) {
                                                        Text(
                                                            if (count > 0) "$emoji $count" else emoji,
                                                            fontSize = 11.sp,
                                                            modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
                                                        )
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }

                    1 -> {
                        // RESOURCES TAB
                        Column(
                            modifier = Modifier
                                .fillMaxSize()
                                .padding(16.dp),
                            verticalArrangement = Arrangement.spacedBy(14.dp),
                        ) {
                            if (group.isMember) {
                                Button(
                                    onClick = { filePickerLauncher.launch("*/*") },
                                    modifier = Modifier.fillMaxWidth(),
                                    shape = RoundedCornerShape(12.dp),
                                ) {
                                    Icon(Icons.Default.UploadFile, contentDescription = null)
                                    Spacer(Modifier.width(8.dp))
                                    Text("Upload Notes / PDF Resource")
                                }
                            }

                            LazyColumn(
                                verticalArrangement = Arrangement.spacedBy(12.dp),
                                modifier = Modifier.fillMaxSize(),
                            ) {
                                items(uiState.resources) { res ->
                                    Surface(
                                        shape = RoundedCornerShape(14.dp),
                                        color = BgElevated,
                                        modifier = Modifier.fillMaxWidth(),
                                    ) {
                                        Row(
                                            modifier = Modifier.padding(14.dp),
                                            horizontalArrangement = Arrangement.SpaceBetween,
                                            verticalAlignment = Alignment.CenterVertically,
                                        ) {
                                            Column {
                                                Text(res.title, color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 14.sp)
                                                Text("📄 ${res.fileType.uppercase()} • Uploaded by ${res.uploaderName}", color = TextMuted, fontSize = 11.sp)
                                            }

                                            Button(
                                                onClick = {
                                                    val url = if (res.fileUrl.startsWith("/static")) "${BuildConfig.BASE_URL}${res.fileUrl}" else res.fileUrl
                                                    val intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
                                                    context.startActivity(intent)
                                                },
                                                shape = RoundedCornerShape(8.dp),
                                                contentPadding = PaddingValues(horizontal = 12.dp, vertical = 4.dp),
                                            ) {
                                                Text("Open", fontSize = 12.sp)
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }

                    2 -> {
                        // MEMBERS TAB
                        LazyColumn(
                            contentPadding = PaddingValues(16.dp),
                            verticalArrangement = Arrangement.spacedBy(10.dp),
                            modifier = Modifier.fillMaxSize(),
                        ) {
                            items(uiState.members) { m ->
                                Surface(
                                    shape = RoundedCornerShape(12.dp),
                                    color = BgElevated,
                                    modifier = Modifier.fillMaxWidth(),
                                ) {
                                    Row(
                                        modifier = Modifier.padding(12.dp),
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                        verticalAlignment = Alignment.CenterVertically,
                                    ) {
                                        Text(m.name, color = TextPrimary, fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
                                        if (m.role == "admin") {
                                            Surface(shape = CircleShape, color = Color(0x306366F1)) {
                                                Text("👑 Admin", color = PrimaryLight, fontSize = 11.sp, modifier = Modifier.padding(horizontal = 8.dp, vertical = 2.dp))
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    // Upload Resource Title Dialog
    if (showUploadDialog && selectedFileUri != null) {
        AlertDialog(
            onDismissRequest = { showUploadDialog = false },
            containerColor = BgElevated,
            title = { Text("Upload Resource", color = TextPrimary, fontWeight = FontWeight.Bold) },
            text = {
                OutlinedTextField(
                    value = resourceTitle,
                    onValueChange = { resourceTitle = it },
                    label = { Text("Title / Topic") },
                    placeholder = { Text("e.g. Unit 2 Neural Networks PDF") },
                    singleLine = true,
                )
            },
            confirmButton = {
                Button(
                    onClick = {
                        val uri = selectedFileUri ?: return@Button
                        val stream = context.contentResolver.openInputStream(uri)
                        val tempFile = File.createTempFile("upload_", ".tmp", context.cacheDir)
                        stream?.use { input -> tempFile.outputStream().use { output -> input.copyTo(output) } }
                        viewModel.uploadResource(groupId, tempFile, resourceTitle.ifBlank { "Study Material" })
                    },
                ) {
                    Text("Upload")
                }
            },
            dismissButton = {
                TextButton(onClick = { showUploadDialog = false }) { Text("Cancel", color = TextMuted) }
            },
        )
    }
}
