![Drive2iCloud Migration Tool](resources/images/main.png)

# Drive2iCloud Migration Tool
by Binni Cordova

https://binnicordova.com/

https://www.linkedin.com/in/binni-cordova-a77000175/

A comprehensive tool for migrating Google Photos from Google Drive to iCloud while preserving all important metadata, ensuring your memories and photo organization remain intact.

## 🎯 The Problem

When migrating photos from Google Drive to iCloud, a critical issue arises: **metadata loss**. This affects:

### 📅 **Lost Creation Dates**
- Photos lose their original capture dates
- iCloud's Memories feature becomes inaccurate
- Timeline organization is disrupted

### 📍 **Missing Location Data**
- GPS coordinates are stripped away
- Location-based memories can't be created
- Geographic organization is lost

### 🏷️ **Stripped Metadata**
- Camera information disappears
- Exposure settings are lost
- Device information is removed

### 🎞️ **Broken Memories**
- iCloud can't generate meaningful memories
- Year/month/day highlights are incorrect
- People and pet recognition fails

## ✅ The Solution

Drive2iCloud preserves and properly sets all metadata when converting Google Photos to iCloud-compatible formats:

- **Accurate Timestamps**: Preserves original photo/video creation dates
- **Location Data**: Maintains GPS coordinates for location-based features
- **Camera Metadata**: Keeps device and camera information
- **Format Conversion**: Converts to HEIC/MOV formats optimized for iCloud
- **File Renaming**: Optional IMG_XXXX naming for seamless integration

## 🚀 Features

- **Metadata Preservation**: Extracts and preserves all Google Photos metadata
- **Format Conversion**: Converts JPG/PNG/MP4 to HEIC/MOV
- **Batch Processing**: Handles large photo libraries efficiently
- **Flexible Output**: Preserves or flattens directory structure
- **Progress Tracking**: Real-time progress with tqdm
- **Cross-Platform**: Works on macOS, Windows, Linux
- **GUI Support**: Toga-based graphical interface
- **CLI Interface**: Command-line interface for automation

## 📋 Requirements

- Python 3.8+
- ImageMagick (for image conversion)
- FFmpeg (for video conversion)
- ExifTool (for metadata manipulation)
- Xcode Command Line Tools (macOS only, for file timestamps)

### Installing Dependencies

#### macOS
```bash
brew install imagemagick ffmpeg exiftool
xcode-select --install
```

#### Ubuntu/Debian
```bash
sudo apt update
sudo apt install imagemagick ffmpeg libimage-exiftool-perl
```

#### Windows
```bash
# Install Chocolatey first, then:
choco install imagemagick ffmpeg exiftool
```

## 🛠️ Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/drive2icloud.git
cd drive2icloud
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## 📖 Usage

### Command Line Interface

```bash
# Basic usage
python -m drive2icloud.cli

# Or use the installed script
drive2icloud
```

### Programmatic Usage

```python
from drive2icloud.set_metadata_google import process_directory

# Process Google Takeout directory
process_directory(
    input_dir="/path/to/google/takeout",
    output_dir="/path/to/output",
    shouldRename=True,      # Rename to IMG_XXXX format
    flatOutput=False,       # Preserve directory structure
    file_types='all'        # Process images, videos, or both
)
```

### GUI Interface

```bash
# Launch the graphical interface
python -m drive2icloud.ui
```

## 📁 Input Format

The tool expects Google Takeout format:

```
Takeout/
├── Photos/
│   ├── photo1.jpg
│   ├── photo1.jpg.supplemental-metadata.json
│   ├── video1.mp4
│   └── video1.mp4.supplemental-metadata.json
└── ...
```

## 📤 Output Format

Generates iCloud-compatible files:

```
output/
├── IMG_0001.HEIC    # Converted photo with metadata
├── IMG_0002.MOV     # Converted video with metadata
└── ...
```

## 🔧 Configuration Options

- **shouldRename**: Rename files to IMG_XXXX format (default: true)
- **flatOutput**: Flatten directory structure (default: false)
- **file_types**: Process 'images', 'videos', or 'all' (default: 'all')
- **debug**: Enable verbose logging (default: false)

## 🏗️ Development

### Setup Development Environment

```bash
# Install development dependencies
pip install -e .

# Run tests
python -m pytest

# Build for distribution
python -m briefcase build
```

### Available Scripts

- `dev.sh`: Development workflow script
- `build.sh`: Cross-platform build script
- `Makefile`: Traditional build automation
- `justfile`: Just command runner

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and add tests
4. Run the test suite: `python -m pytest`
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](license) file for details.

## ⚠️ Important Notes

- **Backup First**: Always backup your original Google Takeout files
- **Large Libraries**: Processing large photo libraries may take time
- **Metadata Accuracy**: Tool validates timestamp consistency
- **iCloud Upload**: Use iCloud.com or Photos app to upload processed files

## 🆘 Troubleshooting

### Common Issues

1. **Missing Dependencies**: Ensure ImageMagick, FFmpeg, and ExifTool are installed
2. **Permission Errors**: Run with appropriate file system permissions
3. **Large Files**: Tool handles files up to several GB
4. **Metadata Validation**: Warnings for timestamp inconsistencies are logged

### Getting Help

- Check the [Issues](https://github.com/yourusername/drive2icloud/issues) page
- Review the debug logs for detailed error information
- Ensure all dependencies are properly installed

---

**Preserve your memories. Migrate with confidence.** 📸✨