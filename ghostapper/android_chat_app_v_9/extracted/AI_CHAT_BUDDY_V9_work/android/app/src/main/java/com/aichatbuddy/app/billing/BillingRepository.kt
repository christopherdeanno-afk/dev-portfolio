package com.aichatbuddy.app.billing

import android.app.Activity
import android.content.Context
import com.android.billingclient.api.*
import com.aichatbuddy.app.network.BackendApi
import com.aichatbuddy.app.network.BillingVerifyRequest
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.launch

data class EntitlementState(
    val tier: String = "none",
    val adsEnabled: Boolean = true,
    val status: String = "NOT_CONFIGURED",
    val message: String = "Play Console products are not configured.",
    val productsLoaded: Boolean = false
)

class BillingRepository(
    private val context: Context,
    private val api: BackendApi
) : PurchasesUpdatedListener {
    val entitlement = MutableStateFlow(EntitlementState())
    private val scope = CoroutineScope(Dispatchers.IO)
    private val productsById = mutableMapOf<String, ProductDetails>()

    val subscriptionIds = listOf("ai_chat_buddy_monthly_ads", "ai_chat_buddy_monthly_no_ads")
    val inAppIds = listOf("tip_jar_5", "tip_jar_10")

    private val client = BillingClient.newBuilder(context)
        .setListener(this)
        .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build())
        .build()

    fun connect() {
        if (client.isReady) return
        client.startConnection(object : BillingClientStateListener {
            override fun onBillingSetupFinished(result: BillingResult) {
                if (result.responseCode == BillingClient.BillingResponseCode.OK) {
                    entitlement.value = entitlement.value.copy(status = "NOT_CONFIGURED", message = "Billing connected. Querying Play products.")
                    queryProducts()
                    queryExistingPurchases()
                } else {
                    entitlement.value = entitlement.value.copy(status = "FAILED_SELF_TEST", message = "Billing setup failed: ${result.debugMessage}")
                }
            }
            override fun onBillingServiceDisconnected() {
                entitlement.value = entitlement.value.copy(status = "WARNING", message = "Billing service disconnected. Retry connect().")
            }
        })
    }

    private fun queryProducts() {
        val subProducts = subscriptionIds.map {
            QueryProductDetailsParams.Product.newBuilder().setProductId(it).setProductType(BillingClient.ProductType.SUBS).build()
        }
        val inAppProducts = inAppIds.map {
            QueryProductDetailsParams.Product.newBuilder().setProductId(it).setProductType(BillingClient.ProductType.INAPP).build()
        }
        client.queryProductDetailsAsync(QueryProductDetailsParams.newBuilder().setProductList(subProducts).build()) { result, details ->
            if (result.responseCode == BillingClient.BillingResponseCode.OK) {
                details.productDetailsList.forEach { productsById[it.productId] = it }
                entitlement.value = entitlement.value.copy(
                    productsLoaded = productsById.isNotEmpty(),
                    status = if (productsById.isEmpty()) "NOT_CONFIGURED" else "ACTIVE",
                    message = if (productsById.isEmpty()) "No subscription ProductDetails returned. Configure Play Console products." else "Subscription ProductDetails loaded."
                )
            } else {
                entitlement.value = entitlement.value.copy(status = "FAILED_SELF_TEST", message = "Subscription ProductDetails failed: ${result.debugMessage}")
            }
        }
        client.queryProductDetailsAsync(QueryProductDetailsParams.newBuilder().setProductList(inAppProducts).build()) { result, details ->
            if (result.responseCode == BillingClient.BillingResponseCode.OK) {
                details.productDetailsList.forEach { productsById[it.productId] = it }
            }
        }
    }

    fun launchPurchase(activity: Activity, productId: String) {
        val details = productsById[productId]
        if (details == null) {
            entitlement.value = entitlement.value.copy(
                status = "NOT_CONFIGURED",
                message = "Cannot launch purchase. ProductDetails missing for $productId. Configure Play Console and test account."
            )
            return
        }
        val builder = BillingFlowParams.ProductDetailsParams.newBuilder().setProductDetails(details)
        val offerToken = details.subscriptionOfferDetails?.firstOrNull()?.offerToken
        if (details.productType == BillingClient.ProductType.SUBS && offerToken != null) {
            builder.setOfferToken(offerToken)
        }
        val params = BillingFlowParams.newBuilder().setProductDetailsParamsList(listOf(builder.build())).build()
        val result = client.launchBillingFlow(activity, params)
        if (result.responseCode != BillingClient.BillingResponseCode.OK) {
            entitlement.value = entitlement.value.copy(status = "FAILED", message = "launchBillingFlow failed: ${result.debugMessage}")
        }
    }

    override fun onPurchasesUpdated(result: BillingResult, purchases: MutableList<Purchase>?) {
        if (result.responseCode != BillingClient.BillingResponseCode.OK) {
            entitlement.value = entitlement.value.copy(status = "FAILED", message = "Purchase update failed/cancelled: ${result.debugMessage}")
            return
        }
        purchases.orEmpty().forEach { purchase ->
            if (purchase.purchaseState == Purchase.PurchaseState.PURCHASED) {
                entitlement.value = entitlement.value.copy(status = "APPROVAL_REQUIRED", message = "Purchase received. Backend verification required before entitlement.")
                // The secure backend must verify this token before granting entitlement. No fake entitlement here.
            } else {
                entitlement.value = entitlement.value.copy(status = "WARNING", message = "Purchase is pending. Entitlement not granted.")
            }
        }
    }

    private fun queryExistingPurchases() {
        client.queryPurchasesAsync(QueryPurchasesParams.newBuilder().setProductType(BillingClient.ProductType.SUBS).build()) { result, purchases ->
            if (result.responseCode == BillingClient.BillingResponseCode.OK && purchases.isEmpty()) {
                entitlement.value = entitlement.value.copy(message = "No active subscription purchases returned by Google Play.")
            }
        }
    }
}
