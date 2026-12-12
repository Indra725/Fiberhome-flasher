[app]
title = FiberHomeFlasher
package.name = fiberhomeflasher
package.domain = net.daffiya
source.dir = .
source.include_exts = py,txt,png
version = 7.1
requirements = python3,kivy,requests
orientation = portrait
android.permissions = INTERNET,ACCESS_NETWORK_STATE,ACCESS_WIFI_STATE,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.sdk_path = /home/runner/android-sdk
android.ndk_path = /home/runner/android-sdk/ndk/25.2.9519653
p4a.branch = v2024.01.21
[buildozer]
log_level = 2
