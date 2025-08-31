import os
import json
import sys
import subprocess
import shutil
import re
from datetime import datetime
from tqdm import tqdm

SANITIZE_VIDEO_TIME = '1'

# Global debug flag
DEBUG = True

def log(message):
    """Log message if DEBUG is enabled"""
    if DEBUG:
        print(message)

def convert_image_to_heic(image_path, output_path):
    if not os.path.exists(output_path):
        subprocess.run(['magick', image_path, output_path], 
                      check=True,
                      stdout=subprocess.DEVNULL if not DEBUG else None,
                      stderr=subprocess.DEVNULL if not DEBUG else None)
        return output_path
    return output_path

def convert_video_to_mov(video_path, output_path):
    if not os.path.exists(output_path):
        # Skip first 5 frames (approximately 0.2 seconds) to avoid black frame
        # Use ffmpeg with movflags for better MOV compatibility
        subprocess.run(['ffmpeg', '-i', video_path, '-ss', SANITIZE_VIDEO_TIME, '-c:v', 'copy', '-c:a', 'copy', '-movflags', 'faststart', '-f', 'mov', output_path], 
                      check=True, 
                      stdout=subprocess.DEVNULL if not DEBUG else None,
                      stderr=subprocess.DEVNULL if not DEBUG else None)
        return output_path
    return output_path

def get_next_img_number(target_dir, extension):
    pattern = re.compile(r"IMG_(\d{4})\.%s$" % extension.upper())
    max_num = 0
    for f in os.listdir(target_dir):
        match = pattern.match(f)
        if match:
            num = int(match.group(1))
            if num > max_num:
                max_num = num
    return max_num + 1

# Usage: python set-metadata-google.py <directory>
# Scans for *.supplemental-metadata.json files and sets metadata on the corresponding image/video file

def set_file_times(file_path, timestamp):
    # Set modification and access time
    os.utime(file_path, (timestamp, timestamp))
    # Set creation date (macOS only, requires Xcode Command Line Tools)
    date_for_setfile = datetime.utcfromtimestamp(timestamp).strftime("%m/%d/%Y %H:%M:%S")
    try:
        subprocess.run(['SetFile', '-d', date_for_setfile, file_path], 
                      check=True,
                      stdout=subprocess.DEVNULL if not DEBUG else None,
                      stderr=subprocess.DEVNULL if not DEBUG else None)
    except Exception as e:
        log(f"Failed to set creation date for {file_path}: {e}")

def get_file_dimensions(file_path):
    """Extract image/video dimensions from file using exiftool"""
    try:
        result = subprocess.run(['exiftool', '-j', '-ImageWidth', '-ImageHeight', file_path], 
                              capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)[0]
        return {
            'imageWidth': data.get('ImageWidth'),
            'imageHeight': data.get('ImageHeight')
        }
    except Exception as e:
        log(f"Failed to get dimensions from {file_path}: {e}")
        return {}

def get_video_codec(file_path):
    """Get video codec information from file"""
    try:
        result = subprocess.run(['exiftool', '-j', '-VideoCodec', '-CompressorID', '-CompressorName', '-Rotation', '-VideoFrameRate', '-AvgBitrate', file_path], 
                              capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)[0]
        codec_info = {
            'VideoCodec': data.get('VideoCodec'),
            'CompressorID': data.get('CompressorID'),
            'CompressorName': data.get('CompressorName'),
            'Rotation': data.get('Rotation', 0),
            'VideoFrameRate': data.get('VideoFrameRate'),
            'AvgBitrate': data.get('AvgBitrate')
        }
        log(f"Codec info for {file_path}: {codec_info}")
        return codec_info
    except Exception as e:
        log(f"Failed to get video codec from {file_path}: {e}")
        return {}

def validate_timestamp_formatted(timestamp, formatted):
    """Validate that timestamp matches the formatted date string"""
    if not timestamp or not formatted:
        return True  # If either is missing, assume valid
    
    try:
        # Convert timestamp to datetime
        dt_from_ts = datetime.utcfromtimestamp(int(timestamp))
        
        # Parse formatted string (example: "Dec 1, 2020, 4:10:46 PM UTC")
        # Remove the non-breaking space and UTC
        formatted_clean = formatted.replace('\u202f', ' ').replace(' UTC', '')
        dt_from_formatted = datetime.strptime(formatted_clean, "%b %d, %Y, %I:%M:%S %p")
        
        # Compare (allow small difference due to timezone or rounding)
        diff = abs((dt_from_ts - dt_from_formatted).total_seconds())
        if diff > 60:  # More than 1 minute difference
            log(f"Warning: Timestamp {timestamp} does not match formatted '{formatted}' (difference: {diff} seconds)")
            return False
        return True
    except Exception as e:
        log(f"Warning: Failed to validate timestamp {timestamp} with formatted '{formatted}': {e}")
        return False

# Optionally, use exiftool to set more metadata (description, geoData, etc.)
def set_exif_metadata(file_path, metadata):
    cmd = ['exiftool']
    cmd.append('-overwrite_original')
    cmd.append('-m')  # Ignore minor warnings to allow writing metadata
    cmd.append('-P')  # Preserve file modification date
    # Helper: extract metadata from file if not present in metadata argument
    def get_extracted_exif():
        try:
            result = subprocess.run(['exiftool', '-j', file_path], 
                                  capture_output=True, text=True, check=True,
                                  stdout=subprocess.DEVNULL if not DEBUG else None,
                                  stderr=subprocess.DEVNULL if not DEBUG else None)
            data = json.loads(result.stdout)[0] if result.stdout else {}
            return data
        except Exception:
            return {}

    extracted = get_extracted_exif()

    # Title
    title = os.path.basename(file_path)
    if title:
        cmd += [f'-Title={title}']
    # Description
    description = metadata.get('description') or extracted.get('Description')
    if description:
        cmd += [f'-Description={description}']
    # Image Views (custom tag)
    image_views = metadata.get('imageViews')
    if image_views:
        cmd += [f'-UserComment=Views:{image_views}']
    # Creation Time - prioritize photoTakenTime over creationTime
    creation_ts = metadata.get('photoTakenTime', {}).get('timestamp') or metadata.get('creationTime', {}).get('timestamp') or extracted.get('CreateDate')
    if creation_ts:
        if isinstance(creation_ts, str) and re.match(r'\d{4}:\d{2}:\d{2} \d{2}:\d{2}:\d{2}', creation_ts):
            dt = datetime.strptime(creation_ts, "%Y:%m:%d %H:%M:%S")
        else:
            dt = datetime.utcfromtimestamp(int(creation_ts))
        cmd += [f'-AllDates={dt.strftime("%Y:%m:%d %H:%M:%S")}']
    # Photo Taken Time - use if different from creation
    photo_taken_ts = metadata.get('photoTakenTime', {}).get('timestamp') or metadata.get('creationTime', {}).get('timestamp') or extracted.get('DateTimeOriginal')
    if photo_taken_ts and str(photo_taken_ts) != str(creation_ts):
        if isinstance(photo_taken_ts, str) and re.match(r'\d{4}:\d{2}:\d{2} \d{2}:\d{2}:\d{2}', photo_taken_ts):
            dt = datetime.strptime(photo_taken_ts, "%Y:%m:%d %H:%M:%S")
        else:
            dt = datetime.utcfromtimestamp(int(photo_taken_ts))
        cmd += [f'-DateTimeOriginal={dt.strftime("%Y:%m:%d %H:%M:%S")}']
    # GeoData
    geo = metadata.get('geoData') or {
        'latitude': extracted.get('GPSLatitude'),
        'longitude': extracted.get('GPSLongitude'),
        'altitude': extracted.get('GPSAltitude')
    }
    if geo:
        if geo.get('latitude'):
            cmd += [f'-GPSLatitude={geo["latitude"]}']
        if geo.get('longitude'):
            cmd += [f'-GPSLongitude={geo["longitude"]}']
        if geo.get('altitude'):
            cmd += [f'-GPSAltitude={geo["altitude"]}']
    # URL (custom tag)
    url = metadata.get('url') or extracted.get('Source')
    if url:
        cmd += [f'-Source={url}']
    # Google Photos Origin (custom tag)
    origin = metadata.get('googlePhotosOrigin')
    if origin and 'mobileUpload' in origin:
        device_type = origin['mobileUpload'].get('deviceType', '')
        folder_name = origin['mobileUpload'].get('deviceFolder', {}).get('localFolderName', '')
        cmd += [f'-Comment=DeviceType:{device_type} Folder:{folder_name}']
    # Mandatory device identification fields
    cmd += [
        '-Make=Apple',
        '-Model=iPhone 16 Pro',
        '-Software=18.6.1'
    ]

    # Mandatory lens and camera fields
    cmd += [
        '-LensModel=iPhone 16 Pro back camera 2.22mm f/2.2',
        '-FocalLength=2.22',
        '-FocalLengthIn35mmFormat=14',
        '-XResolution=72',
        '-YResolution=72'
    ]

    # Additional useful fields for HEIC
    if file_path.lower().endswith(('.heic', '.jpg', '.jpeg', '.png')):
        cmd += [
            '-LensID=iPhone 16 Pro back triple camera 6.765mm f/1.78',
            '-Orientation=Horizontal (normal)',
            '-ExposureTime=1/120',
            '-FNumber=1.8',
            '-ISO=320',
            '-ShutterSpeedValue=1/120',
            '-ApertureValue=1.8',
            '-BrightnessValue=2.365470751',
            '-ExposureCompensation=0',
            '-MeteringMode=Multi-segment',
            '-Flash=Off, Did not fire',
            '-FocalLength=6.8 mm',
            '-FocalLengthIn35mmFormat=24 mm',
            '-LensInfo=2.220000029-15.65999985mm f/1.779999971-2.8',
            '-LensMake=Apple',
            '-LensModel=iPhone 16 Pro back triple camera 6.765mm f/1.78',
            '-ColorSpace=Uncalibrated',
            '-ExifImageWidth=5712',
            '-ExifImageHeight=4284',
            '-SensingMethod=One-chip color area',
            '-SceneType=Directly photographed',
            '-ExposureMode=Auto',
            '-WhiteBalance=Auto',
            '-DigitalZoomRatio=1.001402525',
            '-CompositeImage=General Composite Image'
        ]
    # For MOV files, set mandatory native iPhone/macOS tags
    if file_path.lower().endswith('.mov'):
        # Define geo_mov for MOV files
        geo_mov = geo
        
        # Mandatory device and file type fields
        cmd += [
            '-Make=Apple',
            '-Model=iPhone 16 Pro',
            '-Software=18.6.1',
            '-FileType=MOV',
            '-FileTypeExtension=mov',
            '-MIMEType=video/quicktime',
            '-MajorBrand=Apple QuickTime (.MOV/QT)',
            '-MinorVersion=0.0.0',
            '-CompatibleBrands=qt  '
        ]

        # Mandatory video codec fields
        video_codec = metadata.get('VideoCodec') or extracted.get('VideoCodec')
        compressor_id = metadata.get('CompressorID') or extracted.get('CompressorID') or 'hvc1'
        compressor_name = metadata.get('CompressorName') or extracted.get('CompressorName') or 'HEVC'
        rotation = metadata.get('Rotation') or extracted.get('Rotation') or 0
        video_frame_rate = metadata.get('VideoFrameRate') or extracted.get('VideoFrameRate') or 29.988
        avg_bitrate = metadata.get('AvgBitrate') or extracted.get('AvgBitrate') or '9.12 Mbps'

        cmd += [
            f'-CompressorID={compressor_id}',
            f'-CompressorName={compressor_name}',
            f'-VideoFrameRate={video_frame_rate}',
            f'-AvgBitrate={avg_bitrate}',
            f'-Rotation={rotation}',
            '-MatrixStructure=1 0 0 0 1 0 0 0 1'
        ]

        # Additional useful fields for MOV compatibility
        cmd += [
            '-BitDepth=24',
            '-XResolution=72',
            '-YResolution=72',
            '-LensModel-eng-PE=iPhone 16 Pro back camera 2.22mm f/2.2',
            '-FocalLengthIn35mmFormat-eng-PE=14',
            '-PurchaseFileFormat=mp4a',
            '-AlternateFormatTrack=2',
            '-ExtendedLanguageTag=und',
            '-Balance=0',
            '-AudioFormat=apac',
            '-AudioChannels=3',
            '-AudioBitsPerSample=16',
            '-AudioSampleRate=1',
            '-ContentDescribes=Track 1',
            '-HandlerClass=Data Handler',
            '-HandlerVendorID=Apple',
            '-HandlerDescription=Core Media Data Handler',
            '-MetaFormat=mebx',
            '-HandlerType=Metadata Tags',
            '-FullFrameRatePlaybackIntent=1'
        ]

        # GPS coordinates and position
        if geo_mov and geo_mov.get('latitude') and geo_mov.get('longitude'):
            cmd += [f'-GPSCoordinates={geo_mov["latitude"]} {geo_mov["longitude"]}']
            cmd += [f'-GPSPosition={geo_mov["latitude"]} {geo_mov["longitude"]}']
            if geo_mov.get('altitude'):
                cmd += [f'-GPSAltitudeRef=Above Sea Level']

        # Mandatory dimensions
        image_width = metadata.get('imageWidth') or extracted.get('ImageWidth')
        image_height = metadata.get('imageHeight') or extracted.get('ImageHeight')
        if image_width:
            cmd += [f'-ImageWidth={image_width}']
        if image_height:
            cmd += [f'-ImageHeight={image_height}']

        # Image size and megapixels
        if image_width and image_height:
            cmd += [f'-ImageSize={image_width}x{image_height}']
            megapixels = (int(image_width) * int(image_height)) / 1000000
            cmd += [f'-Megapixels={megapixels:.1f}']

        # Mandatory GPS data
        if geo_mov:
            if geo_mov.get('latitude'):
                cmd += [f'-GPSLatitude={geo_mov["latitude"]}']
            if geo_mov.get('longitude'):
                cmd += [f'-GPSLongitude={geo_mov["longitude"]}']
            if geo_mov.get('altitude'):
                cmd += [f'-GPSAltitude={geo_mov["altitude"]}']

        # Mandatory date/time fields for MOV
        mov_creation_ts = metadata.get('photoTakenTime', {}).get('timestamp') or metadata.get('creationTime', {}).get('timestamp') or extracted.get('CreateDate')
        if mov_creation_ts:
            if isinstance(mov_creation_ts, str) and re.match(r'\d{4}:\d{2}:\d{2} \d{2}:\d{2}:\d{2}', mov_creation_ts):
                dt = datetime.strptime(mov_creation_ts, "%Y:%m:%d %H:%M:%S")
            else:
                dt = datetime.utcfromtimestamp(int(mov_creation_ts))
            cmd += [f'-CreateDate={dt.strftime("%Y:%m:%d %H:%M:%S")}', f'-MediaCreateDate={dt.strftime("%Y:%m:%d %H:%M:%S")}', f'-TrackCreateDate={dt.strftime("%Y:%m:%d %H:%M:%S")}', f'-DateTimeOriginal={dt.strftime("%Y:%m:%d %H:%M:%S")}', f'-CreationDate={dt.strftime("%Y:%m:%d %H:%M:%S")}', f'-GPSDateStamp={dt.strftime("%Y:%m:%d")}', f'-GPSTimeStamp={dt.strftime("%H:%M:%S")}']
        
        # ModifyDate from photoTakenTime if available, else creation
        mov_modify_ts = metadata.get('photoTakenTime', {}).get('timestamp') or metadata.get('creationTime', {}).get('timestamp') or mov_creation_ts
        if mov_modify_ts:
            if isinstance(mov_modify_ts, str) and re.match(r'\d{4}:\d{2}:\d{2} \d{2}:\d{2}:\d{2}', mov_modify_ts):
                modify_dt = datetime.strptime(mov_modify_ts, "%Y:%m:%d %H:%M:%S")
            else:
                modify_dt = datetime.utcfromtimestamp(int(mov_modify_ts))
            cmd += [f'-ModifyDate={modify_dt.strftime("%Y:%m:%d %H:%M:%S")}', f'-TrackModifyDate={modify_dt.strftime("%Y:%m:%d %H:%M:%S")}', f'-MediaModifyDate={modify_dt.strftime("%Y:%m:%d %H:%M:%S")}']
    if len(cmd) > 1:
        cmd.append(file_path)
        try:
            subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)
        except Exception as e:
            log(f"Failed to set EXIF metadata for {file_path}: {e}")

def process_directory(directory, output_base=None, shouldRename=True, flatOutput=False, file_types='all', progress_callback=None):
    if not os.path.exists(directory):
        raise FileNotFoundError(f"Input directory '{directory}' does not exist")
    
    if output_base is None:
        output_base = os.path.join(os.getcwd(), 'output')
    
    # Define file extensions based on file_types
    image_extensions = ('.jpg', '.jpeg', '.png')
    video_extensions = ('.mp4', '.m4v')
    
    if file_types == 'images':
        target_extensions = image_extensions
    elif file_types == 'videos':
        target_extensions = video_extensions
    else:  # 'all'
        target_extensions = image_extensions + video_extensions
    
    # Collect all media files
    all_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.lower().endswith(target_extensions):
                all_files.append((root, file))
    
    # Process with progress bar (disable if DEBUG is False)
    progress_bar = tqdm(all_files, desc="Processing files") if DEBUG else all_files
    for i, (root, file) in enumerate(progress_bar):
        if flatOutput:
            # Flat output: all files go directly to output_base
            output_dir = output_base
        else:
            # Preserve directory structure
            rel_dir = os.path.relpath(root, directory)
            output_dir = os.path.join(output_base, rel_dir)
        os.makedirs(output_dir, exist_ok=True)
        
        media_path = os.path.join(root, file)
        metadata_file = os.path.join(root, file + '.supplemental-metadata.json')
        
        if file.lower().endswith(('.jpg', '.jpeg', '.png')):
            if shouldRename:
                next_num = get_next_img_number(output_dir, 'HEIC')
                heic_name = f"IMG_{next_num:04d}.HEIC"
            else:
                base = os.path.splitext(file)[0]
                heic_name = base + ".HEIC"
            heic_path = os.path.join(output_dir, heic_name)
            if os.path.exists(metadata_file):
                with open(metadata_file, 'r') as f:
                    metadata = json.load(f)
                # Add dimensions from original file if missing in metadata
                if not metadata.get('imageWidth') or not metadata.get('imageHeight'):
                    dims = get_file_dimensions(media_path)
                    metadata.update(dims)
                img_path = convert_image_to_heic(media_path, heic_path)
                # Prioritize photoTakenTime over creationTime
                time_data = metadata.get('photoTakenTime') or metadata.get('creationTime')
                if time_data:
                    ts = time_data.get('timestamp')
                    formatted = time_data.get('formatted')
                    if ts:
                        # Validate timestamp with formatted if both present
                        if formatted:
                            validate_timestamp_formatted(ts, formatted)
                        ts = int(ts)
                        set_file_times(img_path, ts)
                set_exif_metadata(img_path, metadata)
            else:
                img_path = convert_image_to_heic(media_path, heic_path)
                match = re.search(r"(\d{8})_(\d{6})", file)
                if match:
                    date_str, time_str = match.groups()
                    try:
                        dt = datetime.strptime(date_str + time_str, "%Y%m%d%H%M%S")
                        ts = int(dt.timestamp())
                        set_file_times(img_path, ts)
                    except Exception as e:
                        log(f"Failed to parse date from filename {file}: {e}")
        
        elif file.lower().endswith(('.mp4', '.m4v')):
            if shouldRename:
                next_num = get_next_img_number(output_dir, 'MOV')
                mov_name = f"IMG_{next_num:04d}.MOV"
            else:
                base = os.path.splitext(file)[0]
                mov_name = base + ".MOV"
            mov_path = os.path.join(output_dir, mov_name)
            if os.path.exists(metadata_file):
                with open(metadata_file, 'r') as f:
                    metadata = json.load(f)
                # Add dimensions from original file if missing in metadata
                if not metadata.get('imageWidth') or not metadata.get('imageHeight'):
                    dims = get_file_dimensions(media_path)
                    metadata.update(dims)
                # Get video codec from original file
                codec_info = get_video_codec(media_path)
                metadata.update(codec_info)
                img_path = convert_video_to_mov(media_path, mov_path)
                # Prioritize photoTakenTime over creationTime
                time_data = metadata.get('photoTakenTime') or metadata.get('creationTime')
                if time_data:
                    ts = time_data.get('timestamp')
                    formatted = time_data.get('formatted')
                    if ts:
                        # Validate timestamp with formatted if both present
                        if formatted:
                            validate_timestamp_formatted(ts, formatted)
                        ts = int(ts)
                        set_file_times(img_path, ts)
                set_exif_metadata(img_path, metadata)
            else:
                img_path = convert_video_to_mov(media_path, mov_path)
                match = re.search(r"(\d{8})_(\d{6})", file)
                if match:
                    date_str, time_str = match.groups()
                    try:
                        dt = datetime.strptime(date_str + time_str, "%Y%m%d%H%M%S")
                        ts = int(dt.timestamp())
                        set_file_times(img_path, ts)
                        # Set minimal metadata using date from filename
                        minimal_metadata = {
                            'photoTakenTime': {'timestamp': str(ts)},
                            'creationTime': {'timestamp': str(ts)}
                        }
                        # Add dimensions from original file
                        dims = get_file_dimensions(media_path)
                        minimal_metadata.update(dims)
                        # Add video codec
                        codec_info = get_video_codec(media_path)
                        minimal_metadata.update(codec_info)
                        set_exif_metadata(img_path, minimal_metadata)
                    except Exception as e:
                        log(f"Failed to parse date from filename {file}: {e}")
        
        # Update progress
        if progress_callback:
            progress_callback((i + 1) / len(all_files))

if __name__ == "__main__":
    if len(sys.argv) < 2 or len(sys.argv) > 7:
        print("Usage: python set-metadata-google.py <input_directory> [output_directory] [shouldRename] [flatOutput] [file_types] [debug]")
        print("  input_directory: Directory containing files to process")
        print("  output_directory: Directory for output files (default: 'output')")
        print("  shouldRename: true/false - whether to rename files to IMG_XXXX format (default: true)")
        print("  flatOutput: true/false - whether to flatten directory structure (default: false)")
        print("  file_types: images/videos/all - which file types to process (default: all)")
        print("  debug: true/false - whether to enable debug logging (default: false)")
        sys.exit(1)

    input_dir = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) >= 3 else None
    shouldRename = sys.argv[3].lower() == 'true' if len(sys.argv) >= 4 else True
    flatOutput = sys.argv[4].lower() == 'true' if len(sys.argv) >= 5 else False
    file_types = sys.argv[5].lower() if len(sys.argv) >= 6 and sys.argv[5].lower() in ['images', 'videos', 'all'] else 'all'
    DEBUG = sys.argv[6].lower() == 'true' if len(sys.argv) >= 7 else False

    process_directory(input_dir, output_dir, shouldRename, flatOutput, file_types)
