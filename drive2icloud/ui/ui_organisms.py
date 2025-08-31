#!/usr/bin/env python3
"""
Organisms for the UI - lar        # Key features checklist
        self.features_label = toga.MultilineTextInput(
            value="✓ Preserves original creation dates for accurate Memories\n"
            "✓ Maintains GPS locations for location-based features\n"
            "✓ Keeps camera metadata and device information\n"
            "✓ Converts to iCloud-optimized HEIC/MOV formats\n"
            "✓ Optional IMG_XXXX renaming for seamless integration",
            style=Pack(
                max_width=500,
                margin=(0, 0, 20, 0),
                font_size=12,
                color=default_theme.get_color('secondary_text')
            ),
            readonly=True
        )combinations
"""

import toga
import os
from toga.style import Pack
from toga.style.pack import COLUMN
from .ui_molecules import DirectorySelector, Image, OptionsPanel, ProgressPanel, TextDisplay
from .theme import default_theme


class MainForm:
    """Organism: Main form combining all UI components"""
    def __init__(self, app):
        self.app = app
        self.main_box = toga.Box(style=Pack(
            direction=COLUMN,
            margin=10,
            background_color=default_theme.get_color('primary_bg')
        ))

        # Logo
        logo_path = os.path.join(os.path.dirname(__file__), '..', '..', 'resources', 'icons', 'icon.svg')
        self.logo = Image(logo_path)
        if self.logo.view:
            self.main_box.add(self.logo.view)

        # Title
        self.title_label = toga.Label(
            "Drive to iCloud",
            style=Pack(
                margin=(0, 0, 20, 0),
                font_size=18,
                font_weight='bold',
                color=default_theme.get_color('primary_text')
            )
        )
        self.main_box.add(self.title_label)

        self.description_label = TextDisplay(
            text="Protect your precious memories: Seamlessly migrate Google Photos to iCloud while safeguarding every creation date, location, and cherished moment for flawless Memories integration.",
            font_size=14,
            margin=(0, 0, 20, 0)
        )
        self.main_box.add(self.description_label.view)

        # Key features checklist
        self.features_label = TextDisplay(
            text="✓ Preserves original creation dates for accurate Memories\n"
            "✓ Maintains GPS locations for location-based features\n"
            "✓ Keeps camera metadata and device information\n"
            "✓ Converts to iCloud-optimized HEIC/MOV formats\n"
            "✓ Optional IMG_XXXX renaming for seamless integration",
            font_size=12,
            margin=(0, 0, 20, 0)
        )
        self.main_box.add(self.features_label.view)

        # Directory selectors
        self.input_selector = DirectorySelector(
            "Input Directory:",
            "Select input directory...",
            self.select_input_dir
        )
        self.main_box.add(self.input_selector.box)

        self.output_selector = DirectorySelector(
            "Output Directory:",
            "Select output directory (optional)...",
            self.select_output_dir
        )
        self.main_box.add(self.output_selector.box)

        # Options panel
        self.options_panel = OptionsPanel()
        self.main_box.add(self.options_panel.box)

        # Progress panel
        self.progress_panel = ProgressPanel()
        self.main_box.add(self.progress_panel.box)

        # Process button
        self.process_button = toga.Button(
            "Start Processing",
            on_press=self.start_processing,
            style=Pack(
                margin=(20, 0),
                height=40,
                background_color=default_theme.get_color('button_primary'),
                color=default_theme.get_color('primary_text')
            )
        )
        self.main_box.add(self.process_button)

        # Store style references for theme updates
        self._styles = {
            'main_box': self.main_box.style,
            'title_label': self.title_label.style,
            'description_label': self.description_label.view.style,
            'features_label': self.features_label.view.style,
            'process_button': self.process_button.style
        }

    def refresh_theme(self):
        """Refresh component styles with current theme"""
        self._styles['main_box'].background_color = default_theme.get_color('primary_bg')
        self._styles['title_label'].color = default_theme.get_color('primary_text')
        self._styles['description_label'].color = default_theme.get_color('secondary_text')
        self._styles['features_label'].color = default_theme.get_color('secondary_text')
        self._styles['process_button'].background_color = default_theme.get_color('button_primary')
        self._styles['process_button'].color = default_theme.get_color('primary_text')

        # Refresh child components
        self.input_selector.refresh_theme()
        self.output_selector.refresh_theme()
        self.options_panel.refresh_theme()
        self.progress_panel.refresh_theme()

    async def select_input_dir(self, widget):
        try:
            dialog = await self.app.dialog(toga.SelectFolderDialog("Select Input Directory"))
            if dialog:
                self.input_selector.value = str(dialog)
        except Exception as e:
            self.progress_panel.set_status(f"Error selecting input directory: {e}")

    async def select_output_dir(self, widget):
        try:
            dialog = await self.app.dialog(toga.SelectFolderDialog("Select Output Directory"))
            if dialog:
                self.output_selector.value = str(dialog)
        except Exception as e:
            self.progress_panel.set_status(f"Error selecting output directory: {e}")

    async def start_processing(self, widget):
        # Validate inputs
        input_dir = self.input_selector.value.strip()
        if not input_dir:
            self.progress_panel.set_status("Please select an input directory.")
            return

        import os
        if not os.path.isdir(input_dir):
            self.progress_panel.set_status("Invalid input directory.")
            return

        output_dir = self.output_selector.value.strip() if self.output_selector.value else None

        # Get options
        should_rename = self.options_panel.rename_files
        flat_output = self.options_panel.flatten_structure
        file_types = self.options_panel.file_types

        # Disable button and show progress
        self.process_button.enabled = False
        self.progress_panel.set_status("Processing files...")
        self.progress_panel.set_progress(0)

        try:
            # Run processing in background to keep UI responsive
            await self.process_files(input_dir, output_dir, should_rename, flat_output, file_types)

            self.progress_panel.set_status("Processing completed successfully!")
            self.progress_panel.set_progress(100)

        except Exception as e:
            self.progress_panel.set_status(f"Error during processing: {e}")
            self.progress_panel.set_progress(0)

        finally:
            self.process_button.enabled = True

    async def process_files(self, input_dir, output_dir, should_rename, flat_output, file_types):
        # Import here to avoid circular imports
        import asyncio
        from ..set_metadata_google import process_directory

        # Get the event loop
        loop = asyncio.get_event_loop()

        # Define progress callback
        def progress_callback(progress):
            loop.call_soon_threadsafe(self.progress_panel.set_progress, int(progress * 100))

        # Run the processing function
        # Since process_directory is synchronous, we need to run it in a thread
        await loop.run_in_executor(None, process_directory, input_dir, output_dir, should_rename, flat_output, file_types, progress_callback)
