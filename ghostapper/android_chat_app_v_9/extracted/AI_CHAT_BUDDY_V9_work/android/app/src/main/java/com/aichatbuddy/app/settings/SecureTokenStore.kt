package com.aichatbuddy.app.settings
import android.content.Context
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey
class SecureTokenStore(context:Context){
 private val master=MasterKey.Builder(context).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build()
 private val prefs=EncryptedSharedPreferences.create(context,"secure_auth",master,EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM)
 fun saveToken(t:String)=prefs.edit().putString("auth_token",t).apply()
 fun token():String?=prefs.getString("auth_token",null)
 fun clear()=prefs.edit().clear().apply()
}
