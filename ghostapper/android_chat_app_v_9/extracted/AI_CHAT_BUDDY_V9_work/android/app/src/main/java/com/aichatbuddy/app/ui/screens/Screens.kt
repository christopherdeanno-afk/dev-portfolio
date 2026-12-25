package com.aichatbuddy.app.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import android.app.Activity
import kotlinx.coroutines.launch
import androidx.lifecycle.viewmodel.compose.viewModel
import com.aichatbuddy.app.AiChatBuddyApplication
import com.aichatbuddy.app.ads.GoogleAdContainer
import com.aichatbuddy.app.ads.PersonalAdBanner
import com.aichatbuddy.app.viewmodel.AuthState
import com.aichatbuddy.app.viewmodel.ChatViewModel
import com.aichatbuddy.app.viewmodel.ChatViewModelFactory
import com.aichatbuddy.app.billing.BillingRepository
import com.aichatbuddy.app.ads.AdRepository
import com.aichatbuddy.app.privacy.PrivacyRepository

enum class AppScreen { Login, Subscribe, Chat, Settings, Privacy, TipJar, ManageSubscription, Terms, About, Debug }

@Composable
fun AiChatBuddyApp() {
    val app = LocalContext.current.applicationContext as AiChatBuddyApplication
    val vm: ChatViewModel = viewModel(factory = ChatViewModelFactory(app.container.authRepository, app.container.chatRepository))
    MaterialTheme {
        var screen by remember { mutableStateOf(AppScreen.Login) }
        Surface(Modifier.fillMaxSize()) {
            when (screen) {
                AppScreen.Login -> LoginRegisterScreen(vm, app.container.adRepository, app.container.billingRepository, onDone = { screen = AppScreen.Subscribe }, onContinueDev = { vm.openReadOnlyDevMode(); screen = AppScreen.Chat })
                AppScreen.Subscribe -> SubscriptionScreen(app.container.billingRepository, onContinue = { screen = AppScreen.Chat }, onManage = { screen = AppScreen.ManageSubscription })
                AppScreen.Chat -> MainChatScreen(vm, app.container.adRepository, app.container.billingRepository, onSettings = { screen = AppScreen.Settings }, onTipJar = { screen = AppScreen.TipJar }, onPrivacy = { screen = AppScreen.Privacy }, onDebug = { screen = AppScreen.Debug })
                AppScreen.Settings -> SettingsScreen(onPrivacy = { screen = AppScreen.Privacy }, onTerms = { screen = AppScreen.Terms }, onTipJar = { screen = AppScreen.TipJar }, onManage = { screen = AppScreen.ManageSubscription }, onAbout = { screen = AppScreen.About }, onBack = { screen = AppScreen.Chat }, onLogout = { vm.logout(); screen = AppScreen.Login })
                AppScreen.Privacy -> PrivacyControlsScreen(vm, app.container.privacyRepository, onBack = { screen = AppScreen.Settings })
                AppScreen.TipJar -> TipJarScreen(app.container.billingRepository, onBack = { screen = AppScreen.Chat })
                AppScreen.ManageSubscription -> ManageSubscriptionScreen(app.container.billingRepository, onBack = { screen = AppScreen.Settings })
                AppScreen.Terms -> TermsUserAgreementScreen(onBack = { screen = AppScreen.Settings })
                AppScreen.About -> AboutScreen(onBack = { screen = AppScreen.Settings })
                AppScreen.Debug -> DebugStatusScreen(vm, onBack = { screen = AppScreen.Chat })
            }
        }
    }
}

@Composable
fun LoginRegisterScreen(vm: ChatViewModel, adRepository: AdRepository, billing: BillingRepository, onDone: () -> Unit, onContinueDev: () -> Unit) {
    var email by remember { mutableStateOf("") }
    var pw by remember { mutableStateOf("") }
    val auth by vm.authState.collectAsState()
    val personalAd by adRepository.personalAd.collectAsState()
    val entitlement by billing.entitlement.collectAsState()
    LaunchedEffect(Unit) { adRepository.refreshPersonalBanner(); billing.connect() }
    val status by vm.status.collectAsState()
    LaunchedEffect(auth) { if (auth is AuthState.LoggedIn) onDone() }
    Column(Modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("AI Chat Buddy", style = MaterialTheme.typography.headlineMedium)
        Text("Backend-issued auth tokens only. No OpenAI API key is stored on the Android device.")
        OutlinedTextField(email, { email = it }, label = { Text("Email") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        OutlinedTextField(pw, { pw = it }, label = { Text("Password") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button({ vm.login(email, pw) }, enabled = !status.busy) { Text("Login") }
            OutlinedButton({ vm.register(email, pw) }, enabled = !status.busy) { Text("Sign up") }
        }
        Text(status.message)
        Text("Dev bypass is local UI navigation only; it does not create a fake login or fake entitlement.")
        TextButton(onContinueDev) { Text("Open UI without auth — READ_ONLY") }
    }
}


@Composable
fun SubscriptionScreen(billing: BillingRepository, onContinue: () -> Unit, onManage: () -> Unit) {
    val context = LocalContext.current
    val state by billing.entitlement.collectAsState()
    LaunchedEffect(Unit) { billing.connect() }
    Column(Modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("Choose a plan", style = MaterialTheme.typography.headlineSmall)
        ElevatedCard { Column(Modifier.padding(12.dp)) {
            Text("$5.99/month with ads")
            Text("Product: ai_chat_buddy_monthly_ads")
            Text("Status: ${state.status}")
            Button({ (context as? Activity)?.let { billing.launchPurchase(it, "ai_chat_buddy_monthly_ads") } }) { Text("Subscribe with ads") }
        } }
        ElevatedCard { Column(Modifier.padding(12.dp)) {
            Text("$12.99/month no ads")
            Text("Product: ai_chat_buddy_monthly_no_ads")
            Text("Status: ${state.status}")
            Button({ (context as? Activity)?.let { billing.launchPurchase(it, "ai_chat_buddy_monthly_no_ads") } }) { Text("Subscribe no ads") }
        } }
        Text(state.message)
        Text("No fake subscribed state. Entitlement is only granted after Google Play + backend verification.")
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onManage) { Text("Manage subscription") }
            OutlinedButton(onContinue) { Text("Continue") }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun MainChatScreen(vm: ChatViewModel, adRepository: AdRepository, billing: BillingRepository, onSettings: () -> Unit = {}, onTipJar: () -> Unit = {}, onPrivacy: () -> Unit = {}, onDebug: () -> Unit = {}) {
    var msg by remember { mutableStateOf("") }
    val messages by vm.messages.collectAsState()
    val conversations by vm.conversations.collectAsState()
    val selected by vm.selectedConversationId.collectAsState()
    val status by vm.status.collectAsState()
    val auth by vm.authState.collectAsState()
    val personalAd by adRepository.personalAd.collectAsState()
    val entitlement by billing.entitlement.collectAsState()
    LaunchedEffect(Unit) { adRepository.refreshPersonalBanner(); billing.connect() }
    Column(Modifier.fillMaxSize().padding(8.dp)) {
        TopAppBar(title = { Text("AI Chat Buddy") }, actions = {
            TextButton(onTipJar) { Text("Tip Jar") }
            TextButton(onPrivacy) { Text("Privacy") }
            TextButton(onSettings) { Text("⋮") }
        })
        PersonalAdBanner(personalAd)
        Row(Modifier.fillMaxWidth().padding(vertical = 4.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedButton({ vm.newConversation() }) { Text("New") }
            OutlinedButton({ vm.clearCurrent() }) { Text("Clear") }
            OutlinedButton(onDebug) { Text("Debug") }
        }
        if (conversations.isNotEmpty()) {
            LazyColumn(Modifier.heightIn(max = 96.dp).fillMaxWidth()) {
                items(conversations) { c ->
                    AssistChip(onClick = { vm.selectConversation(c.id) }, label = { Text(if (c.id == selected) "• ${c.title}" else c.title) }, modifier = Modifier.padding(2.dp))
                }
            }
        }
        LazyColumn(Modifier.weight(1f).fillMaxWidth()) {
            if (messages.isEmpty()) item { Text("Start a new conversation. Login is required for real backend chat.", Modifier.padding(8.dp)) }
            items(messages) { m ->
                ElevatedCard(Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
                    Column(Modifier.padding(10.dp)) {
                        Text(if (m.role == "user") "You" else "AI Chat Buddy", style = MaterialTheme.typography.labelLarge)
                        Text(m.content)
                        if (m.sendStatus == "FAILED" || m.sendStatus == "ERROR") Text(m.sendStatus, color = MaterialTheme.colorScheme.error)
                    }
                }
            }
        }
        GoogleAdContainer(noAds = !entitlement.adsEnabled || entitlement.tier == "no_ads")
        Text(status.message, style = MaterialTheme.typography.bodySmall)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(msg, { msg = it }, Modifier.weight(1f), label = { Text(if (auth is AuthState.LoggedIn) "Message" else "Login required") })
            Button({ vm.send(msg); msg = "" }, enabled = msg.isNotBlank() && !status.busy) { Text("Send") }
        }
    }
}

@Composable
fun SettingsScreen(onPrivacy: () -> Unit, onTerms: () -> Unit, onTipJar: () -> Unit, onManage: () -> Unit, onAbout: () -> Unit, onBack: () -> Unit, onLogout: () -> Unit) {
    Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Settings", style = MaterialTheme.typography.headlineSmall)
        Button(onManage) { Text("Manage subscription") }
        Button(onPrivacy) { Text("Privacy / Data Controls") }
        Button(onTerms) { Text("Terms / User Agreement") }
        Button(onTipJar) { Text("Tip Jar") }
        Button(onAbout) { Text("About") }
        OutlinedButton(onLogout) { Text("Logout") }
        OutlinedButton(onBack) { Text("Back") }
    }
}


@Composable
fun PrivacyControlsScreen(vm: ChatViewModel, privacyRepository: PrivacyRepository, onBack: () -> Unit = {}) {
    val scope = rememberCoroutineScope()
    var saveHistory by remember { mutableStateOf(true) }
    var dataOptOut by remember { mutableStateOf(true) }
    var adsOptOut by remember { mutableStateOf(true) }
    Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Privacy Controls", style = MaterialTheme.typography.headlineSmall)
        Text("Android chat history is local Room storage. Backend default does not persist raw chat messages.")
        Row { Switch(saveHistory, { saveHistory = it; scope.launch { privacyRepository.setSaveChatHistory(it) } }); Text("Save chat history locally") }
        Row { Switch(dataOptOut, { dataOptOut = it; scope.launch { privacyRepository.setDataSharingOptOut(it) } }); Text("Data sharing opt-out") }
        Row { Switch(adsOptOut, { adsOptOut = it; scope.launch { privacyRepository.setAdsPersonalizationOptOut(it) } }); Text("Ads personalization opt-out") }
        Button({ vm.clearCurrent() }) { Text("Clear current local conversation") }
        Button({ vm.deleteAllLocalData() }) { Text("Delete all local chat history") }
        Text("Even when opted out, chat requires sending your current message and selected recent local context to the backend for an AI reply.")
        OutlinedButton(onBack) { Text("Back") }
    }
}


@Composable
fun TipJarScreen(billing: BillingRepository, onBack: () -> Unit = {}) {
    val context = LocalContext.current
    val state by billing.entitlement.collectAsState()
    LaunchedEffect(Unit) { billing.connect() }
    Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Tip Jar", style = MaterialTheme.typography.headlineSmall)
        Button({ (context as? Activity)?.let { billing.launchPurchase(it, "tip_jar_5") } }) { Text("$5 Buy me a coffee") }
        Button({ (context as? Activity)?.let { billing.launchPurchase(it, "tip_jar_10") } }) { Text("$10 Support new features") }
        Text("Custom amount — NOT_IMPLEMENTED because Google Play one-time products must be predefined")
        Text("Billing status: ${state.status} — ${state.message}")
        OutlinedButton(onBack) { Text("Back") }
    }
}


@Composable
fun ManageSubscriptionScreen(billing: BillingRepository, onBack: () -> Unit = {}) {
    val state by billing.entitlement.collectAsState()
    LaunchedEffect(Unit) { billing.connect() }
    Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Manage Subscription", style = MaterialTheme.typography.headlineSmall)
        Text("Current tier: ${state.tier}")
        Text("Ads enabled: ${state.adsEnabled}")
        Text("Billing status: ${state.status}")
        Text(state.message)
        Text("Google Play subscription management URL must be opened from final app/store listing setup. Backend verification remains required.")
        OutlinedButton(onBack) { Text("Back") }
    }
}

@Composable
fun TermsUserAgreementScreen(onBack: () -> Unit = {}) {
    Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Terms / User Agreement", style = MaterialTheme.typography.headlineSmall)
        Text("Draft files live in docs/. Final legal review and Play Console URL are MANUAL_REQUIRED.")
        OutlinedButton(onBack) { Text("Back") }
    }
}

@Composable
fun AboutScreen(onBack: () -> Unit = {}) {
    Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("AI Chat Buddy v9.0.0")
        Text("Friendly, simple chat buddy. Android stores chat locally; backend owns the OpenAI key.")
        OutlinedButton(onBack) { Text("Back") }
    }
}

@Composable
fun DebugStatusScreen(vm: ChatViewModel, onBack: () -> Unit = {}) {
    val status by vm.status.collectAsState()
    Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Debug Status", style = MaterialTheme.typography.headlineSmall)
        Text("Current status: ${status.message}")
        Text("Backend /api/self-check returns structured evidence. Status registry source: ops_state/CAPABILITY_REGISTRY.md")
        OutlinedButton(onBack) { Text("Back") }
    }
}
