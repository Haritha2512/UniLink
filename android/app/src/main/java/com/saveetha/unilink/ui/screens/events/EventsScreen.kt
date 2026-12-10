package com.saveetha.unilink.ui.screens.events

import androidx.compose.animation.*
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.ConfirmationNumber
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import coil.compose.AsyncImage
import com.saveetha.unilink.BuildConfig
import com.saveetha.unilink.data.model.EventResponse
import com.saveetha.unilink.ui.theme.*
import com.saveetha.unilink.viewmodel.EventViewModel

private val CATEGORIES = listOf(
    "all" to "🎯 All",
    "hackathon" to "🏆 Hackathons",
    "workshop" to "💻 Workshops",
    "seminar" to "🎤 Seminars",
    "cultural" to "🎨 Cultural",
    "sports" to "⚽ Sports",
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun EventsScreen(
    onOpenEvent: (String) -> Unit,
    onOpenMyEvents: () -> Unit,
    viewModel: EventViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsState()
    var searchInput by remember { mutableStateOf("") }
    var showCreateDialog by remember { mutableStateOf(false) }

    // Form state
    var title by remember { mutableStateOf("") }
    var desc by remember { mutableStateOf("") }
    var venue by remember { mutableStateOf("") }
    var organizer by remember { mutableStateOf("") }
    var eventType by remember { mutableStateOf("hackathon") }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Events & Opportunities", color = TextPrimary, fontWeight = FontWeight.Bold) },
                actions = {
                    IconButton(onClick = onOpenMyEvents) {
                        Icon(Icons.Default.ConfirmationNumber, contentDescription = "My Registrations", tint = PrimaryLight)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = BgSurface),
            )
        },
        floatingActionButton = {
            FloatingActionButton(
                onClick = { showCreateDialog = true },
                containerColor = Primary,
                contentColor = Color.White,
            ) {
                Icon(Icons.Default.Add, contentDescription = "Publish Event")
            }
        },
        containerColor = BgBase,
    ) { padding ->

        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(horizontal = 16.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            Spacer(Modifier.height(4.dp))

            // Search Bar
            OutlinedTextField(
                value = searchInput,
                onValueChange = {
                    searchInput = it
                    viewModel.loadEvents(q = it.ifBlank { null })
                },
                placeholder = { Text("Search title, venue, organizer...", color = TextMuted, fontSize = 13.sp) },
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

            // Category Filter Chips
            var selectedType by remember { mutableStateOf("all") }
            LazyRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                items(CATEGORIES) { (catId, label) ->
                    val isSelected = selectedType == catId
                    FilterChip(
                        selected = isSelected,
                        onClick = { 
                            selectedType = catId
                            viewModel.fetchUpcomingEvents(eventType = if(catId == "all") null else catId)
                        },
                        label = { Text(label) },
                    )
                }
            }

            Text("Upcoming Campus Events (${uiState.upcomingEvents.size})", color = TextSecondary, fontWeight = FontWeight.SemiBold, fontSize = 14.sp)

            if (uiState.isLoading) {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator(color = Primary)
                }
            } else if (uiState.upcomingEvents.isNotEmpty()) {
                LazyColumn(
                    verticalArrangement = Arrangement.spacedBy(14.dp),
                    modifier = Modifier.fillMaxSize(),
                ) {
                    items(uiState.upcomingEvents, key = { it.id }) { ev ->
                        EventComposeCard(
                            event = ev,
                            onOpen = { onOpenEvent(ev.id) },
                            onRegister = { viewModel.toggleRegistration(ev.id) },
                        )
                    }
                }
            } else {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    Text("No upcoming campus events found.", color = TextMuted, fontSize = 14.sp)
                }
            }
        }
    }

    // Create Event Dialog
    if (showCreateDialog) {
        AlertDialog(
            onDismissRequest = { showCreateDialog = false },
            containerColor = BgElevated,
            title = { Text("Publish Campus Event", color = TextPrimary, fontWeight = FontWeight.Bold) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    OutlinedTextField(value = title, onValueChange = { title = it }, label = { Text("Event Title") }, singleLine = true)
                    OutlinedTextField(value = venue, onValueChange = { venue = it }, label = { Text("Venue / Location") }, singleLine = true)
                    OutlinedTextField(value = organizer, onValueChange = { organizer = it }, label = { Text("Organizer / Club") }, singleLine = true)
                    OutlinedTextField(value = desc, onValueChange = { desc = it }, label = { Text("Description") })
                }
            },
            confirmButton = {
                Button(
                    onClick = {
                        if (title.isNotBlank() && venue.isNotBlank() && organizer.isNotBlank()) {
                            showCreateDialog = false
                            val dummyDate = "2026-08-15T10:00:00Z"
                            viewModel.createEvent(title, desc, eventType, dummyDate, venue, organizer) { newId ->
                                onOpenEvent(newId)
                            }
                        }
                    },
                ) { Text("Publish") }
            },
            dismissButton = {
                TextButton(onClick = { showCreateDialog = false }) { Text("Cancel", color = TextMuted) }
            },
        )
    }
}

@Composable
private fun EventComposeCard(
    event: EventResponse,
    onOpen: () -> Unit,
    onRegister: () -> Unit,
) {
    Surface(
        shape = RoundedCornerShape(18.dp),
        color = BgElevated,
        border = androidx.compose.foundation.BorderStroke(1.dp, BorderDefault),
        modifier = Modifier.fillMaxWidth().clickable { onOpen() },
    ) {
        Column {
            // Banner Box
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(130.dp)
                    .background(Primary),
            ) {
                if (!event.bannerUrl.isNullOrEmpty()) {
                    val imgUrl = if (event.bannerUrl.startsWith("/static")) "${BuildConfig.BASE_URL}${event.bannerUrl}" else event.bannerUrl
                    AsyncImage(
                        model = imgUrl,
                        contentDescription = event.title,
                        modifier = Modifier.fillMaxSize(),
                        contentScale = ContentScale.Crop,
                    )
                }

                Surface(
                    shape = CircleShape,
                    color = Color(0xCC080B14),
                    modifier = Modifier.padding(10.dp).align(Alignment.TopStart),
                ) {
                    Text(event.eventType.uppercase(), color = Color.White, fontSize = 10.sp, fontWeight = FontWeight.Bold, modifier = Modifier.padding(horizontal = 8.dp, vertical = 3.dp))
                }
            }

            Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(event.title, color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 17.sp, maxLines = 1)
                Text("📍 ${event.venue} • 🏢 ${event.organizer}", color = TextMuted, fontSize = 12.sp)

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text("🎟️ ${event.registrationCount} registered", color = TextSecondary, fontSize = 12.sp)

                    if (event.isRegistered) {
                        Surface(shape = CircleShape, color = Success) {
                            Text("✓ Registered", color = Color.White, fontSize = 11.sp, fontWeight = FontWeight.Bold, modifier = Modifier.padding(horizontal = 10.dp, vertical = 5.dp))
                        }
                    } else {
                        Button(
                            onClick = onRegister,
                            shape = RoundedCornerShape(8.dp),
                            contentPadding = PaddingValues(horizontal = 14.dp, vertical = 4.dp),
                        ) {
                            Text("Register", fontSize = 12.sp)
                        }
                    }
                }
            }
        }
    }
}
