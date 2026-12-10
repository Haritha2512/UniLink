package com.saveetha.unilink.ui.screens.events

import android.content.Intent
import android.provider.CalendarContract
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.CalendarMonth
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import coil.compose.AsyncImage
import com.saveetha.unilink.BuildConfig
import com.saveetha.unilink.ui.theme.*
import com.saveetha.unilink.viewmodel.EventViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun EventDetailScreen(
    eventId: String,
    onBack: () -> Unit,
    viewModel: EventViewModel = hiltViewModel(),
) {
    val context = LocalContext.current
    val uiState by viewModel.uiState.collectAsState()

    LaunchedEffect(eventId) {
        viewModel.loadEventDetail(eventId)
    }

    val event = uiState.selectedEvent

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(event?.title ?: "Event Details", color = TextPrimary, fontWeight = FontWeight.Bold) },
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

        if (uiState.isLoading && event == null) {
            Box(modifier = Modifier.fillMaxSize().padding(padding), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = Primary)
            }
        } else if (event != null) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(padding)
                    .verticalScroll(rememberScrollState()),
            ) {
                // Banner Image
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(200.dp)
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
                        modifier = Modifier.padding(14.dp).align(Alignment.TopStart),
                    ) {
                        Text(event.eventType.uppercase(), color = Color.White, fontSize = 11.sp, fontWeight = FontWeight.Bold, modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp))
                    }
                }

                Column(
                    modifier = Modifier.padding(20.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp),
                ) {
                    Text(event.title, color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 22.sp, lineHeight = 28.sp)

                    // Details Card
                    Surface(
                        shape = RoundedCornerShape(16.dp),
                        color = BgElevated,
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            Text("📍 Venue: ${event.venue}", color = TextPrimary, fontSize = 14.sp)
                            Text("🏢 Organizer: ${event.organizer}", color = TextPrimary, fontSize = 14.sp)
                            Text("🎟️ Registrations: ${event.registrationCount}", color = PrimaryLight, fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
                        }
                    }

                    // Action Buttons
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp), modifier = Modifier.fillMaxWidth()) {
                        Button(
                            onClick = { viewModel.toggleRegistration(event.id) },
                            modifier = Modifier.weight(1f).height(46.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = if (event.isRegistered) Success else Primary),
                            shape = RoundedCornerShape(12.dp),
                        ) {
                            Text(if (event.isRegistered) "✓ Registered (Cancel)" else "🚀 Register Now", fontSize = 13.sp)
                        }

                        // Add to Calendar Intent
                        OutlinedButton(
                            onClick = {
                                val intent = Intent(Intent.ACTION_INSERT).apply {
                                    data = CalendarContract.Events.CONTENT_URI
                                    putExtra(CalendarContract.Events.TITLE, event.title)
                                    putExtra(CalendarContract.Events.EVENT_LOCATION, event.venue)
                                    putExtra(CalendarContract.Events.DESCRIPTION, event.description)
                                }
                                context.startActivity(intent)
                            },
                            modifier = Modifier.height(46.dp),
                            shape = RoundedCornerShape(12.dp),
                        ) {
                            Icon(Icons.Default.CalendarMonth, contentDescription = "Calendar")
                        }
                    }

                    Text("About this Event", color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 18.sp)
                    Text(event.description, color = TextSecondary, fontSize = 14.sp, lineHeight = 22.sp)
                }
            }
        }
    }
}
