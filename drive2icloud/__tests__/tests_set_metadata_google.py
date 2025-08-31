import os
import shutil
import tempfile
import json
import pytest
import subprocess
from datetime import datetime
from unittest.mock import patch, MagicMock
from set_metadata_google import (
    process_directory, get_next_img_number, convert_image_to_heic,
    convert_video_to_mov, get_file_dimensions, get_video_codec,
    set_file_times, validate_timestamp_formatted, log, DEBUG
)

# Test fixtures
@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir

@pytest.fixture
def sample_metadata():
    """Sample metadata for testing"""
    return {
        "title": "test_image",
        "description": "Test description",
        "imageViews": "5",
        "creationTime": {
            "timestamp": "1640995200",  # 2022-01-01 00:00:00 UTC
            "formatted": "Jan 1, 2022, 12:00:00 AM UTC"
        },
        "photoTakenTime": {
            "timestamp": "1640995200",
            "formatted": "Jan 1, 2022, 12:00:00 AM UTC"
        },
        "geoData": {
            "latitude": 40.7128,
            "longitude": -74.0060,
            "altitude": 10.0
        },
        "url": "https://example.com",
        "googlePhotosOrigin": {
            "mobileUpload": {
                "deviceType": "iPhone",
                "deviceFolder": {"localFolderName": "Camera Roll"}
            }
        }
    }

# Helper functions
def create_sample_metadata_json(directory, title, metadata=None):
    """Create a sample metadata JSON file"""
    if metadata is None:
        metadata = {
            "title": title,
            "description": "",
            "imageViews": "1",
            "creationTime": {
                "timestamp": str(int(datetime.now().timestamp())),
                "formatted": ""
            },
            "photoTakenTime": {
                "timestamp": str(int(datetime.now().timestamp())),
                "formatted": ""
            },
            "geoData": {
                "latitude": 0.0,
                "longitude": 0.0,
                "altitude": 0.0
            },
            "url": "",
            "googlePhotosOrigin": {}
        }
    json_path = os.path.join(directory, title + ".supplemental-metadata.json")
    with open(json_path, "w") as f:
        json.dump(metadata, f)
    return json_path

def create_sample_image(directory, filename):
    """Create a sample image file"""
    image_path = os.path.join(directory, filename)
    # Create a minimal valid JPEG file
    with open(image_path, "wb") as f:
        # Minimal JPEG header
        f.write(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xc0\x00\x11\x08\x00\x10\x00\x10\x01\x01\x11\x00\x02\x11\x01\x03\x11\x01\xff\xc4\x00\x14\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x08\xff\xc4\x00\x14\x10\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xda\x00\x0c\x03\x01\x00\x02\x11\x03\x11\x00\x3f\x00\xaa\xff\xd9')
    return image_path

def create_sample_video(directory, filename):
    """Create a sample video file"""
    video_path = os.path.join(directory, filename)
    # Create a minimal MP4 file
    with open(video_path, "wb") as f:
        # Minimal MP4 header
        f.write(b'\x00\x00\x00\x20ftypmp41\x00\x00\x00\x00mp41mp42isom\x00\x00\x00\x08free\x00\x00\x00\x08wide')
    return video_path

# Test log function
def test_log_function(capsys):
    """Test the log function with DEBUG enabled and disabled"""
    from set_metadata_google import DEBUG as debug_flag
    
    # Test with DEBUG disabled
    with patch('set_metadata_google.DEBUG', False):
        log("This should not appear")
        captured = capsys.readouterr()
        assert captured.out == ""

    # Test with DEBUG enabled
    with patch('set_metadata_google.DEBUG', True):
        log("This should appear")
        captured = capsys.readouterr()
        assert "This should appear" in captured.out

# Test get_next_img_number function
def test_get_next_img_number_empty_dir(temp_dir):
    """Test get_next_img_number with empty directory"""
    assert get_next_img_number(temp_dir, 'HEIC') == 1

def test_get_next_img_number_with_files(temp_dir):
    """Test get_next_img_number with existing files"""
    # Create some test files
    open(os.path.join(temp_dir, 'IMG_0001.HEIC'), 'w').close()
    open(os.path.join(temp_dir, 'IMG_0003.HEIC'), 'w').close()
    open(os.path.join(temp_dir, 'IMG_0005.HEIC'), 'w').close()

    assert get_next_img_number(temp_dir, 'HEIC') == 6

def test_get_next_img_number_different_extensions(temp_dir):
    """Test get_next_img_number with different file extensions"""
    # Create files with different extensions
    open(os.path.join(temp_dir, 'IMG_0001.HEIC'), 'w').close()
    open(os.path.join(temp_dir, 'IMG_0002.MOV'), 'w').close()
    open(os.path.join(temp_dir, 'IMG_0003.HEIC'), 'w').close()

    assert get_next_img_number(temp_dir, 'MOV') == 3

# Test validate_timestamp_formatted function
def test_validate_timestamp_formatted_valid():
    """Test validate_timestamp_formatted with valid timestamps"""
    assert validate_timestamp_formatted("1640995200", "Jan 1, 2022, 12:00:00 AM UTC") == True

def test_validate_timestamp_formatted_invalid():
    """Test validate_timestamp_formatted with invalid timestamps"""
    assert validate_timestamp_formatted("1640995200", "Jan 2, 2022, 12:00:00 AM UTC") == False

def test_validate_timestamp_formatted_missing_data():
    """Test validate_timestamp_formatted with missing data"""
    assert validate_timestamp_formatted(None, None) == True
    assert validate_timestamp_formatted("1640995200", None) == True
    assert validate_timestamp_formatted(None, "Jan 1, 2022, 12:00:00 AM UTC") == True

# Test set_file_times function
def test_set_file_times(temp_dir):
    """Test set_file_times function"""
    test_file = os.path.join(temp_dir, 'test.txt')
    with open(test_file, 'w') as f:
        f.write('test')

    timestamp = 1640995200  # 2022-01-01 00:00:00 UTC
    set_file_times(test_file, timestamp)

    # Check modification time
    stat = os.stat(test_file)
    assert stat.st_mtime == timestamp
    assert stat.st_atime == timestamp

# Test get_file_dimensions function
@patch('subprocess.run')
def test_get_file_dimensions(mock_subprocess, temp_dir):
    """Test get_file_dimensions function"""
    test_file = os.path.join(temp_dir, 'test.jpg')
    with open(test_file, 'w') as f:
        f.write('test')

    # Mock exiftool response
    mock_result = MagicMock()
    mock_result.stdout = '[{"ImageWidth": 1920, "ImageHeight": 1080}]'
    mock_subprocess.return_value = mock_result

    dimensions = get_file_dimensions(test_file)
    assert dimensions == {'imageWidth': 1920, 'imageHeight': 1080}
    mock_subprocess.assert_called_once()

# Test get_video_codec function
@patch('subprocess.run')
def test_get_video_codec(mock_subprocess, temp_dir):
    """Test get_video_codec function"""
    test_file = os.path.join(temp_dir, 'test.mp4')
    with open(test_file, 'w') as f:
        f.write('test')

    # Mock exiftool response
    mock_result = MagicMock()
    mock_result.stdout = '[{"VideoCodec": "h264", "CompressorID": "avc1", "Rotation": 90}]'
    mock_subprocess.return_value = mock_result

    codec_info = get_video_codec(test_file)
    expected = {
        'VideoCodec': 'h264',
        'CompressorID': 'avc1',
        'CompressorName': None,
        'Rotation': 90,
        'VideoFrameRate': None,
        'AvgBitrate': None
    }
    assert codec_info == expected

# Test convert_image_to_heic function
@patch('subprocess.run')
def test_convert_image_to_heic(mock_subprocess, temp_dir):
    """Test convert_image_to_heic function"""
    input_file = os.path.join(temp_dir, 'input.jpg')
    output_file = os.path.join(temp_dir, 'output.HEIC')

    with open(input_file, 'w') as f:
        f.write('test')

    result = convert_image_to_heic(input_file, output_file)
    assert result == output_file
    mock_subprocess.assert_called_once()

# Test convert_video_to_mov function
@patch('subprocess.run')
def test_convert_video_to_mov(mock_subprocess, temp_dir):
    """Test convert_video_to_mov function"""
    input_file = os.path.join(temp_dir, 'input.mp4')
    output_file = os.path.join(temp_dir, 'output.MOV')

    with open(input_file, 'w') as f:
        f.write('test')

    result = convert_video_to_mov(input_file, output_file)
    assert result == output_file
    mock_subprocess.assert_called_once()

# Test process_directory with different file types
@patch('set_metadata_google.get_file_dimensions')
@patch('set_metadata_google.get_video_codec')
@patch('set_metadata_google.set_exif_metadata')
@patch('subprocess.run')
@patch('set_metadata_google.convert_image_to_heic')
@patch('set_metadata_google.convert_video_to_mov')
def test_process_directory_images_only(mock_convert_video, mock_convert_image, mock_subprocess, mock_set_exif, mock_get_video_codec, mock_get_file_dimensions, temp_dir):
    """Test process_directory with images only"""
    # Create test files
    img_file = create_sample_image(temp_dir, 'test.jpg')
    create_sample_metadata_json(temp_dir, 'test.jpg')

    output_dir = os.path.join(temp_dir, 'output')
    os.makedirs(output_dir, exist_ok=True)

    # Mock the subprocess call for magick
    mock_subprocess.return_value = MagicMock()
    mock_get_file_dimensions.return_value = {'imageWidth': 1920, 'imageHeight': 1080}
    mock_get_video_codec.return_value = {}
    mock_set_exif.return_value = None
    
    # Mock convert functions to create output files
    def mock_convert_image_func(image_path, output_path):
        with open(output_path, 'w') as f:
            f.write('mock heic content')
        return output_path
    mock_convert_image.side_effect = mock_convert_image_func
    
    def mock_convert_video_func(video_path, output_path):
        with open(output_path, 'w') as f:
            f.write('mock mov content')
        return output_path
    mock_convert_video.side_effect = mock_convert_video_func

    process_directory(temp_dir, output_dir, shouldRename=True, flatOutput=False, file_types='images')

    # Check that HEIC file was created
    heic_files = [f for f in os.listdir(output_dir) if f.endswith('.HEIC')]
    assert len(heic_files) == 1

@patch('set_metadata_google.get_file_dimensions')
@patch('set_metadata_google.get_video_codec')
@patch('set_metadata_google.set_exif_metadata')
@patch('subprocess.run')
@patch('set_metadata_google.convert_image_to_heic')
@patch('set_metadata_google.convert_video_to_mov')
def test_process_directory_videos_only(mock_convert_video, mock_convert_image, mock_subprocess, mock_set_exif, mock_get_video_codec, mock_get_file_dimensions, temp_dir):
    """Test process_directory with videos only"""
    # Create test files
    vid_file = create_sample_video(temp_dir, 'test.mp4')
    create_sample_metadata_json(temp_dir, 'test.mp4')

    output_dir = os.path.join(temp_dir, 'output')
    os.makedirs(output_dir, exist_ok=True)

    # Mock the subprocess call for ffmpeg
    mock_subprocess.return_value = MagicMock()
    mock_get_file_dimensions.return_value = {'imageWidth': 1920, 'imageHeight': 1080}
    mock_get_video_codec.return_value = {'VideoCodec': 'h264', 'CompressorID': 'avc1'}
    mock_set_exif.return_value = None
    
    # Mock convert functions to create output files
    def mock_convert_image_func(image_path, output_path):
        with open(output_path, 'w') as f:
            f.write('mock heic content')
        return output_path
    mock_convert_image.side_effect = mock_convert_image_func
    
    def mock_convert_video_func(video_path, output_path):
        with open(output_path, 'w') as f:
            f.write('mock mov content')
        return output_path
    mock_convert_video.side_effect = mock_convert_video_func

    process_directory(temp_dir, output_dir, shouldRename=True, flatOutput=False, file_types='videos')

    # Check that MOV file was created
    mov_files = [f for f in os.listdir(output_dir) if f.endswith('.MOV')]
    assert len(mov_files) == 1

@patch('set_metadata_google.get_file_dimensions')
@patch('set_metadata_google.get_video_codec')
@patch('set_metadata_google.set_exif_metadata')
@patch('subprocess.run')
@patch('set_metadata_google.convert_image_to_heic')
@patch('set_metadata_google.convert_video_to_mov')
def test_process_directory_all_files(mock_convert_video, mock_convert_image, mock_subprocess, mock_set_exif, mock_get_video_codec, mock_get_file_dimensions, temp_dir):
    """Test process_directory with all file types"""
    # Create test files
    img_file = create_sample_image(temp_dir, 'test.jpg')
    vid_file = create_sample_video(temp_dir, 'test.mp4')
    create_sample_metadata_json(temp_dir, 'test.jpg')
    create_sample_metadata_json(temp_dir, 'test.mp4')

    output_dir = os.path.join(temp_dir, 'output')
    os.makedirs(output_dir, exist_ok=True)

    # Mock the subprocess calls
    mock_subprocess.return_value = MagicMock()
    mock_get_file_dimensions.return_value = {'imageWidth': 1920, 'imageHeight': 1080}
    mock_get_video_codec.return_value = {'VideoCodec': 'h264', 'CompressorID': 'avc1'}
    mock_set_exif.return_value = None
    
    # Mock convert functions to create output files
    def mock_convert_image_func(image_path, output_path):
        with open(output_path, 'w') as f:
            f.write('mock heic content')
        return output_path
    mock_convert_image.side_effect = mock_convert_image_func
    
    def mock_convert_video_func(video_path, output_path):
        with open(output_path, 'w') as f:
            f.write('mock mov content')
        return output_path
    mock_convert_video.side_effect = mock_convert_video_func

    process_directory(temp_dir, output_dir, shouldRename=True, flatOutput=False, file_types='all')

    # Check that both HEIC and MOV files were created
    heic_files = [f for f in os.listdir(output_dir) if f.endswith('.HEIC')]
    mov_files = [f for f in os.listdir(output_dir) if f.endswith('.MOV')]
    assert len(heic_files) == 1
    assert len(mov_files) == 1

@patch('set_metadata_google.get_file_dimensions')
@patch('set_metadata_google.get_video_codec')
@patch('set_metadata_google.set_exif_metadata')
@patch('subprocess.run')
@patch('set_metadata_google.convert_image_to_heic')
@patch('set_metadata_google.convert_video_to_mov')
def test_process_directory_flat_output(mock_convert_video, mock_convert_image, mock_subprocess, mock_set_exif, mock_get_video_codec, mock_get_file_dimensions, temp_dir):
    """Test process_directory with flat output"""
    # Create test files in subdirectories
    sub_dir = os.path.join(temp_dir, 'subdir')
    os.makedirs(sub_dir)
    img_file = create_sample_image(sub_dir, 'test.jpg')
    create_sample_metadata_json(sub_dir, 'test.jpg')

    output_dir = os.path.join(temp_dir, 'output')
    os.makedirs(output_dir, exist_ok=True)

    # Mock the subprocess call
    mock_subprocess.return_value = MagicMock()
    mock_get_file_dimensions.return_value = {'imageWidth': 1920, 'imageHeight': 1080}
    mock_get_video_codec.return_value = {}
    mock_set_exif.return_value = None
    
    # Mock convert functions to create output files
    def mock_convert_image_func(image_path, output_path):
        with open(output_path, 'w') as f:
            f.write('mock heic content')
        return output_path
    mock_convert_image.side_effect = mock_convert_image_func
    
    def mock_convert_video_func(video_path, output_path):
        with open(output_path, 'w') as f:
            f.write('mock mov content')
        return output_path
    mock_convert_video.side_effect = mock_convert_video_func

    process_directory(temp_dir, output_dir, shouldRename=True, flatOutput=True, file_types='images')

    # Check that file was created directly in output directory (not in subdir)
    output_files = os.listdir(output_dir)
    assert 'IMG_0001.HEIC' in output_files
    assert not os.path.exists(os.path.join(output_dir, 'subdir'))

@patch('set_metadata_google.get_file_dimensions')
@patch('set_metadata_google.get_video_codec')
@patch('set_metadata_google.set_exif_metadata')
@patch('subprocess.run')
@patch('set_metadata_google.convert_image_to_heic')
@patch('set_metadata_google.convert_video_to_mov')
def test_process_directory_no_rename(mock_convert_video, mock_convert_image, mock_subprocess, mock_set_exif, mock_get_video_codec, mock_get_file_dimensions, temp_dir):
    """Test process_directory without renaming"""
    # Create test files
    img_file = create_sample_image(temp_dir, 'test.jpg')
    create_sample_metadata_json(temp_dir, 'test.jpg')

    output_dir = os.path.join(temp_dir, 'output')
    os.makedirs(output_dir, exist_ok=True)

    # Mock the subprocess call
    mock_subprocess.return_value = MagicMock()
    mock_get_file_dimensions.return_value = {'imageWidth': 1920, 'imageHeight': 1080}
    mock_get_video_codec.return_value = {}
    mock_set_exif.return_value = None
    
    # Mock convert functions to create output files
    def mock_convert_image_func(image_path, output_path):
        with open(output_path, 'w') as f:
            f.write('mock heic content')
        return output_path
    mock_convert_image.side_effect = mock_convert_image_func
    
    def mock_convert_video_func(video_path, output_path):
        with open(output_path, 'w') as f:
            f.write('mock mov content')
        return output_path
    mock_convert_video.side_effect = mock_convert_video_func

    process_directory(temp_dir, output_dir, shouldRename=False, flatOutput=False, file_types='images')

    # Check that file was not renamed
    output_files = os.listdir(output_dir)
    assert 'test.HEIC' in output_files

# Test error handling
def test_process_directory_invalid_input():
    """Test process_directory with invalid input directory"""
    with pytest.raises((OSError, FileNotFoundError)):
        process_directory('/nonexistent/directory', '/tmp/output')

def test_get_file_dimensions_invalid_file():
    """Test get_file_dimensions with invalid file"""
    result = get_file_dimensions('/nonexistent/file.jpg')
    assert result == {}

def test_get_video_codec_invalid_file():
    """Test get_video_codec with invalid file"""
    result = get_video_codec('/nonexistent/file.mp4')
    assert result == {}

# Test edge cases
def test_process_directory_empty_directory(temp_dir):
    """Test process_directory with empty directory"""
    output_dir = os.path.join(temp_dir, 'output')
    os.makedirs(output_dir, exist_ok=True)

    process_directory(temp_dir, output_dir, shouldRename=True, flatOutput=False, file_types='all')

    # Should not crash and output directory should remain empty
    assert len(os.listdir(output_dir)) == 0

@patch('set_metadata_google.get_file_dimensions')
@patch('set_metadata_google.get_video_codec')
@patch('set_metadata_google.set_exif_metadata')
@patch('subprocess.run')
@patch('set_metadata_google.convert_image_to_heic')
@patch('set_metadata_google.convert_video_to_mov')
def test_process_directory_no_metadata(mock_convert_video, mock_convert_image, mock_subprocess, mock_set_exif, mock_get_video_codec, mock_get_file_dimensions, temp_dir):
    """Test process_directory with files that have no metadata"""
    # Create test file without metadata
    img_file = create_sample_image(temp_dir, 'test.jpg')

    output_dir = os.path.join(temp_dir, 'output')
    os.makedirs(output_dir, exist_ok=True)

    # Mock the subprocess call
    mock_subprocess.return_value = MagicMock()
    mock_get_file_dimensions.return_value = {'imageWidth': 1920, 'imageHeight': 1080}
    mock_get_video_codec.return_value = {}
    mock_set_exif.return_value = None
    
    # Mock convert functions to create output files
    def mock_convert_image_func(image_path, output_path):
        with open(output_path, 'w') as f:
            f.write('mock heic content')
        return output_path
    mock_convert_image.side_effect = mock_convert_image_func
    
    def mock_convert_video_func(video_path, output_path):
        with open(output_path, 'w') as f:
            f.write('mock mov content')
        return output_path
    mock_convert_video.side_effect = mock_convert_video_func

    process_directory(temp_dir, output_dir, shouldRename=True, flatOutput=False, file_types='images')

    # Should still process the file
    heic_files = [f for f in os.listdir(output_dir) if f.endswith('.HEIC')]
    assert len(heic_files) == 1

# Existing tests (keeping them for completeness)
@patch('subprocess.run')
def test_set_exif_metadata_mov(mock_subprocess, tmp_path):
    from set_metadata_google import set_exif_metadata
    import subprocess
    import json
    # Arrange: create a dummy MOV file
    mov_path = tmp_path / "IMG_2589.MOV"
    mov_path.write_bytes(b"dummydata")  # Not a real MOV, but enough for exiftool to write tags

    # Representative metadata (minimal, you can expand as needed)
    metadata = {
        "creationTime": {"timestamp": 1756330637},  # 2025-08-27 23:17:17 UTC
        "imageWidth": 1920,
        "imageHeight": 1080,
        "geoData": {
            "latitude": "12 deg 6' 43.56\" S",
            "longitude": "76 deg 52' 25.32\" W",
            "altitude": "370.773 m"
        }
    }

    # Mock exiftool calls
    mock_subprocess.return_value = MagicMock()

    # Act: set metadata
    set_exif_metadata(str(mov_path), metadata)

    # Assert: For dummy file, exiftool can't set tags, so just check that it ran
    assert True

@patch('subprocess.run')
def test_set_exif_metadata_full_mov(mock_subprocess, tmp_path):
    from set_metadata_google import set_exif_metadata
    import subprocess
    import json
    import shutil
    # Copy the sample file
    sample_path = "/Users/binnicordova/github/migrations/input/takeout-20250729T214251Z-1-001/Google Photos/Photos from 2025/VID_20250503_163705.mp4"
    mov_path = tmp_path / "VID_20250503_163705.mp4"
    shutil.copy(sample_path, mov_path)
    # Metadata to set
    metadata = {
        "creationTime": {"timestamp": 1756336637},  # 2025-08-27 23:17:17 UTC
        "photoTakenTime": {"timestamp": 1756336658},  # 2025-08-27 23:17:38 UTC for ModifyDate
        "imageWidth": 1920,
        "imageHeight": 1080,
        "geoData": {
            "latitude": "12 deg 6' 43.56\" S",
            "longitude": "76 deg 52' 25.32\" W",
            "altitude": "370.773 m"
        }
    }

    # Mock exiftool calls
    mock_subprocess.return_value = MagicMock()

    # Act: set metadata
    set_exif_metadata(str(mov_path), metadata)

    # Assert: For this test, just check that the function ran without error
    assert True
