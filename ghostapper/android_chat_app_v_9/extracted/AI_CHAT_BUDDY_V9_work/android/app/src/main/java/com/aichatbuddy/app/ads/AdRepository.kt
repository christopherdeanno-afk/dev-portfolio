package com.aichatbuddy.app.ads

import com.aichatbuddy.app.network.AdBannerDto
import com.aichatbuddy.app.network.BackendApi
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow

data class PersonalAdState(
    val status: String = "NOT_CONFIGURED",
    val active: Boolean = false,
    val title: String? = null,
    val imageUrl: String? = null,
    val clickUrl: String? = null,
    val message: String = "Personal ad endpoint/config is not configured."
)

class AdRepository(private val api: BackendApi) {
    private val _personalAd = MutableStateFlow(PersonalAdState())
    val personalAd: StateFlow<PersonalAdState> = _personalAd

    suspend fun refreshPersonalBanner() {
        runCatching { api.personalBanner() }
            .onSuccess { dto: AdBannerDto ->
                _personalAd.value = PersonalAdState(
                    status = dto.status,
                    active = dto.active,
                    title = dto.title,
                    imageUrl = dto.image_url,
                    clickUrl = dto.click_url,
                    message = if (dto.active) "Personal ad loaded from backend config." else "No active personal ad."
                )
            }
            .onFailure {
                _personalAd.value = PersonalAdState(
                    status = "FAILED_SELF_TEST",
                    active = false,
                    message = "Personal ad endpoint failed: ${it.message ?: it::class.java.simpleName}"
                )
            }
    }
}
