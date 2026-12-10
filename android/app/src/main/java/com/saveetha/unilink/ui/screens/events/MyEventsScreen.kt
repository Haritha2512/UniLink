package com.saveetha.unilink.ui.screens.events

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import com.saveetha.unilink.ui.theme.*
import com.saveetha.unilink.viewmodel.EventViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun MyEventsScreen(
    onOpenEvent: (String) -> Unit,
    onBack: () -> Unit,
    viewModel: EventViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsState()

    LaunchedEffect(Unit) {
        viewModel.fetchMyEvents()
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("My Registrations", color = TextPrimary, fontWeight = FontWeight.Bold) },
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
                .padding(padding)
                .padding(16.dp),
        ) {
            if (uiState.myEvents.isNotEmpty()) {
                LazyColumn(
                    verticalArrangement = Arrangement.spacedBy(12.dp),
                    modifier = Modifier.fillMaxSize(),
                ) {
                    items(uiState.myEvents, key = { it.id }) { ev ->
                        Surface(
                            shape = RoundedCornerShape(16.dp),
                            color = BgElevated,
                            border = androidx.compose.foundation.BorderStroke(1.dp, BorderDefault),
                            modifier = Modifier.fillMaxWidth(),
                        ) {
                            Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                Surface(shape = RoundedCornerShape(20.dp), color = Success) {
                                    Text("✓ Registered", color = androidx.compose.ui.graphics.Color.White, fontSize = 10.sp, fontWeight = FontWeight.Bold, modifier = Modifier.padding(horizontal = 8.dp, vertical = 2.dp))
                                }
                                Text(ev.title, color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 16.sp)
                                Text("📍 ${ev.venue} • 🏢 ${ev.organizer}", color = TextMuted, fontSize = 12.sp)

                                Row(horizontalArrangement = Arrangement.spacedBy(10.dp), modifier = Modifier.fillMaxWidth()) {
                                    Button(
                                        onClick = { onOpenEvent(ev.id) },
                                        modifier = Modifier.weight(1f),
                                        shape = RoundedCornerShape(8.dp),
                                    ) { Text("View Event Details", fontSize = 12.sp) }

                                    OutlinedButton(
                                        onClick = { viewModel.toggleRegistration(ev.id) },
                                        shape = RoundedCornerShape(8.dp),
                                    ) { Text("Cancel", fontSize = 12.sp) }
                                }
                            }
                        }
                    }
                }
            } else {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    Text("No event registrations yet.", color = TextMuted, fontSize = 14.sp)
                }
            }
        }
    }
}
