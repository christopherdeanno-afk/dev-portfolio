package com.aichatbuddy.app.ads

import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import com.aichatbuddy.app.BuildConfig
import com.google.android.gms.ads.AdRequest
import com.google.android.gms.ads.AdSize
import com.google.android.gms.ads.AdView

@Composable
fun PersonalAdBanner(state: PersonalAdState = PersonalAdState()) {
    val context = LocalContext.current
    if (state.status == "ACTIVE" && state.active && !state.title.isNullOrBlank()) {
        ElevatedCard(
            Modifier
                .fillMaxWidth()
                .padding(vertical = 4.dp)
                .clickable(enabled = !state.clickUrl.isNullOrBlank()) {
                    val url = state.clickUrl
                    if (!url.isNullOrBlank()) context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
                }
        ) {
            Column(Modifier.padding(10.dp)) {
                Text(state.title, style = MaterialTheme.typography.titleSmall)
                if (!state.imageUrl.isNullOrBlank()) Text("Image URL configured: ${state.imageUrl}", style = MaterialTheme.typography.labelSmall)
                if (!state.clickUrl.isNullOrBlank()) Text("Tap to open sponsor link", style = MaterialTheme.typography.labelSmall)
            }
        }
    } else {
        Text("Personal ad: ${state.status}", style = MaterialTheme.typography.labelSmall)
    }
}

@Composable
fun GoogleAdContainer(noAds: Boolean) {
    if (noAds) {
        Text("Google ad disabled for no-ads subscriber", style = MaterialTheme.typography.labelSmall)
        return
    }
    val unitId = BuildConfig.ADMOB_BANNER_AD_UNIT_ID
    if (unitId == "NOT_CONFIGURED" || unitId.isBlank()) {
        Text("Google ad: NOT_CONFIGURED until AdMob app/ad unit IDs are supplied", style = MaterialTheme.typography.labelSmall)
        return
    }
    AndroidView(
        modifier = Modifier.fillMaxWidth().height(56.dp),
        factory = { context ->
            AdView(context).apply {
                setAdSize(AdSize.BANNER)
                adUnitId = unitId
                loadAd(AdRequest.Builder().build())
            }
        }
    )
}
