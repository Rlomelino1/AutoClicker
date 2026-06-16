"""
py2app build script for AutoClicker.

Build a standalone, menu-bar-only .app:
    pip install py2app rumps pynput
    python setup.py py2app

Output:
    dist/AutoClicker.app

Fast iteration during development (alias mode — not distributable):
    python setup.py py2app -A
"""

from setuptools import setup

APP = ['autoclicker_menubar.py']
DATA_FILES = []
OPTIONS = {
    'argv_emulation': False,          # not needed for a menu-bar app; avoids Carbon issues
    'packages': ['rumps', 'pynput'],  # bundle these and their dependencies
    'plist': {
        'CFBundleName': 'AutoClicker',
        'CFBundleDisplayName': 'AutoClicker',
        'CFBundleIdentifier': 'com.rafael.autoclicker',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'LSUIElement': True,          # menu-bar only: no Dock icon, no app-switcher entry
    },
    # 'iconfile': 'icon.icns',        # uncomment and supply an .icns to set a custom icon
}

setup(
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
