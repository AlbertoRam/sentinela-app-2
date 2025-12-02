[app]
# (str) Title of your application
title = Gestion Emergencias

# (str) Package name
package.name = sentinela

# (str) Package domain (needed for android/ios packaging)
package.domain = org.emergencias

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
# IMPORTANTE: Agregamos 'pl' para tu archivo de Prolog
source.include_exts = py,png,jpg,kv,atlas,pl

# (str) Application versioning (method 1)
version = 0.1

# (list) Application requirements
# IMPORTANTE: Sin 'openssl' y con dependencias de requests
requirements = python3,kivy==2.2.1,plyer,kivy-garden.mapview,requests,urllib3,chardet,idna,certifi,sqlite3

# (str) Supported orientation (landscape, portrait or all)
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) Permissions
android.permissions = INTERNET,ACCESS_COARSE_LOCATION,ACCESS_FINE_LOCATION,CALL_PHONE

# (list) The Android archs to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
# Usamos solo arm64-v8a para evitar conflictos en Colab
android.archs = arm64-v8a

# (bool) enables Android auto backup feature (Android API >=23)
android.allow_backup = True

# (str) The format used to package the app for debug mode (apk or aar).
android.debug_artifact = apk

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 1
