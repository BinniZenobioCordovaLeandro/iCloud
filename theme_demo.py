#!/usr/bin/env python3
"""
Theme Switching Demo Script
Demonstrates dynamic theme switching functionality
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from drive2icloud.ui.theme import default_theme, ThemeMode

def demo_theme_switching():
    """Demonstrate theme switching functionality"""
    print("🎨 Drive2iCloud Theme Switching Demo")
    print("=" * 40)

    print(f"📱 System detected theme: {default_theme.mode.value}")
    print(f"🎯 Current theme mode: {default_theme.mode.value}")
    print(f"🌙 Is dark theme: {default_theme.is_dark}")
    print(f"☀️  Is light theme: {default_theme.is_light}")
    print()

    # Show some key colors
    print("🎨 Current Theme Colors:")
    print(f"   Primary Background: {default_theme.get_color('primary_bg')}")
    print(f"   Primary Text: {default_theme.get_color('primary_text')}")
    print(f"   Button Primary: {default_theme.get_color('button_primary')}")
    print()

    # Demonstrate theme switching
    print("🔄 Switching theme...")
    default_theme.switch_theme()

    print(f"🎯 New theme mode: {default_theme.mode.value}")
    print(f"🌙 Is dark theme: {default_theme.is_dark}")
    print(f"☀️  Is light theme: {default_theme.is_light}")
    print()

    print("🎨 New Theme Colors:")
    print(f"   Primary Background: {default_theme.get_color('primary_bg')}")
    print(f"   Primary Text: {default_theme.get_color('primary_text')}")
    print(f"   Button Primary: {default_theme.get_color('button_primary')}")
    print()

    # Test manual theme setting
    print("🎛️  Testing manual theme control...")
    default_theme.set_theme_mode(ThemeMode.DARK)
    print(f"   Set to DARK: {default_theme.mode.value}")

    default_theme.set_theme_mode(ThemeMode.LIGHT)
    print(f"   Set to LIGHT: {default_theme.mode.value}")
    print()

    print("✅ Theme switching demo completed successfully!")
    print("💡 In the actual app, use View → Toggle Theme or Cmd+T/Ctrl+T")

def main():
    """Main entry point for theme demo"""
    demo_theme_switching()

if __name__ == "__main__":
    main()
