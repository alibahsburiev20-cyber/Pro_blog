package com.nicheradar.app.ui

import android.content.Context
import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.Lightbulb
import androidx.compose.material.icons.filled.PlayCircle
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.TrendingUp
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import coil.compose.AsyncImage
import com.nicheradar.app.data.ChannelDto
import com.nicheradar.app.data.GapDto
import com.nicheradar.app.data.NicheDto
import com.nicheradar.app.data.VideoDto
import java.util.Locale
import kotlin.math.abs

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun NicheRadarApp(vm: MainViewModel = viewModel()) {
    val state by vm.state.collectAsState()
    var tab by remember { mutableIntStateOf(0) }
    var selectedNiche by remember { mutableStateOf<NicheDto?>(null) }
    var selectedChannel by remember { mutableStateOf<ChannelDto?>(null) }
    var selectedGap by remember { mutableStateOf<GapDto?>(null) }

    fun clearSelection() {
        selectedNiche = null
        selectedChannel = null
        selectedGap = null
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("NicheRadar") },
                actions = {
                    if (state.refreshing) {
                        CircularProgressIndicator(
                            modifier = Modifier.size(20.dp),
                            strokeWidth = 2.dp
                        )
                        Spacer(Modifier.width(16.dp))
                    } else {
                        IconButton(onClick = vm::refresh) {
                            Icon(Icons.Filled.Refresh, contentDescription = "Refresh data")
                        }
                    }
                }
            )
        },
        bottomBar = {
            NavigationBar {
                NavigationBarItem(
                    selected = tab == 0,
                    onClick = { tab = 0; clearSelection() },
                    icon = { Icon(Icons.Filled.TrendingUp, contentDescription = null) },
                    label = { Text("Niches") }
                )
                NavigationBarItem(
                    selected = tab == 1,
                    onClick = { tab = 1; clearSelection() },
                    icon = { Icon(Icons.Filled.PlayCircle, contentDescription = null) },
                    label = { Text("Channels") }
                )
                NavigationBarItem(
                    selected = tab == 2,
                    onClick = { tab = 2; clearSelection() },
                    icon = { Icon(Icons.Filled.Lightbulb, contentDescription = null) },
                    label = { Text("Gaps") }
                )
            }
        }
    ) { padding ->
        Box(
            Modifier
                .padding(padding)
                .fillMaxSize()
        ) {
            when {
                selectedNiche != null -> NicheDetail(selectedNiche!!) { selectedNiche = null }
                selectedChannel != null -> ChannelDetail(selectedChannel!!) { selectedChannel = null }
                selectedGap != null -> GapDetail(selectedGap!!) { selectedGap = null }
                tab == 0 -> NicheList(state) { selectedNiche = it }
                tab == 1 -> ChannelList(state) { selectedChannel = it }
                else -> GapList(state) { selectedGap = it }
            }
        }
    }
}

// ---------------------------------------------------------------------------
// Lists
// ---------------------------------------------------------------------------

@Composable
private fun NicheList(state: UiState, onClick: (NicheDto) -> Unit) {
    when {
        state.loading && state.niches.isEmpty() -> CenteredSpinner()
        state.niches.isEmpty() -> EmptyState(
            state.error ?: "No data yet. Check your connection and tap refresh."
        )
        else -> LazyColumn(
            Modifier.fillMaxSize(),
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            item { HeaderLine(state) }
            items(state.niches, key = { it.name }) { niche ->
                NicheCard(niche) { onClick(niche) }
            }
        }
    }
}

@Composable
private fun ChannelList(state: UiState, onClick: (ChannelDto) -> Unit) {
    when {
        state.loading && state.channels.isEmpty() -> CenteredSpinner()
        state.channels.isEmpty() -> EmptyState(
            state.error ?: "No channels yet. Check your connection and tap refresh."
        )
        else -> LazyColumn(
            Modifier.fillMaxSize(),
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            item { HeaderLine(state) }
            items(state.channels, key = { it.channel_id }) { channel ->
                ChannelCard(channel) { onClick(channel) }
            }
        }
    }
}

@Composable
private fun GapList(state: UiState, onClick: (GapDto) -> Unit) {
    when {
        state.loading && state.gaps.isEmpty() -> CenteredSpinner()
        state.gaps.isEmpty() -> EmptyState(
            state.error ?: "No gaps yet. Check your connection and tap refresh."
        )
        else -> LazyColumn(
            Modifier.fillMaxSize(),
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            item { HeaderLine(state) }
            items(state.gaps, key = { it.topic }) { gap ->
                GapCard(gap) { onClick(gap) }
            }
        }
    }
}

// ---------------------------------------------------------------------------
// Cards
// ---------------------------------------------------------------------------

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun NicheCard(niche: NicheDto, onClick: () -> Unit) {
    Card(onClick = onClick, modifier = Modifier.fillMaxWidth()) {
        Column(
            Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    niche.name,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.weight(1f)
                )
                ScoreChip(niche.score)
            }
            if (niche.keywords.isNotEmpty()) {
                Text(
                    niche.keywords.joinToString(" · "),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Stat("Videos", niche.video_count.toString())
                Stat("Views/day", formatCount(niche.median_velocity))
                Stat("Growth", "\u00D7%.1f".format(niche.growth))
                Stat("Engage", "%.1f%%".format(niche.median_engagement * 100))
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun ChannelCard(channel: ChannelDto, onClick: () -> Unit) {
    Card(onClick = onClick, modifier = Modifier.fillMaxWidth()) {
        Column(
            Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    channel.name,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.weight(1f),
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )
                ScoreChip(channel.score)
            }
            Text(
                channel.niche,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Stat("Age", formatAge(channel.age_days))
                Stat("Views/day", formatCount(channel.median_velocity))
                Stat("Videos", channel.video_count.toString())
                Stat("Total views", formatCount(channel.total_views.toDouble()))
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun GapCard(gap: GapDto, onClick: () -> Unit) {
    Card(onClick = onClick, modifier = Modifier.fillMaxWidth()) {
        Column(
            Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    gap.topic,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.weight(1f)
                )
                ScoreChip(gap.score)
            }
            Row(
                Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Stat("Demand", gap.demand.toInt().toString())
                Stat("Supply", gap.supply.toString())
                Stat("Avg content age", formatAge(gap.avg_content_age_days))
            }
        }
    }
}

// ---------------------------------------------------------------------------
// Details
// ---------------------------------------------------------------------------

@Composable
private fun NicheDetail(niche: NicheDto, onBack: () -> Unit) {
    LazyColumn(
        Modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        item { BackHeader(niche.name, onBack) }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    DetailStatRow("Score", niche.score.toInt().toString())
                    DetailStatRow("Videos analyzed", niche.video_count.toString())
                    DetailStatRow("Median views/day", formatCount(niche.median_velocity))
                    DetailStatRow("Median engagement", "%.1f%%".format(niche.median_engagement * 100))
                    DetailStatRow("Growth (fresh vs older)", "\u00D7%.2f".format(niche.growth))
                    DetailStatRow("Total views", formatCount(niche.total_views.toDouble()))
                    if (niche.keywords.isNotEmpty()) {
                        DetailStatRow("Keywords", niche.keywords.joinToString(", "))
                    }
                }
            }
        }
        if (niche.top_videos.isNotEmpty()) {
            item { SectionTitle("Top videos right now") }
            items(niche.top_videos, key = { it.video_id }) { video -> VideoRow(video) }
        }
    }
}

@Composable
private fun ChannelDetail(channel: ChannelDto, onBack: () -> Unit) {
    val context = LocalContext.current
    LazyColumn(
        Modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        item { BackHeader(channel.name, onBack) }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    DetailStatRow("Score", channel.score.toInt().toString())
                    DetailStatRow("Niche", channel.niche)
                    DetailStatRow("Channel age", formatAge(channel.age_days))
                    DetailStatRow("First video seen", prettyDate(channel.first_video_at))
                    DetailStatRow("Median views/day", formatCount(channel.median_velocity))
                    DetailStatRow("Median engagement", "%.1f%%".format(channel.median_engagement * 100))
                    DetailStatRow("Videos analyzed", channel.video_count.toString())
                    DetailStatRow("Total views", formatCount(channel.total_views.toDouble()))
                }
            }
        }
        item {
            Button(
                onClick = { openUrl(context, channel.url) },
                modifier = Modifier.fillMaxWidth()
            ) {
                Text("Open channel on YouTube")
            }
        }
        val topVideo = channel.top_video
        if (topVideo != null) {
            item { SectionTitle("Bestselling video") }
            item { VideoRow(topVideo) }
        }
    }
}

@Composable
private fun GapDetail(gap: GapDto, onBack: () -> Unit) {
    LazyColumn(
        Modifier.fillMaxSize(),
        contentPadding = PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        item { BackHeader(gap.topic, onBack) }
        item {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    DetailStatRow("Gap score", gap.score.toInt().toString())
                    DetailStatRow("Search demand (0-100)", gap.demand.toInt().toString())
                    DetailStatRow("Competing videos", gap.supply.toString())
                    DetailStatRow("Avg. age of existing content", formatAge(gap.avg_content_age_days))
                }
            }
        }
        if (gap.pain_points.isNotEmpty()) {
            item { SectionTitle("What viewers are asking for") }
            items(gap.pain_points) { point ->
                Card(Modifier.fillMaxWidth()) {
                    Text(
                        "\u201C$point\u201D",
                        Modifier.padding(14.dp),
                        style = MaterialTheme.typography.bodyMedium
                    )
                }
            }
        }
    }
}

// ---------------------------------------------------------------------------
// Shared pieces
// ---------------------------------------------------------------------------

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun VideoRow(video: VideoDto) {
    val context = LocalContext.current
    Card(
        onClick = { openUrl(context, video.url) },
        modifier = Modifier.fillMaxWidth()
    ) {
        Row(
            Modifier.padding(12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            AsyncImage(
                model = video.thumbnail.ifBlank { null },
                contentDescription = null,
                modifier = Modifier
                    .size(width = 118.dp, height = 66.dp)
                    .clip(RoundedCornerShape(8.dp))
                    .background(MaterialTheme.colorScheme.surfaceVariant),
                contentScale = ContentScale.Crop
            )
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(
                    video.title,
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis
                )
                Spacer(Modifier.height(4.dp))
                if (video.channel_name.isNotBlank()) {
                    Text(
                        video.channel_name,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis
                    )
                }
                Text(
                    "${formatCount(video.views.toDouble())} views \u00B7 ${prettyDate(video.published_at)}",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
        }
    }
}

@Composable
private fun ScoreChip(score: Double) {
    val color = when {
        score >= 70 -> Color(0xFF16A34A)
        score >= 40 -> Color(0xFFD97706)
        else -> Color(0xFF64748B)
    }
    Surface(color = color, shape = RoundedCornerShape(50)) {
        Text(
            score.toInt().toString(),
            color = Color.White,
            style = MaterialTheme.typography.labelLarge,
            fontWeight = FontWeight.Bold,
            modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp)
        )
    }
}

@Composable
private fun Stat(label: String, value: String) {
    Column {
        Text(value, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold)
        Text(
            label,
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
    }
}

@Composable
private fun DetailStatRow(label: String, value: String) {
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
        Text(
            label,
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
        Text(
            value,
            style = MaterialTheme.typography.bodyMedium,
            fontWeight = FontWeight.SemiBold
        )
    }
}

@Composable
private fun SectionTitle(text: String) {
    Text(
        text,
        style = MaterialTheme.typography.titleMedium,
        fontWeight = FontWeight.Bold,
        modifier = Modifier.padding(top = 4.dp)
    )
}

@Composable
private fun BackHeader(title: String, onBack: () -> Unit) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        IconButton(onClick = onBack) {
            Icon(Icons.Filled.ArrowBack, contentDescription = "Back")
        }
        Text(
            title,
            style = MaterialTheme.typography.titleLarge,
            fontWeight = FontWeight.Bold,
            modifier = Modifier.weight(1f)
        )
    }
}

@Composable
private fun HeaderLine(state: UiState) {
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        val generatedAt = state.generatedAt
        if (!generatedAt.isNullOrBlank()) {
            Text(
                "Updated ${prettyDate(generatedAt)}",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
        val error = state.error
        if (error != null) {
            Text(
                "Update failed: $error",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.error
            )
        }
    }
}

@Composable
private fun CenteredSpinner() {
    Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
        CircularProgressIndicator()
    }
}

@Composable
private fun EmptyState(text: String) {
    Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
        Text(
            text,
            Modifier.padding(24.dp),
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
    }
}

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

private fun openUrl(context: Context, url: String) {
    if (url.isBlank()) return
    runCatching {
        context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
    }
}

private fun formatCount(value: Double): String {
    val locale = Locale.US
    return when {
        abs(value) >= 1_000_000 -> String.format(locale, "%.1fM", value / 1_000_000)
        abs(value) >= 1_000 -> String.format(locale, "%.1fK", value / 1_000)
        else -> value.toInt().toString()
    }
}

private fun formatAge(days: Double): String {
    return when {
        days < 30 -> "${days.toInt()}d"
        days < 365 -> "${(days / 30).toInt()} mo"
        else -> "%.1f y".format(days / 365)
    }
}

/** "2027-01-01T17:53:27Z" -> "2027-01-01 17:53" (good enough for display). */
private fun prettyDate(iso: String): String {
    if (iso.isBlank()) return "-"
    return iso.replace("T", " ").substringBeforeLast(":").removeSuffix("Z")
}
