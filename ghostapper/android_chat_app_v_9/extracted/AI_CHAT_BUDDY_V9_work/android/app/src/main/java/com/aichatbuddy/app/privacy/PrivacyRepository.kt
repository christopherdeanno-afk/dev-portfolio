package com.aichatbuddy.app.privacy

import com.aichatbuddy.app.db.AppSettingEntity
import com.aichatbuddy.app.db.ChatDao

class PrivacyRepository(private val dao: ChatDao) {
    suspend fun setSaveChatHistory(enabled: Boolean) {
        dao.upsertSetting(AppSettingEntity("save_chat_history", enabled.toString()))
    }

    suspend fun setDataSharingOptOut(enabled: Boolean) {
        dao.upsertSetting(AppSettingEntity("data_sharing_opt_out", enabled.toString()))
    }

    suspend fun setAdsPersonalizationOptOut(enabled: Boolean) {
        dao.upsertSetting(AppSettingEntity("ads_personalization_opt_out", enabled.toString()))
    }
}
