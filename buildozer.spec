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
android.api = 34
android.minapi = 24
# JANGAN ISI android.sdk & android.ndk, biar Buildozer download sendiri
android.enable_androidx = True
android.archs = arm64-v8a
p4a.branch = master
p4a.fork = kivy

[buildozer]
log_level = 2
warn_on_root = 1
