package com.aichatbuddy.app

import android.app.Application
import com.aichatbuddy.app.di.AppContainer
import com.google.android.gms.ads.MobileAds

class AiChatBuddyApplication : Application() {
    lateinit var container: AppContainer
        private set

    override fun onCreate() {
        super.onCreate()
        container = AppContainer(this)
        if (BuildConfig.ADMOB_BANNER_AD_UNIT_ID != "NOT_CONFIGURED") {
            MobileAds.initialize(this)
        }
    }
}
