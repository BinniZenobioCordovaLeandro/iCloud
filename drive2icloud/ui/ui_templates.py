#!/usr/bin/env python3
"""
Templates for the UI - layout structures
"""

import toga
from toga.style import Pack
from toga.style.pack import COLUMN
from .ui_organisms import MainForm
from .theme import default_theme


class MainTemplate:
    """Template: Main application template"""
    def __init__(self, app):
        self.app = app
        self.form = MainForm(app)
        self.main_window = toga.MainWindow(title=self.app.formal_name)
        self.main_window.content = self.form.main_box
        self.main_window.show()

    def refresh_theme(self):
        """Refresh all theme colors in the application"""
        self.form.refresh_theme()
        # Force UI refresh
        self.main_window.content.refresh()
