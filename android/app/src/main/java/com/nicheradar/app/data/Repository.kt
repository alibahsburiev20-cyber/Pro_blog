package com.nicheradar.app.data

import android.content.Context
import com.nicheradar.app.BuildConfig
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.withContext
import kotlinx.serialization.decodeFromString
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import java.net.HttpURLConnection
import java.net.URL

/**
 * Single source of truth: Room cache fed by the JSON files the daily engine
 * job publishes to this repo (see .github/workflows/refresh-data.yml).
 * Works offline — the UI always reads from Room; refresh() only adds data.
 */
class NicheRadarRepository(context: Context) {

    private val db = AppDatabase.build(context)
    private val json = Json { ignoreUnknownKeys = true }

    val niches: Flow<List<NicheDto>> = db.nicheDao().observeAll().map { entities ->
        entities.map { it.toDto() }
    }

    val channels: Flow<List<ChannelDto>> = db.channelDao().observeAll().map { entities ->
        entities.map { it.toDto() }
    }

    val gaps: Flow<List<GapDto>> = db.gapDao().observeAll().map { entities ->
        entities.map { it.toDto() }
    }

    val generatedAt: Flow<String?> = db.metaDao().observe("generated_at")

    /**
     * Downloads all three payloads, then swaps the cache atomically-ish:
     * if any download fails, the old cache stays untouched.
     */
    suspend fun refresh() = withContext(Dispatchers.IO) {
        val nichesEnv = fetchEnvelope<NicheDto>("niches.json")
        val channelsEnv = fetchEnvelope<ChannelDto>("channels.json")
        val gapsEnv = fetchEnvelope<GapDto>("gaps.json")

        db.nicheDao().replaceAll(nichesEnv.items.map { it.toEntity() })
        db.channelDao().replaceAll(channelsEnv.items.map { it.toEntity() })
        db.gapDao().replaceAll(gapsEnv.items.map { it.toEntity() })

        val generatedAt = nichesEnv.generated_at.ifBlank { channelsEnv.generated_at }
        if (generatedAt.isNotBlank()) {
            db.metaDao().put(MetaEntity("generated_at", generatedAt))
        }
    }

    private inline fun <reified T> fetchEnvelope(file: String): Envelope<T> {
        val url = URL("${BuildConfig.DATA_BASE_URL.trimEnd('/')}/$file")
        val connection = (url.openConnection() as HttpURLConnection).apply {
            connectTimeout = 15_000
            readTimeout = 15_000
            requestMethod = "GET"
            setRequestProperty("User-Agent", "NicheRadar-Android")
        }
        try {
            val code = connection.responseCode
            check(code in 200..299) { "HTTP $code while fetching $file" }
            val body = connection.inputStream.bufferedReader().use { it.readText() }
            return json.decodeFromString<Envelope<T>>(body)
        } finally {
            connection.disconnect()
        }
    }

    // --- DTO <-> Entity mapping (lists stored as JSON) --------------------

    private fun NicheDto.toEntity() = NicheEntity(
        name = name,
        keywordsJson = json.encodeToString(keywords),
        videoCount = video_count,
        medianVelocity = median_velocity,
        medianEngagement = median_engagement,
        totalViews = total_views,
        growth = growth,
        score = score,
        topVideosJson = json.encodeToString(top_videos)
    )

    private fun NicheEntity.toDto() = NicheDto(
        name = name,
        keywords = json.decodeFromString<List<String>>(keywordsJson),
        video_count = videoCount,
        median_velocity = medianVelocity,
        median_engagement = medianEngagement,
        total_views = totalViews,
        growth = growth,
        score = score,
        top_videos = json.decodeFromString<List<VideoDto>>(topVideosJson)
    )

    private fun ChannelDto.toEntity() = ChannelEntity(
        channelId = channel_id,
        name = name,
        niche = niche,
        url = url,
        firstVideoAt = first_video_at,
        ageDays = age_days,
        videoCount = video_count,
        medianVelocity = median_velocity,
        medianEngagement = median_engagement,
        totalViews = total_views,
        score = score,
        topVideoJson = top_video?.let { json.encodeToString(it) }
    )

    private fun ChannelEntity.toDto() = ChannelDto(
        channel_id = channelId,
        name = name,
        niche = niche,
        url = url,
        first_video_at = firstVideoAt,
        age_days = ageDays,
        video_count = videoCount,
        median_velocity = medianVelocity,
        median_engagement = medianEngagement,
        total_views = totalViews,
        score = score,
        top_video = topVideoJson?.let { json.decodeFromString<VideoDto>(it) }
    )

    private fun GapDto.toEntity() = GapEntity(
        topic = topic,
        demand = demand,
        supply = supply,
        avgContentAgeDays = avg_content_age_days,
        score = score,
        painPointsJson = json.encodeToString(pain_points)
    )

    private fun GapEntity.toDto() = GapDto(
        topic = topic,
        demand = demand,
        supply = supply,
        avg_content_age_days = avgContentAgeDays,
        score = score,
        pain_points = json.decodeFromString<List<String>>(painPointsJson)
    )
}
