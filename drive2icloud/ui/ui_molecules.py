#!/usr/bin/env python3
"""
Molecules for the UI - reusable component combinations
"""

import toga
import os
from toga.style import Pack
from toga.style.pack import ROW, COLUMN, CENTER
from .theme import default_theme


class DirectorySelector:
    """Molecule: Directory selection component (Label + TextInput + Button)"""
    def __init__(self, label_text, placeholder, on_browse_callback):
        self.box = toga.Box(style=Pack(direction=ROW, margin=(5, 0)))
        self.label = toga.Label(
            label_text,
            style=Pack(
                width=120,
                color=default_theme.get_color('primary_text')
            )
        )
        self.path_input = toga.TextInput(
            placeholder=placeholder,
            style=Pack(
                flex=1,
                background_color=default_theme.get_color('input_bg'),
                color=default_theme.get_color('primary_text')
            ),
            readonly=True
        )
        self.browse_button = toga.Button(
            "Browse",
            on_press=on_browse_callback,
            style=Pack(
                background_color=default_theme.get_color('button_primary'),
                color=default_theme.get_color('primary_text')
            )
        )
        self.box.add(self.label)
        self.box.add(self.path_input)
        self.box.add(self.browse_button)

        # Store style references for theme updates
        self._styles = {
            'box': self.box.style,
            'label': self.label.style,
            'input': self.path_input.style,
            'button': self.browse_button.style
        }

    def refresh_theme(self):
        """Refresh component styles with current theme"""
        self._styles['box'].background_color = default_theme.get_color('secondary_bg')
        self._styles['label'].color = default_theme.get_color('primary_text')
        self._styles['input'].background_color = default_theme.get_color('input_bg')
        self._styles['input'].color = default_theme.get_color('primary_text')
        self._styles['button'].background_color = default_theme.get_color('button_primary')
        self._styles['button'].color = default_theme.get_color('primary_text')

    @property
    def value(self):
        return self.path_input.value

    @value.setter
    def value(self, val):
        self.path_input.value = val


class OptionsPanel:
    """Molecule: Options panel with checkboxes and selection"""
    def __init__(self):
        self.box = toga.Box(style=Pack(
            direction=COLUMN,
            margin=(20, 0, 10, 0),
            background_color=default_theme.get_color('primary_bg')
        ))
        self.rename_checkbox = toga.Switch(
            "Rename files to IMG_XXXX format",
            value=True,
            style=Pack(color=default_theme.get_color('primary_text'))
        )
        self.flatten_checkbox = toga.Switch(
            "Flatten directory structure",
            value=False,
            style=Pack(color=default_theme.get_color('primary_text'))
        )
        file_types_box = toga.Box(style=Pack(direction=ROW, margin=(10, 0)))
        file_types_label = toga.Label(
            "Process:",
            style=Pack(
                width=60,
                color=default_theme.get_color('primary_text')
            )
        )
        self.file_types_selection = toga.Selection(
            items=['All', 'Images', 'Videos'],
            value='All',
            style=Pack(
                flex=1,
                color=default_theme.get_color('primary_text')
            )
        )
        file_types_box.add(file_types_label)
        file_types_box.add(self.file_types_selection)
        self.box.add(self.rename_checkbox)
        self.box.add(self.flatten_checkbox)
        self.box.add(file_types_box)

        # Store style references for theme updates
        self._styles = {
            'box': self.box.style,
            'rename_checkbox': self.rename_checkbox.style,
            'flatten_checkbox': self.flatten_checkbox.style,
            'file_types_label': file_types_label.style,
            'file_types_selection': self.file_types_selection.style
        }

    def refresh_theme(self):
        """Refresh component styles with current theme"""
        self._styles['box'].background_color = default_theme.get_color('primary_bg')
        self._styles['rename_checkbox'].color = default_theme.get_color('primary_text')
        self._styles['flatten_checkbox'].color = default_theme.get_color('primary_text')
        self._styles['file_types_label'].color = default_theme.get_color('primary_text')
        self._styles['file_types_selection'].color = default_theme.get_color('primary_text')

    @property
    def rename_files(self):
        return self.rename_checkbox.value

    @property
    def flatten_structure(self):
        return self.flatten_checkbox.value

    @property
    def file_types(self):
        file_types_map = {'All': 'all', 'Images': 'images', 'Videos': 'videos'}
        return file_types_map[self.file_types_selection.value]


class ProgressPanel:
    """Molecule: Progress and status display"""
    def __init__(self):
        self.box = toga.Box(style=Pack(
            direction=COLUMN,
            flex=1,
            background_color=default_theme.get_color('primary_bg')
        ))
        self.status_label = toga.Label(
            "",
            style=Pack(
                margin=(10, 0),
                color=default_theme.get_color('primary_text')
            )
        )
        self.progress_bar = toga.ProgressBar(
            max=100,
            value=0,
            style=Pack(
                flex=1,
                margin=(5, 0)
            )
        )
        self.box.add(self.status_label)
        self.box.add(self.progress_bar)

        # Store style references for theme updates
        self._styles = {
            'box': self.box.style,
            'status_label': self.status_label.style,
            'progress_bar': self.progress_bar.style
        }

    def refresh_theme(self):
        """Refresh component styles with current theme"""
        self._styles['box'].background_color = default_theme.get_color('primary_bg')
        self._styles['status_label'].color = default_theme.get_color('primary_text')

    def set_status(self, text):
        self.status_label.text = text

    def set_progress(self, value):
        self.progress_bar.value = value

class Image:
    """Molecule: Image component"""
    def __init__(self, image_path):
        if os.path.exists(image_path):
            self.image = toga.Image(image_path)
            self.view = toga.ImageView(
                self.image,
                style=Pack(width=50, height=50, align_items=CENTER, margin=(0, 0, 10, 0))
            )
        else:
            self.view = toga.Label(f"Logo not found: {image_path}", style=Pack(align_items=CENTER, margin=(0, 0, 10, 0)))


class TextDisplay:
    """Molecule: Multiline text display component that looks like a label"""
    def __init__(self, text, font_size=14, margin=(0, 0, 20, 0)):
        self.view = toga.MultilineTextInput(
            value=text,
            style=Pack(
                margin=margin,
                font_size=font_size,
                color=default_theme.get_color('secondary_text'),
            ),
            readonly=True
        )
        # Try to make it look more like a label by removing visual styling
        try:
            # Some platforms support these properties
            if hasattr(self.view.style, 'border_width'):
                self.view.style.border_width = 0
            # Try to remove background if possible
            if hasattr(self.view.style, 'background_color'):
                self.view.style.background_color = None
        except:
            pass
