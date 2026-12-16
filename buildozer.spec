[app]
title = Mic to BT Speaker
package.name = mictobt
package.domain = org.warnet.mictobt
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3,kivy,pyjnius
orientation = portrait
fullscreen = 0
android.permissions = RECORD_AUDIO,BLUETOOTH,BLUETOOTH_ADMIN,BLUETOOTH_CONNECT,BLUETOOTH_SCAN,MODIFY_AUDIO_SETTINGS,FOREGROUND_SERVICE
android.api = 33
android.minapi = 24
android.ndk = 25b
android.sdk = 33
android.gradle_dependencies =
android.enable_androidx = True
p4a.branch = master
# Biar gak ke-build 2x
android.archs = arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1
