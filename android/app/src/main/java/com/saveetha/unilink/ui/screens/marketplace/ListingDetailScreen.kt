package com.saveetha.unilink.ui.screens.marketplace

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Email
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
import com.saveetha.unilink.viewmodel.MarketplaceViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ListingDetailScreen(
    listingId: String,
    onBack: () -> Unit,
    viewModel: MarketplaceViewModel = hiltViewModel(),
) {
    val context = LocalContext.current
    val uiState by viewModel.uiState.collectAsState()

    LaunchedEffect(listingId) {
        viewModel.loadItemDetail(listingId)
    }

    val item = uiState.selectedItem

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(item?.title ?: "Item Details", color = TextPrimary, fontWeight = FontWeight.Bold) },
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

        if (uiState.isLoading && item == null) {
            Box(modifier = Modifier.fillMaxSize().padding(padding), contentAlignment = Alignment.Center) {
                CircularProgressIndicator(color = Primary)
            }
        } else if (item != null) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(padding)
                    .verticalScroll(rememberScrollState()),
            ) {
                // Photo
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(240.dp)
                        .background(Primary),
                ) {
                    if (item.images.isNotEmpty()) {
                        val imgUrl = if (item.images[0].startsWith("/static")) "${BuildConfig.BASE_URL}${item.images[0]}" else item.images[0]
                        AsyncImage(
                            model = imgUrl,
                            contentDescription = item.title,
                            modifier = Modifier.fillMaxSize(),
                            contentScale = ContentScale.Crop,
                        )
                    }

                    Surface(
                        shape = CircleShape,
                        color = Color(0xCC080B14),
                        modifier = Modifier.padding(14.dp).align(Alignment.TopEnd),
                    ) {
                        Text("₹${item.price.toInt()}", color = Success, fontSize = 16.sp, fontWeight = FontWeight.Bold, modifier = Modifier.padding(horizontal = 12.dp, vertical = 4.dp))
                    }
                }

                Column(
                    modifier = Modifier.padding(20.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp),
                ) {
                    Text(item.title, color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 22.sp)

                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Surface(shape = CircleShape, color = Color(0x206366F1)) {
                            Text(item.category, color = PrimaryLight, fontSize = 12.sp, modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp))
                        }
                        Surface(shape = CircleShape, color = Color(0x2010B981)) {
                            Text(item.condition, color = Success, fontSize = 12.sp, modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp))
                        }
                    }

                    // Seller Info Card
                    Surface(
                        shape = RoundedCornerShape(16.dp),
                        color = BgElevated,
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text("SELLER DETAILS", color = TextMuted, fontSize = 11.sp, fontWeight = FontWeight.Bold)
                            Text(item.sellerName, color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 15.sp)
                            Text("🎓 ${item.sellerEmail}", color = TextSecondary, fontSize = 13.sp)
                        }
                    }

                    // Contact CTA
                    if (item.isSeller) {
                        if (item.status == "available") {
                            Button(
                                onClick = { viewModel.markAsSold(item.id) },
                                modifier = Modifier.fillMaxWidth().height(46.dp),
                                shape = RoundedCornerShape(12.dp),
                            ) { Text("✓ Mark as Sold", fontSize = 13.sp) }
                        }
                    } else if (item.status == "available") {
                        Button(
                            onClick = {
                                val intent = Intent(Intent.ACTION_SENDTO).apply {
                                    data = Uri.parse("mailto:${item.sellerEmail}")
                                    putExtra(Intent.EXTRA_SUBJECT, "Interested in buying: ${item.title}")
                                }
                                context.startActivity(intent)
                            },
                            modifier = Modifier.fillMaxWidth().height(46.dp),
                            shape = RoundedCornerShape(12.dp),
                        ) {
                            Icon(Icons.Default.Email, contentDescription = null)
                            Spacer(Modifier.width(8.dp))
                            Text("Contact Seller via Email", fontSize = 13.sp)
                        }
                    }

                    Text("Description", color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 18.sp)
                    Text(item.description, color = TextSecondary, fontSize = 14.sp, lineHeight = 22.sp)
                }
            }
        }
    }
}
