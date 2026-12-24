[app]
title = Hollys Snowy Adventure
package.name = hollyadventure
package.domain = org.hollyadventure
source.dir = .
source.include_exts = py,png
source.exclude_dirs = .game-build-venv,build,dist,bin,.buildozer,__pycache__
source.exclude_patterns = game.py,test_game.py,test_android_game.py
version.regex = __version__ = ['"]([^'"]+)['"]
version.filename = %(source.dir)s/version.py
requirements = python3,kivy==2.3.1
orientation = landscape
fullscreen = 1
icon.filename = %(source.dir)s/icon.png
android.archs = arm64-v8a, armeabi-v7a

[buildozer]
log_level = 2
warn_on_root = 1
