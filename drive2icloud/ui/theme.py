#!/usr/bin/env python3
"""
Theme definitions for the Drive2iCloud application
Provides color palettes for dark and light themes
"""

import subprocess
import sys
from enum import Enum


class ThemeMode(Enum):
    """Theme modes available"""
    LIGHT = "light"
    DARK = "dark"


class ThemeColors:
    """Color definitions for theming"""

    # Light theme colors
    LIGHT = {
        # Background colors
        'primary_bg': '#FFFFFF',
        'secondary_bg': '#F8F9FA',
        'tertiary_bg': '#E9ECEF',

        # Text colors
        'primary_text': '#212529',
        'secondary_text': '#6C757D',
        'muted_text': '#ADB5BD',

        # Accent colors
        'primary_accent': '#007BFF',
        'secondary_accent': '#6C757D',
        'success_accent': '#28A745',
        'warning_accent': '#FFC107',
        'danger_accent': '#DC3545',

        # Border colors
        'border_light': '#DEE2E6',
        'border_medium': '#CED4DA',
        'border_dark': '#ADB5BD',

        # Button colors
        'button_primary': '#007BFF',
        'button_primary_hover': '#0056B3',
        'button_secondary': '#6C757D',
        'button_secondary_hover': '#545B62',

        # Progress bar
        'progress_bg': '#E9ECEF',
        'progress_fill': '#007BFF',

        # Input field
        'input_bg': '#FFFFFF',
        'input_border': '#CED4DA',
        'input_border_focus': '#007BFF',
    }

    # Dark theme colors
    DARK = {
        # Background colors
        'primary_bg': '#212529',
        'secondary_bg': '#343A40',
        'tertiary_bg': '#495057',

        # Text colors
        'primary_text': '#FFFFFF',
        'secondary_text': '#ADB5BD',
        'muted_text': '#6C757D',

        # Accent colors
        'primary_accent': '#0D6EFD',
        'secondary_accent': '#6C757D',
        'success_accent': '#198754',
        'warning_accent': '#FFC107',
        'danger_accent': '#DC3545',

        # Border colors
        'border_light': '#495057',
        'border_medium': '#6C757D',
        'border_dark': '#ADB5BD',

        # Button colors
        'button_primary': '#0D6EFD',
        'button_primary_hover': '#0B5ED7',
        'button_secondary': '#6C757D',
        'button_secondary_hover': '#5C636A',

        # Progress bar
        'progress_bg': '#495057',
        'progress_fill': '#0D6EFD',

        # Input field
        'input_bg': '#343A40',
        'input_border': '#6C757D',
        'input_border_focus': '#0D6EFD',
    }


def detect_system_theme() -> ThemeMode:
    """
    Detect the system's theme preference (light or dark mode).

    Returns:
        ThemeMode: LIGHT or DARK based on system preference
    """
    try:
        # Check macOS system appearance
        if sys.platform == "darwin":
            result = subprocess.run(
                ["defaults", "read", "-g", "AppleInterfaceStyle"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0 and result.stdout.strip() == "Dark":
                return ThemeMode.DARK

        # Check Linux desktop environments
        elif sys.platform.startswith("linux"):
            # Try GNOME
            try:
                result = subprocess.run(
                    ["gsettings", "get", "org.gnome.desktop.interface", "gtk-theme"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0:
                    theme_name = result.stdout.strip().strip("'\"")
                    if "dark" in theme_name.lower():
                        return ThemeMode.DARK
            except (subprocess.SubprocessError, FileNotFoundError):
                pass

            # Try KDE
            try:
                result = subprocess.run(
                    ["kreadconfig5", "--group", "General", "--key", "ColorScheme"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0:
                    if "dark" in result.stdout.lower():
                        return ThemeMode.DARK
            except (subprocess.SubprocessError, FileNotFoundError):
                pass

        # Check Windows
        elif sys.platform == "win32":
            try:
                import winreg
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
                )
                value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
                if value == 0:  # 0 means dark theme
                    return ThemeMode.DARK
            except (ImportError, OSError):
                pass

    except (subprocess.SubprocessError, subprocess.TimeoutExpired):
        pass

    # Default to light theme if detection fails
    return ThemeMode.LIGHT


class Theme:
    """Theme manager for the application"""

    def __init__(self, mode: ThemeMode = ThemeMode.LIGHT):
        self.mode = mode
        self.colors = ThemeColors.LIGHT if mode == ThemeMode.LIGHT else ThemeColors.DARK

    def get_color(self, color_name: str) -> str:
        """Get a color value by name"""
        return self.colors.get(color_name, '#000000')

    def set_theme_mode(self, mode: ThemeMode):
        """Set the theme mode explicitly (overrides system preference)"""
        self.mode = mode
        self.colors = ThemeColors.LIGHT if mode == ThemeMode.LIGHT else ThemeColors.DARK

    def reset_to_system_theme(self):
        """Reset to system theme preference"""
        system_mode = detect_system_theme()
        self.set_theme_mode(system_mode)

    @property
    def is_light(self) -> bool:
        """Check if current theme is light"""
        return self.mode == ThemeMode.LIGHT

    @property
    def is_dark(self) -> bool:
        """Check if current theme is dark"""
        return self.mode == ThemeMode.DARK

    def switch_theme(self):
        """Switch between light and dark themes"""
        if self.mode == ThemeMode.LIGHT:
            self.mode = ThemeMode.DARK
            self.colors = ThemeColors.DARK
        else:
            self.mode = ThemeMode.LIGHT
            self.colors = ThemeColors.LIGHT

        # Notify all registered components of theme change
        self._notify_theme_change()

    def _notify_theme_change(self):
        """Notify all registered components of theme change"""
        # This will be called when theme changes
        # Components should implement their own refresh_theme methods
        pass

    def refresh_component_styles(self, component):
        """Refresh the styles of a specific component with current theme"""
        if hasattr(component, 'refresh_theme'):
            component.refresh_theme()


# Default theme instance - automatically detects system theme
system_theme_mode = detect_system_theme()
default_theme = Theme(system_theme_mode)