#!/usr/bin/env python3
"""
GUI for Google Photos metadata migration tool using Toga
Supports macOS, Windows, Linux, Android, and iOS
Follows atomic design methodology with atoms, molecules, organisms, templates, and pages
"""

import toga
import os
from .ui.ui_templates import MainTemplate


class MetadataMigrationApp(toga.App):
    def __init__(self):
        icon_path = os.path.join(os.path.dirname(__file__), '..', 'resources', 'icons', 'icon.png')
        super().__init__("drive2icloud", icon=icon_path)

    def startup(self):
        # Use the main template which follows atomic design
        self.template = MainTemplate(self)
        # Set the main window for Toga
        self.main_window = self.template.main_window

        # Add theme toggle command to menu
        self.commands.add(
            toga.Command(
                self.toggle_theme,
                "Toggle Theme",
                shortcut=toga.Key.MOD_1 + "t",
                group=toga.Group.VIEW,
            )
        )

    def toggle_theme(self, widget=None):
        """Toggle between light and dark themes"""
        from .ui.theme import default_theme
        default_theme.switch_theme()
        self.template.refresh_theme()


def main():
    """Main entry point for the application"""
    app = MetadataMigrationApp()
    return app

if __name__ == "__main__":
    app = main()
    app.main_loop()
