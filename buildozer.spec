[app]
title = فكرت
package.name = fikrat
package.domain = org.fikrat.app
source.dir = .
source.include_exts = py,png,jpg,ttf,json,xml
source.exclude_dirs = tests,bin,.buildozer,.git,.github,data,backups,__pycache__
version = 2.0.0
requirements = python3,kivy==2.3.0,arabic-reshaper,python-bidi==0.4.2,pillow,pyjnius,plyer,openssl,sqlite3,requests,urllib3,certifi,charset-normalizer,idna,pycryptodome,ffpyplayer,pydub,websockets
orientation = portrait
android.manifest.intent_filters = intent_filters.xml
fullscreen = 0

icon.filename = %(source.dir)s/assets/icon.png
presplash.filename = %(source.dir)s/assets/icon.png
android.permissions = INTERNET,ACCESS_NETWORK_STATE,WAKE_LOCK,CAMERA,RECORD_AUDIO,MODIFY_AUDIO_SETTINGS,READ_CONTACTS,WRITE_CONTACTS,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES,READ_MEDIA_VIDEO,READ_MEDIA_AUDIO,POST_NOTIFICATIONS,VIBRATE,FOREGROUND_SERVICE,USE_BIOMETRIC,USE_FINGERPRINT,ACCESS_WIFI_STATE,REQUEST_IGNORE_BATTERY_OPTIMIZATIONS
android.api = 33
android.minapi = 23
android.ndk = 25b
android.accept_sdk_license = True
android.archs = arm64-v8a
android.allow_backup = True
p4a.branch = release-2024.01.21

[buildozer]
log_level = 2
warn_on_root = 0
