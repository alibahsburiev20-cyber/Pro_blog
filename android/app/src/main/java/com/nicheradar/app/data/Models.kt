package com.nicheradar.app.data

import kotlinx.serialization.Serializable

/**
 * DTOs mirroring the engine output (data/niches.json etc.), 1:1 with the
 * Python dataclasses in engine/nicheradar/models.py.
 */
@Serializable
data class VideoDto(
    val video_id: String,
    val title: String,
    val channel_id: String = "",
    val channel_name: String = "",
    val published_at: String = "",
    val views: Int = 0,
    val likes: Int = 0,
    val comments: Int = 0,
    val duration_sec: Int = 0,
    val niche: String = "",
    val url: String = "",
    val thumbnail: String = ""
)

@Serializable
data class NicheDto(
    val name: String,
    val keywords: List<String> = emptyList(),
    val video_count: Int = 0,
    val median_velocity: Double = 0.0,
    val median_engagement: Double = 0.0,
    val total_views: Int = 0,
    val growth: Double = 0.0,
    val score: Double = 0.0,
    val top_videos: List<VideoDto> = emptyList()
)

@Serializable
data class ChannelDto(
    val channel_id: String,
    val name: String,
    val niche: String = "",
    val url: String = "",
    val first_video_at: String = "",
    val age_days: Double = 0.0,
    val video_count: Int = 0,
    val median_velocity: Double = 0.0,
    val median_engagement: Double = 0.0,
    val total_views: Int = 0,
    val score: Double = 0.0,
    val top_video: VideoDto? = null
)

@Serializable
data class GapDto(
    val topic: String,
    val demand: Double = 0.0,
    val supply: Int = 0,
    val avg_content_age_days: Double = 0.0,
    val score: Double = 0.0,
    val pain_points: List<String> = emptyList()
)

/** Envelope shared by niches.json / channels.json / gaps.json. */
@Serializable
data class Envelope<T>(
    val schema_version: Int = 1,
    val generated_at: String = "",
    val items: List<T> = emptyList()
)
