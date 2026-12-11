[app]
title = FiberHomeFlasher
package.name = fiberhomeflasher
package.domain = net.daffiya
source.dir = .
source.include_exts = py,txt
version = 7.0
requirements = python3,kivy,requests,urllib3,certifi,charset-normalizer,idna,openssl,sqlite3
orientation = portrait
android.permissions = INTERNET,ACCESS_NETWORK_STATE,ACCESS_WIFI_STATE
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
p4a.branch = develop
[buildozer]
log_level = 2
