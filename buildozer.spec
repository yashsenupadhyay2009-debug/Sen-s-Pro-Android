


[app]

title = Sen's Pro
package.name = senspro
package.domain = com.yashsenupadhyay

source.dir = .
source.include_exts = py,png,jpg,kv,atlas

version = 1.0

requirements = python3,kivy,pyjnius

icon.filename = %(source.dir)s/icon.png

orientation = portrait
fullscreen = 0

android.api = 35
android.build_tools_version = 35.0.0
android.minapi = 29
android.archs = arm64-v8a
android.private_storage = True
android.accept_sdk_license = True

[buildozer]

log_level = 2
warn_on_root = 1
