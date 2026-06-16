#!/usr/bin/env python3
"""
Menu-bar auto-clicker for macOS.

Requirements:
    pip install rumps pynput

Permissions (required, or clicks/hotkey are silently ignored):
    System Settings -> Privacy & Security -> Accessibility   -> add your terminal (or the bundled app)
    System Settings -> Privacy & Security -> Input Monitoring -> add the same, for the F6 hotkey

Run:
    python autoclicker_menubar.py

Controls:
    - Click the menu-bar icon to Start/Stop, change interval, toggle jitter, quit
    - Press F6 anywhere to toggle clicking on/off
    - The icon shows ▶︎ (clicking) or ⏸ (idle)
"""

import threading
import time
import random

import rumps
from pynput.mouse import Controller, Button
from pynput.keyboard import Listener, Key

mouse = Controller()

# Preset intervals (label -> seconds)
PRESETS = {
    "Fast (50 ms)": 0.05,
    "Normal (100 ms)": 0.10,
    "Slow (500 ms)": 0.50,
}
JITTER_SECONDS = 0.02   # ±20 ms when jitter is enabled
TOGGLE_KEY = Key.f6


class AutoClickerApp(rumps.App):
    def __init__(self):
        super().__init__("⏸", quit_button=None)

        self.clicking = False
        self.interval = 0.10
        self.jitter = 0.0

        # Toggle item
        self.toggle_item = rumps.MenuItem("Start clicking", callback=self.toggle)

        # Interval items (keep references so we can manage checkmarks)
        self.interval_items = []
        for label in PRESETS:
            item = rumps.MenuItem(label, callback=self.set_preset)
            self.interval_items.append(item)
        self.custom_item = rumps.MenuItem("Custom…", callback=self.set_custom)
        self.interval_items.append(self.custom_item)
        self.interval_items[1].state = 1  # "Normal" checked by default

        # Jitter item
        self.jitter_item = rumps.MenuItem("Add jitter (±20 ms)", callback=self.toggle_jitter)

        self.menu = [
            self.toggle_item,
            None,
            {"Interval": self.interval_items},
            self.jitter_item,
            None,
            rumps.MenuItem("Quit", callback=self.quit_app),
        ]

        # Background workers
        threading.Thread(target=self._click_loop, daemon=True).start()
        threading.Thread(target=self._hotkey_loop, daemon=True).start()

    # ---- workers -------------------------------------------------------------

    def _click_loop(self):
        while True:
            if self.clicking:
                mouse.click(Button.left)
                delay = self.interval
                if self.jitter:
                    delay += random.uniform(-self.jitter, self.jitter)
                time.sleep(max(0.001, delay))
            else:
                time.sleep(0.02)  # idle poll

    def _hotkey_loop(self):
        def on_press(key):
            if key == TOGGLE_KEY:
                self.clicking = not self.clicking
        with Listener(on_press=on_press) as listener:
            listener.join()

    # ---- UI sync (runs on the main run loop, safe for AppKit updates) --------

    @rumps.timer(0.2)
    def _refresh(self, _):
        self.title = "▶︎" if self.clicking else "⏸"
        self.toggle_item.title = "Stop clicking" if self.clicking else "Start clicking"

    # ---- menu callbacks ------------------------------------------------------

    def toggle(self, _):
        self.clicking = not self.clicking

    def set_preset(self, sender):
        self.interval = PRESETS[sender.title]
        self._check_only(sender)

    def set_custom(self, sender):
        win = rumps.Window(
            title="Custom interval",
            message="Milliseconds between clicks:",
            default_text=str(int(self.interval * 1000)),
            ok="Set",
            cancel="Cancel",
            dimensions=(120, 24),
        )
        response = win.run()
        if response.clicked:
            try:
                ms = float(response.text.strip())
                if ms <= 0:
                    raise ValueError
                self.interval = ms / 1000.0
                self._check_only(sender)
            except ValueError:
                rumps.alert("Please enter a positive number.")

    def toggle_jitter(self, sender):
        sender.state = 0 if sender.state else 1
        self.jitter = JITTER_SECONDS if sender.state else 0.0

    def quit_app(self, _):
        rumps.quit_application()

    # ---- helpers -------------------------------------------------------------

    def _check_only(self, chosen):
        for item in self.interval_items:
            item.state = 1 if item is chosen else 0


if __name__ == "__main__":
    AutoClickerApp().run()
