# Ads Setup
Configure AdMob app ID in Android manifest/build config and ad unit ID in app configuration. Without IDs, UI reports NOT_CONFIGURED and must not fake loaded ads.


## V6 Android config

Android reads these from Gradle properties or environment variables:

```bash
AI_CHAT_BUDDY_ADMOB_APP_ID=ca-app-pub-xxxxxxxxxxxxxxxx~yyyyyyyyyyyy
AI_CHAT_BUDDY_ADMOB_BANNER_AD_UNIT_ID=ca-app-pub-xxxxxxxxxxxxxxxx/yyyyyyyyyyyy
```

If no production AdMob app ID is provided, the Gradle default uses Google's official sample app ID only to avoid SDK startup crashes during developer builds. The banner ad unit ID remains `NOT_CONFIGURED`, so the app does not pretend production ads are loaded.
