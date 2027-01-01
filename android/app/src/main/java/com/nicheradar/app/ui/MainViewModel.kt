package com.nicheradar.app.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.nicheradar.app.data.ChannelDto
import com.nicheradar.app.data.GapDto
import com.nicheradar.app.data.NicheDto
import com.nicheradar.app.data.NicheRadarRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

data class UiState(
    val loading: Boolean = true,
    val refreshing: Boolean = false,
    val error: String? = null,
    val generatedAt: String? = null,
    val niches: List<NicheDto> = emptyList(),
    val channels: List<ChannelDto> = emptyList(),
    val gaps: List<GapDto> = emptyList()
)

class MainViewModel(app: Application) : AndroidViewModel(app) {

    private val repo = NicheRadarRepository(app)

    private val refreshing = MutableStateFlow(false)
    private val error = MutableStateFlow<String?>(null)

    val state: StateFlow<UiState> = combine(
        repo.niches, repo.channels, repo.gaps, repo.generatedAt
    ) { niches, channels, gaps, generatedAt ->
        UiData(niches, channels, gaps, generatedAt)
    }.combineWithUiFlags()

    private fun kotlinx.coroutines.flow.Flow<UiData>.combineWithUiFlags(): StateFlow<UiState> =
        combine(this, refreshing, error) { data, isRefreshing, err ->
            val cacheEmpty = data.niches.isEmpty() && data.channels.isEmpty() && data.gaps.isEmpty()
            UiState(
                loading = cacheEmpty && isRefreshing,
                refreshing = isRefreshing,
                error = err,
                generatedAt = data.generatedAt,
                niches = data.niches,
                channels = data.channels,
                gaps = data.gaps
            )
        }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), UiState())

    private data class UiData(
        val niches: List<NicheDto>,
        val channels: List<ChannelDto>,
        val gaps: List<GapDto>,
        val generatedAt: String?
    )

    init {
        refresh()
    }

    fun refresh() {
        viewModelScope.launch {
            refreshing.value = true
            error.value = null
            runCatching { repo.refresh() }
                .onFailure { error.value = it.message ?: "Update failed" }
            refreshing.value = false
        }
    }
}
