[app]
title = LicenseScanner
package.name = licensescanner
package.domain = org.example

source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,ttf

version = 0.1

requirements = python3,kivy==2.2.1,plyer,pyjnius,pillow,openpyxl

android.permissions = CAMERA, READ_EXTERNAL_STORAGE, WRITE_EXTERNAL_STORAGE

android.enable_androidx = True
android.gradle_dependencies = com.google.mlkit:text-recognition:16.0.0, com.google.android.gms:play-services-mlkit-text-recognition:19.0.0

orientation = portrait

fullscreen = 1

[buildozer]
log_level = 2
