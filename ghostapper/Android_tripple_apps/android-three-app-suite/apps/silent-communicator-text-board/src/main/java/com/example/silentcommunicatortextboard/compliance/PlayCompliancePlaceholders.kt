package com.example.silentcommunicatortextboard.compliance

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.Divider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.unit.dp

/**
 * GOOGLE PLAY COMPLIANCE PLACEHOLDER WIRING.
 *
 * PLACEHOLDER_ONLY: these URLs and backend routes are deliberately wired into the UI so they cannot be
 * forgotten during Play Console preparation. They are NOT production-compliant until the values are
 * replaced with real public 200-OK pages and real backend implementations.
 */
object PlayCompliancePlaceholders {
    const val appName = "Silent Communicator Text Board"

    const val privacyPolicyUrl = "https://example.com/silent-communicator-text-board/privacy-policy-PLACEHOLDER_ONLY"
    const val termsOfUseUrl = "https://example.com/silent-communicator-text-board/terms-of-use-PLACEHOLDER_ONLY"
    const val supportUrl = "https://example.com/silent-communicator-text-board/support-PLACEHOLDER_ONLY"
    const val webAccountDeletionUrl = "https://example.com/silent-communicator-text-board/delete-account-PLACEHOLDER_ONLY"

    const val apiAccountDeletionRoute = "POST /api/account/delete"
    const val apiReportContentRoute = "POST /api/report-content"
    const val apiBlockUserRoute = "POST /api/block-user"
    const val googlePlayBillingRtdnWebhookRoute = "POST /webhooks/google-play-billing"

    const val reviewerEmail = "reviewer@REPLACE_WITH_PRODUCTION_DOMAIN.example"
    const val reviewerPassword = "REPLACE_WITH_SECURE_REVIEWER_PASSWORD"

    const val accountsEnabled = false
    const val ugcEnabled = false
    const val inAppPurchasesOrSubscriptionsEnabled = false

    fun assertReleaseReady() {
        val placeholders = listOf(
            privacyPolicyUrl,
            termsOfUseUrl,
            supportUrl,
            webAccountDeletionUrl,
            reviewerEmail,
            reviewerPassword
        ).filter { it.contains("PLACEHOLDER", ignoreCase = true) || it.contains("REPLACE_WITH", ignoreCase = true) }

        check(placeholders.isEmpty()) {
            "GOOGLE_PLAY_COMPLIANCE_PLACEHOLDER_ONLY values remain for $appName: $placeholders"
        }
        if (accountsEnabled) {
            check(webAccountDeletionUrl.startsWith("https://") && !webAccountDeletionUrl.contains("example.com")) {
                "Account creation is enabled, but the required public web account deletion URL is not production-ready."
            }
        }
    }
}

@Composable
fun PlayCompliancePlaceholderPanel(modifier: Modifier = Modifier) {
    val uriHandler = LocalUriHandler.current

    Column(
        modifier = modifier.fillMaxWidth(),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Text(
            text = "Google Play compliance placeholders",
            style = MaterialTheme.typography.titleMedium
        )
        Text(
            text = "PLACEHOLDER_ONLY: these controls are intentionally visible/wired so future production setup is not forgotten. Replace every example.com / REPLACE_WITH value before Play Console submission.",
            style = MaterialTheme.typography.bodySmall
        )

        Button(onClick = { uriHandler.openUri(PlayCompliancePlaceholders.privacyPolicyUrl) }) {
            Text("Open Privacy Policy URL placeholder")
        }
        Button(onClick = { uriHandler.openUri(PlayCompliancePlaceholders.termsOfUseUrl) }) {
            Text("Open Terms/EULA URL placeholder")
        }
        Button(onClick = { uriHandler.openUri(PlayCompliancePlaceholders.supportUrl) }) {
            Text("Open App Support URL placeholder")
        }
        Button(onClick = { uriHandler.openUri(PlayCompliancePlaceholders.webAccountDeletionUrl) }) {
            Text("Open Web Account Deletion URL placeholder")
        }

        Divider(modifier = Modifier.padding(vertical = 8.dp))

        Text("Backend routes reserved:")
        Text("• ${PlayCompliancePlaceholders.apiAccountDeletionRoute}")
        Text("• ${PlayCompliancePlaceholders.apiReportContentRoute}")
        Text("• ${PlayCompliancePlaceholders.apiBlockUserRoute}")
        Text("• ${PlayCompliancePlaceholders.googlePlayBillingRtdnWebhookRoute}")
        Text("Reviewer seed account placeholder: ${PlayCompliancePlaceholders.reviewerEmail}")
    }
}
