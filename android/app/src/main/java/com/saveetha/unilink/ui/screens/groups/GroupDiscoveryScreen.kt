package com.saveetha.unilink.ui.screens.groups

import androidx.compose.animation.*
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import com.saveetha.unilink.data.model.GroupResponse
import com.saveetha.unilink.ui.theme.*
import com.saveetha.unilink.viewmodel.GroupViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun GroupDiscoveryScreen(
    onOpenGroup: (String) -> Unit,
    viewModel: GroupViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsState()
    var selectedTab by remember { mutableIntStateOf(0) }
    var searchInput by remember { mutableStateOf("") }
    var showCreateModal by remember { mutableStateOf(false) }

    // Create Group Form States
    var groupName by remember { mutableStateOf("") }
    var groupDesc by remember { mutableStateOf("") }
    var groupDept by remember { mutableStateOf("Computer Science & Engineering (CSE)") }
    var groupSubject by remember { mutableStateOf("") }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Study Groups Hub", color = TextPrimary, fontWeight = FontWeight.Bold) },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = BgSurface),
            )
        },
        floatingActionButton = {
            FloatingActionButton(
                onClick = { showCreateModal = true },
                containerColor = Primary,
                contentColor = Color.White,
            ) {
                Icon(Icons.Default.Add, contentDescription = "Create Group")
            }
        },
        containerColor = BgBase,
    ) { padding ->

        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding),
        ) {
            // Tabs
            TabRow(
                selectedTabIndex = selectedTab,
                containerColor = BgSurface,
                contentColor = PrimaryLight,
            ) {
                Tab(
                    selected = selectedTab == 0,
                    onClick = { selectedTab = 0 },
                    text = { Text("Discover Groups", fontWeight = FontWeight.SemiBold) },
                )
                Tab(
                    selected = selectedTab == 1,
                    onClick = { selectedTab = 1 },
                    text = { Text("My Groups (${uiState.myGroups.size})", fontWeight = FontWeight.SemiBold) },
                )
            }

            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp),
            ) {
                if (selectedTab == 0) {
                    // Search Bar
                    OutlinedTextField(
                        value = searchInput,
                        onValueChange = {
                            searchInput = it
                            viewModel.discoverGroups(query = it.ifBlank { null })
                        },
                        placeholder = { Text("Search by group name or subject...", color = TextMuted, fontSize = 13.sp) },
                        leadingIcon = { Icon(Icons.Default.Search, contentDescription = null, tint = TextMuted) },
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(14.dp),
                        colors = OutlinedTextFieldDefaults.colors(
                            focusedContainerColor = BgElevated,
                            unfocusedContainerColor = BgSurface,
                            focusedBorderColor = Primary,
                            unfocusedBorderColor = BorderDefault,
                            focusedTextColor = TextPrimary,
                            unfocusedTextColor = TextPrimary,
                        ),
                        singleLine = true,
                    )
                }

                val listToDisplay = if (selectedTab == 0) uiState.groups else uiState.myGroups

                if (uiState.isLoading) {
                    Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                        CircularProgressIndicator(color = Primary)
                    }
                } else if (listToDisplay.isNotEmpty()) {
                    LazyColumn(
                        verticalArrangement = Arrangement.spacedBy(12.dp),
                        modifier = Modifier.fillMaxSize(),
                    ) {
                        items(listToDisplay, key = { it.id }) { group ->
                            GroupComposeCard(
                                group = group,
                                onOpen = { onOpenGroup(group.id) },
                                onJoin = { viewModel.joinGroup(group.id) },
                            )
                        }
                    }
                } else {
                    Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                        Text("No study groups found.", color = TextMuted, fontSize = 14.sp)
                    }
                }
            }
        }
    }

    // ── Create Group Dialog ──────────────────────────────────────
    if (showCreateModal) {
        AlertDialog(
            onDismissRequest = { showCreateModal = false },
            containerColor = BgElevated,
            title = { Text("Create Study Group", color = TextPrimary, fontWeight = FontWeight.Bold) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    OutlinedTextField(
                        value = groupName,
                        onValueChange = { groupName = it },
                        label = { Text("Group Name") },
                        placeholder = { Text("e.g. AI Study Squad") },
                        singleLine = true,
                    )
                    OutlinedTextField(
                        value = groupSubject,
                        onValueChange = { groupSubject = it },
                        label = { Text("Subject / Course") },
                        placeholder = { Text("e.g. Machine Learning") },
                        singleLine = true,
                    )
                    OutlinedTextField(
                        value = groupDesc,
                        onValueChange = { groupDesc = it },
                        label = { Text("Description") },
                        placeholder = { Text("Group goals & meeting times...") },
                    )
                }
            },
            confirmButton = {
                Button(
                    onClick = {
                        if (groupName.isNotBlank() && groupSubject.isNotBlank()) {
                            showCreateModal = false
                            viewModel.createGroup(groupName, groupDesc, groupDept, groupSubject) { newId ->
                                onOpenGroup(newId)
                            }
                        }
                    },
                ) {
                    Text("Create")
                }
            },
            dismissButton = {
                TextButton(onClick = { showCreateModal = false }) { Text("Cancel", color = TextMuted) }
            },
        )
    }
}

@Composable
private fun GroupComposeCard(
    group: GroupResponse,
    onOpen: () -> Unit,
    onJoin: () -> Unit,
) {
    Surface(
        shape = RoundedCornerShape(16.dp),
        color = BgElevated,
        border = androidx.compose.foundation.BorderStroke(1.dp, BorderDefault),
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onOpen() },
    ) {
        Column(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Surface(shape = CircleShape, color = Color(0x306366F1), border = androidx.compose.foundation.BorderStroke(1.dp, Primary)) {
                    Text("📖 ${group.subject}", color = PrimaryLight, fontSize = 11.sp, fontWeight = FontWeight.SemiBold, modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp))
                }

                Text("👥 ${group.memberCount} members", color = TextMuted, fontSize = 12.sp)
            }

            Text(group.name, color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 17.sp)

            Text(group.description, color = TextSecondary, fontSize = 13.sp, maxLines = 2, lineHeight = 18.sp)

            Text("🏫 ${group.department.split("(")[0]} • Admin: ${group.adminName}", color = TextMuted, fontSize = 11.sp)

            if (group.isMember) {
                Button(
                    onClick = onOpen,
                    modifier = Modifier.fillMaxWidth().height(38.dp),
                    shape = RoundedCornerShape(10.dp),
                ) {
                    Text("💬 Open Group Feed →", fontSize = 12.sp)
                }
            } else {
                OutlinedButton(
                    onClick = onJoin,
                    modifier = Modifier.fillMaxWidth().height(38.dp),
                    shape = RoundedCornerShape(10.dp),
                ) {
                    Text("➕ Join Study Group", fontSize = 12.sp)
                }
            }
        }
    }
}
