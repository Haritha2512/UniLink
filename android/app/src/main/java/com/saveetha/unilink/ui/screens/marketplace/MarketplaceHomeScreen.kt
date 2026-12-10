package com.saveetha.unilink.ui.screens.marketplace

import androidx.compose.animation.*
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Inventory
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
import com.saveetha.unilink.data.model.ListingResponse
import com.saveetha.unilink.ui.theme.*
import com.saveetha.unilink.viewmodel.MarketplaceViewModel

private val CATEGORIES = listOf(
    "all" to "🛒 All",
    "Textbooks" to "📚 Books",
    "Electronics" to "🔌 Electronics",
    "Lab Equipment" to "🔬 Lab",
    "Hostel Essentials" to "宿 Hostel",
    "Stationery" to "✏️ Stationery",
    "Other" to "🛍️ Other",
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun MarketplaceHomeScreen(
    onOpenItem: (String) -> Unit,
    onOpenMyListings: () -> Unit,
    viewModel: MarketplaceViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsState()
    var searchInput by remember { mutableStateOf("") }
    var showCreateDialog by remember { mutableStateOf(false) }

    // Form state
    var title by remember { mutableStateOf("") }
    var desc by remember { mutableStateOf("") }
    var priceInput by remember { mutableStateOf("") }
    var category by remember { mutableStateOf("Textbooks") }
    var condition by remember { mutableStateOf("Like New") }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Campus Marketplace", color = TextPrimary, fontWeight = FontWeight.Bold) },
                actions = {
                    IconButton(onClick = onOpenMyListings) {
                        Icon(Icons.Default.Inventory, contentDescription = "My Listings", tint = PrimaryLight)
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
                Icon(Icons.Default.Add, contentDescription = "Sell Item")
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
                    viewModel.loadItems(query = it.ifBlank { null })
                },
                placeholder = { Text("Search items, textbooks, gadgets...", color = TextMuted, fontSize = 13.sp) },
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
            LazyRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                items(CATEGORIES) { (catId, label) ->
                    val isSelected = uiState.selectedCategory == catId
                    FilterChip(
                        selected = isSelected,
                        onClick = { viewModel.loadItems(category = catId) },
                        label = { Text(label) },
                    )
                }
            }

            Text("Marketplace Items (${uiState.items.size})", color = TextSecondary, fontWeight = FontWeight.SemiBold, fontSize = 14.sp)

            if (uiState.isLoading) {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator(color = Primary)
                }
            } else if (uiState.items.isNotEmpty()) {
                LazyVerticalGrid(
                    columns = GridCells.Fixed(2),
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp),
                    modifier = Modifier.fillMaxSize(),
                ) {
                    items(uiState.items, key = { it.id }) { item ->
                        MarketplaceComposeCard(
                            item = item,
                            onOpen = { onOpenItem(item.id) },
                        )
                    }
                }
            } else {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    Text("No marketplace items found.", color = TextMuted, fontSize = 14.sp)
                }
            }
        }
    }

    // Create Item Dialog
    if (showCreateDialog) {
        AlertDialog(
            onDismissRequest = { showCreateDialog = false },
            containerColor = BgElevated,
            title = { Text("List Item for Sale", color = TextPrimary, fontWeight = FontWeight.Bold) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    OutlinedTextField(value = title, onValueChange = { title = it }, label = { Text("Item Title") }, singleLine = true)
                    OutlinedTextField(value = priceInput, onValueChange = { priceInput = it }, label = { Text("Price (₹ INR)") }, singleLine = true)
                    OutlinedTextField(value = desc, onValueChange = { desc = it }, label = { Text("Description") })
                }
            },
            confirmButton = {
                Button(
                    onClick = {
                        val p = priceInput.toDoubleOrNull()
                        if (title.isNotBlank() && p != null) {
                            showCreateDialog = false
                            viewModel.createListing(title, desc, category, p, condition) { newId ->
                                onOpenItem(newId)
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
private fun MarketplaceComposeCard(
    item: ListingResponse,
    onOpen: () -> Unit,
) {
    Surface(
        shape = RoundedCornerShape(16.dp),
        color = BgElevated,
        border = androidx.compose.foundation.BorderStroke(1.dp, BorderDefault),
        modifier = Modifier.fillMaxWidth().clickable { onOpen() },
    ) {
        Column {
            // Photo Preview
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(110.dp)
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
                    modifier = Modifier.padding(8.dp).align(Alignment.TopEnd),
                ) {
                    Text("₹${item.price.toInt()}", color = Success, fontSize = 11.sp, fontWeight = FontWeight.Bold, modifier = Modifier.padding(horizontal = 8.dp, vertical = 2.dp))
                }
            }

            Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text(item.title, color = TextPrimary, fontWeight = FontWeight.Bold, fontSize = 14.sp, maxLines = 1)
                Text("👤 ${item.sellerName}", color = TextMuted, fontSize = 11.sp, maxLines = 1)

                Surface(shape = CircleShape, color = Color(0x206366F1)) {
                    Text(item.condition, color = PrimaryLight, fontSize = 10.sp, modifier = Modifier.padding(horizontal = 6.dp, vertical = 2.dp))
                }
            }
        }
    }
}
