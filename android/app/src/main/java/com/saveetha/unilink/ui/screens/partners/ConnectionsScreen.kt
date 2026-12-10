package com.saveetha.unilink.ui.screens.partners

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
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
import com.saveetha.unilink.ui.theme.*
import com.saveetha.unilink.viewmodel.PartnerViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ConnectionsScreen(
    onBack: () -> Unit,
    viewModel: PartnerViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsState()
    var selectedTab by remember { mutableIntStateOf(0) }

    LaunchedEffect(Unit) {
        viewModel.loadConnections()
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("My Connections", color = TextPrimary, fontWeight = FontWeight.Bold) },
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
            // Tabs Row
            TabRow(
                selectedTabIndex = selectedTab,
                containerColor = BgSurface,
                contentColor = PrimaryLight,
            ) {
                Tab(
                    selected = selectedTab == 0,
                    onClick = { selectedTab = 0 },
                    text = { Text("Active (${uiState.activeConnections.size})", fontWeight = FontWeight.SemiBold) },
                )
                Tab(
                    selected = selectedTab == 1,
                    onClick = { selectedTab = 1 },
                    text = {
                        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text("Pending", fontWeight = FontWeight.SemiBold)
                            if (uiState.incomingPending.isNotEmpty()) {
                                Surface(shape = CircleShape, color = Danger) {
                                    Text(
                                        "${uiState.incomingPending.size}",
                                        color = Color.White,
                                        fontSize = 10.sp,
                                        fontWeight = FontWeight.Bold,
                                        modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp),
                                    )
                                }
                            }
                        }
                    },
                )
            }

            if (uiState.isLoading) {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator(color = Primary)
                }
            } else when (selectedTab) {
                0 -> {
                    // Active Connections
                    if (uiState.activeConnections.isNotEmpty()) {
                        LazyColumn(
                            contentPadding = PaddingValues(16.dp),
                            verticalArrangement = Arrangement.spacedBy(12.dp),
                            modifier = Modifier.fillMaxSize(),
                        ) {
                            items(uiState.activeConnections) { item ->
                                Surface(
                                    shape = RoundedCornerShape(16.dp),
                                    color = BgElevated,
                                    modifier = Modifier.fillMaxWidth(),
                                ) {
                                    Row(
                                        modifier = Modifier.padding(16.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                    ) {
                                        Row(
                                            horizontalArrangement = Arrangement.spacedBy(12.dp),
                                            verticalAlignment = Alignment.CenterVertically,
                                        ) {
                                            Box(
                                                modifier = Modifier
                                                    .size(44.dp)
                                                    .clip(CircleShape)
                                                    .background(Primary),
                                                contentAlignment = Alignment.Center,
                                            ) {
                                                Text(item.otherUser.name.take(2).uppercase(), color = Color.White, fontWeight = FontWeight.Bold)
                                            }

                                            Column {
                                                Text(item.otherUser.name, color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 15.sp)
                                                Text(item.otherUser.department.split("(")[0], color = TextMuted, fontSize = 12.sp)
                                            }
                                        }

                                        Button(
                                            onClick = {},
                                            shape = RoundedCornerShape(10.dp),
                                            colors = ButtonDefaults.buttonColors(containerColor = Accent),
                                            contentPadding = PaddingValues(horizontal = 14.dp, vertical = 6.dp),
                                        ) {
                                            Text("Message", fontSize = 12.sp)
                                        }
                                    }
                                }
                            }
                        }
                    } else {
                        Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                            Text("No active connections yet.", color = TextMuted, fontSize = 14.sp)
                        }
                    }
                }

                1 -> {
                    // Pending Requests
                    Column(
                        modifier = Modifier
                            .fillMaxSize()
                            .padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(20.dp),
                    ) {
                        Text("Incoming Requests", color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 16.sp)

                        if (uiState.incomingPending.isNotEmpty()) {
                            uiState.incomingPending.forEach { item ->
                                Surface(
                                    shape = RoundedCornerShape(16.dp),
                                    color = BgElevated,
                                    modifier = Modifier.fillMaxWidth(),
                                ) {
                                    Row(
                                        modifier = Modifier.padding(16.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                    ) {
                                        Column {
                                            Text(item.otherUser.name, color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 15.sp)
                                            Text(item.otherUser.department.split("(")[0], color = TextMuted, fontSize = 12.sp)
                                        }

                                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                            Button(
                                                onClick = { viewModel.respondToRequest(item.id, "accepted") },
                                                colors = ButtonDefaults.buttonColors(containerColor = Success),
                                                shape = RoundedCornerShape(8.dp),
                                                contentPadding = PaddingValues(horizontal = 12.dp, vertical = 4.dp),
                                            ) {
                                                Text("Accept", fontSize = 12.sp)
                                            }
                                            OutlinedButton(
                                                onClick = { viewModel.respondToRequest(item.id, "rejected") },
                                                shape = RoundedCornerShape(8.dp),
                                                contentPadding = PaddingValues(horizontal = 12.dp, vertical = 4.dp),
                                            ) {
                                                Text("Decline", fontSize = 12.sp)
                                            }
                                        }
                                    }
                                }
                            }
                        } else {
                            Text("No incoming requests.", color = TextMuted, fontSize = 13.sp)
                        }

                        Text("Outgoing Requests Sent", color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 16.sp)

                        if (uiState.outgoingPending.isNotEmpty()) {
                            uiState.outgoingPending.forEach { item ->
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
                                        Text(item.otherUser.name, color = TextPrimary, fontWeight = FontWeight.Medium, fontSize = 14.sp)
                                        Text("Pending", color = TextMuted, fontSize = 12.sp)
                                    }
                                }
                            }
                        } else {
                            Text("No pending outgoing requests.", color = TextMuted, fontSize = 13.sp)
                        }
                    }
                }
            }
        }
    }
}
