# AutoClicker

A lightweight menu-bar auto-clicker for macOS. Toggle left-clicking from the
menu bar or with a global **F6** hotkey, pick a click interval, and optionally
add jitter so the timing isn't perfectly uniform.

## Requirements

- macOS
- A framework build of Python 3 (from [python.org](https://www.python.org/downloads/macos/) or Homebrew — *not* the old system Python)

## Run from source

```bash
git clone https://github.com/<you>/autoclicker.git
cd autoclicker
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python autoclicker_menubar.py
```

## Build a standalone .app

```bash
# in the activated venv
python setup.py py2app        # output: dist/AutoClicker.app
```

For fast iteration while developing, use alias mode (builds in seconds, but the
result references your source files and can't be moved or shared):

```bash
python setup.py py2app -A
open dist/AutoClicker.app
```

## Permissions (required)

The app needs **two** separate permissions, or it will silently do nothing.
Grant both under **System Settings → Privacy & Security**:

| Permission        | What it enables        |
|-------------------|------------------------|
| Accessibility     | Posting the mouse clicks |
| Input Monitoring  | Detecting the F6 hotkey  |

Add `AutoClicker.app` (or your terminal, if running from source) to **both**
lists. Accessibility is only re-checked at launch, so **quit and relaunch** the
app after granting it.

## Controls

- Click the menu-bar icon: Start/Stop, set interval, toggle jitter, quit
- **F6** anywhere: toggle clicking on/off
- Icon shows `▶︎` while clicking, `⏸` when idle

## Troubleshooting

**macOS won't let you grant permission** (the toggle won't stick, or the app
won't accept the grant at all). This is the unsigned-build problem: TCC pins
each permission to the app's code signature, and py2app produces an *unsigned*
bundle, so there's no stable identity to attach the grant to. Reusing the same
bundle ID across rebuilds (e.g. an earlier alias build) also leaves stale,
conflicting records. Quit the app, then run, in order:

```bash
# Clear the quarantine flag and give the app a stable ad-hoc signature
xattr -dr com.apple.quarantine /Applications/AutoClicker.app
codesign --force --deep --sign - /Applications/AutoClicker.app

# Confirm it worked (should report "Signature=adhoc")
codesign -dv --verbose=2 /Applications/AutoClicker.app

# Wipe stale permission records tied to the bundle ID
tccutil reset Accessibility com.rafael.autoclicker
tccutil reset ListenEvent com.rafael.autoclicker   # ListenEvent = Input Monitoring
```

Then remove any existing AutoClicker entries from **Accessibility** and **Input
Monitoring**, re-add `/Applications/AutoClicker.app` to both, toggle on, and
launch the app fresh. Note: every py2app rebuild changes the signature, so
you'll need to re-sign (and likely re-grant) after each build.

**Icon toggles but it isn't clicking.** Input Monitoring is granted but
Accessibility isn't *effective*. Make sure Accessibility is on for the app
(see the signing fix above if the grant won't stick), then quit and relaunch —
Accessibility is only re-checked at startup.

**Crashes silently on launch.** Run the binary directly to see the traceback:

```bash
./dist/AutoClicker.app/Contents/MacOS/AutoClicker
```
