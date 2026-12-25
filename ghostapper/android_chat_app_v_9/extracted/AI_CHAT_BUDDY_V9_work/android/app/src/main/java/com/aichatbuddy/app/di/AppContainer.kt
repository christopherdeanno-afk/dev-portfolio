package com.aichatbuddy.app.di

import android.content.Context
import androidx.room.Room
import com.aichatbuddy.app.BuildConfig
import com.aichatbuddy.app.data.AuthRepository
import com.aichatbuddy.app.data.ChatRepository
import com.aichatbuddy.app.billing.BillingRepository
import com.aichatbuddy.app.ads.AdRepository
import com.aichatbuddy.app.privacy.PrivacyRepository
import com.aichatbuddy.app.db.AppDatabase
import com.aichatbuddy.app.network.BackendApi
import com.squareup.moshi.Moshi
import com.squareup.moshi.kotlin.reflect.KotlinJsonAdapterFactory
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.moshi.MoshiConverterFactory
import java.util.concurrent.TimeUnit

class AppContainer(context: Context) {
    val database: AppDatabase = Room.databaseBuilder(
        context.applicationContext,
        AppDatabase::class.java,
        "ai_chat_buddy_local.db"
    ).fallbackToDestructiveMigration().build()

    private val logging = HttpLoggingInterceptor().apply {
        level = if (BuildConfig.DEBUG) HttpLoggingInterceptor.Level.BASIC else HttpLoggingInterceptor.Level.NONE
    }

    private val okHttp = OkHttpClient.Builder()
        .connectTimeout(30, TimeUnit.SECONDS)
        .readTimeout(90, TimeUnit.SECONDS)
        .writeTimeout(90, TimeUnit.SECONDS)
        .addInterceptor(logging)
        .build()

    private val moshi = Moshi.Builder().add(KotlinJsonAdapterFactory()).build()

    val backendApi: BackendApi = Retrofit.Builder()
        .baseUrl(BuildConfig.BACKEND_BASE_URL)
        .client(okHttp)
        .addConverterFactory(MoshiConverterFactory.create(moshi))
        .build()
        .create(BackendApi::class.java)

    val authRepository = AuthRepository(backendApi)
    val chatRepository = ChatRepository(database.chatDao(), backendApi)
    val billingRepository = BillingRepository(context.applicationContext, backendApi)
    val adRepository = AdRepository(backendApi)
    val privacyRepository = PrivacyRepository(database.chatDao())
}
