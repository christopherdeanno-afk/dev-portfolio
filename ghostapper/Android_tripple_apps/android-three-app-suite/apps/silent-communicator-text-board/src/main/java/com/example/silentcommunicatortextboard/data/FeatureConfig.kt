package com.example.silentcommunicatortextboard.data

/**
 * Feature configuration for free vs premium behavior.
 *
 * Status: STUB_ONLY / NOT_CONFIGURED for real billing. IS_PREMIUM is hardcoded
 * to false and must NOT be wired to real billing without proper review.
 */
object FeatureConfig {

    // In this scaffold, premium is always off. Billing wiring is ADS_STUB_ONLY / BILLING_STUB_ONLY.
    const val IS_PREMIUM: Boolean = false

    // History size limits for free vs premium usage. These are product decisions,
    // not secrets, and can be adjusted later.
    const val FREE_HISTORY_MAX: Int = 20
    const val PREMIUM_HISTORY_MAX: Int = 200

    val effectiveHistoryMax: Int
        get() = if (IS_PREMIUM) PREMIUM_HISTORY_MAX else FREE_HISTORY_MAX
}
