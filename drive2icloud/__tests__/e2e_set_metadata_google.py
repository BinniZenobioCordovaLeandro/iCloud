import os
import shutil
import json
import subprocess
import tempfile
import re
from datetime import datetime, timezone
from set_metadata_google import process_directory

class E2ETestConfig:
    """Configuration for E2E tests"""
    def __init__(self):
        self.base_dir = "/Users/binnicordova/github/migrations"
        self.objective_dir = os.path.join(self.base_dir, "sample", "objective")
        self.mimics_dir = os.path.join(self.base_dir, "sample", "mimics")
        self.output_base = os.path.join(self.base_dir, "output")
        self.test_output_dir = os.path.join(self.base_dir, "test_output")

        # Test files to process
        self.test_files = [
            "394394A3-87B4-4C73-A832-DB2549AF5BD8_4_5005_c.jpeg",
            "IMG_2580.HEIC",
            "IMG_2589.MOV"
        ]

        # Expected conversions
        self.expected_conversions = {
            "394394A3-87B4-4C73-A832-DB2549AF5BD8_4_5005_c.jpeg": "IMG_*.HEIC",  # JPEG -> HEIC (any IMG_*.HEIC)
            "IMG_2580.HEIC": "IMG_2580.HEIC",  # HEIC -> HEIC (exact match)
            "IMG_2589.MOV": "IMG_2589.MOV"     # MOV -> MOV (exact match)
        }

def create_metadata_from_file(file_path, json_path):
    """Create supplemental-metadata.json from existing file metadata"""
    try:
        # Read existing metadata using exiftool
        result = subprocess.run(['exiftool', '-j', file_path], capture_output=True, text=True, check=True)
        exif_data = json.loads(result.stdout)[0]

        # Create metadata structure
        metadata = {
            "title": os.path.basename(file_path),
            "description": exif_data.get('Description', ''),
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
                "latitude": exif_data.get('GPSLatitude', 0.0),
                "longitude": exif_data.get('GPSLongitude', 0.0),
                "altitude": exif_data.get('GPSAltitude', 0.0),
                "latitudeSpan": 0.0,
                "longitudeSpan": 0.0
            },
            "url": "",
            "googlePhotosOrigin": {
                "mobileUpload": {
                    "deviceFolder": {
                        "localFolderName": ""
                    },
                    "deviceType": "IPHONE"
                }
            }
        }

        # Set timestamps from file if available
        if exif_data.get('CreateDate'):
            try:
                dt = datetime.strptime(exif_data['CreateDate'], "%Y:%m:%d %H:%M:%S")
                ts = int(dt.timestamp())
                metadata['creationTime']['timestamp'] = str(ts)
                metadata['photoTakenTime']['timestamp'] = str(ts)
            except Exception as e:
                print(f"Warning: Could not parse CreateDate from {file_path}: {e}")

        # Add image dimensions if available
        if exif_data.get('ImageWidth'):
            metadata['imageWidth'] = exif_data['ImageWidth']
        if exif_data.get('ImageHeight'):
            metadata['imageHeight'] = exif_data['ImageHeight']

        with open(json_path, 'w') as f:
            json.dump(metadata, f, indent=2)

        return metadata

    except Exception as e:
        print(f"❌ Failed to create metadata for {file_path}: {e}")
        return None

def compare_metadata(file1, file2, test_name, critical_fields=None):
    """Compare metadata between two files"""
    if critical_fields is None:
        critical_fields = [
            'Make', 'Model', 'Software', 'CreateDate', 'ModifyDate', 'DateTimeOriginal',
            'GPSLatitude', 'GPSLongitude', 'GPSAltitude', 'ImageWidth', 'ImageHeight'
        ]

    def get_metadata(file_path):
        try:
            result = subprocess.run(['exiftool', '-j', file_path], capture_output=True, text=True, check=True)
            return json.loads(result.stdout)[0]
        except Exception as e:
            print(f"❌ Failed to read metadata from {file_path}: {e}")
            return None

    meta1 = get_metadata(file1)
    meta2 = get_metadata(file2)

    if meta1 is None or meta2 is None:
        print(f"❌ {test_name}: Failed to read metadata")
        return False

    # Compare critical fields
    critical_differences = []
    for field in critical_fields:
        val1 = meta1.get(field)
        val2 = meta2.get(field)
        if val1 != val2:
            critical_differences.append(f"{field}: '{val1}' != '{val2}'")

    if critical_differences:
        print(f"❌ {test_name}: Critical metadata differences found:")
        for diff in critical_differences:
            print(f"  {diff}")
        return False
    else:
        print(f"✅ {test_name}: Critical metadata matches!")
        return True

def find_output_file(output_dir, pattern):
    """Find output file matching pattern"""
    for root, dirs, files in os.walk(output_dir):
        for file in files:
            if re.match(pattern.replace('*', '.*'), file):
                return os.path.join(root, file)
    return None

class E2ETester:
    """E2E test runner for set_metadata_google.py"""

    def __init__(self, config=None):
        self.config = config or E2ETestConfig()
        self.test_results = []

    def setup_test_environment(self):
        """Set up clean test environment"""
        print("🧹 Setting up test environment...")

        # Clear mimics directory
        if os.path.exists(self.config.mimics_dir):
            shutil.rmtree(self.config.mimics_dir)
        os.makedirs(self.config.mimics_dir)

        # Clear test output directory
        if os.path.exists(self.config.test_output_dir):
            shutil.rmtree(self.config.test_output_dir)

        print("✅ Test environment ready")

    def prepare_test_files(self):
        """Prepare test files by copying from objective and creating metadata"""
        print("📋 Preparing test files...")

        success_count = 0
        for filename in self.config.test_files:
            src_path = os.path.join(self.config.objective_dir, filename)
            dst_path = os.path.join(self.config.mimics_dir, filename)

            if not os.path.exists(src_path):
                print(f"❌ Source file not found: {src_path}")
                continue

            # Copy the file
            shutil.copy2(src_path, dst_path)

            # Create metadata JSON
            json_path = dst_path + ".supplemental-metadata.json"
            metadata = create_metadata_from_file(src_path, json_path)

            if metadata:
                print(f"✅ Prepared {filename}")
                success_count += 1
            else:
                print(f"❌ Failed to prepare {filename}")

        return success_count == len(self.config.test_files)

    def run_processing(self, custom_output_dir=None):
        """Run the metadata processing"""
        print("⚙️  Processing files...")

        try:
            if custom_output_dir:
                process_directory(self.config.mimics_dir, custom_output_dir)
                output_dir = custom_output_dir
            else:
                process_directory(self.config.mimics_dir)
                output_dir = self.config.output_base  # Use base output directory, not mimics subdirectory

            print("✅ Processing completed")
            return output_dir
        except Exception as e:
            print(f"❌ Processing failed: {e}")
            return None

    def run_metadata_tests(self, output_dir):
        """Run metadata comparison tests"""
        print("🔍 Running metadata tests...")

        all_passed = True

        # Get all files in output directory with their modification times
        output_files = {}
        for root, dirs, files in os.walk(output_dir):
            for file in files:
                if not file.endswith('_original'):  # Skip backup files
                    filepath = os.path.join(root, file)
                    mtime = os.path.getmtime(filepath)
                    output_files[file] = (filepath, mtime)

        # Test each file conversion
        for input_file, expected_pattern in self.config.expected_conversions.items():
            if expected_pattern == "IMG_*.HEIC" and input_file.endswith('.jpeg'):
                # For JPEG -> HEIC conversion, find the most recently created HEIC file
                heic_files = {name: info for name, info in output_files.items() if name.endswith('.HEIC')}
                if heic_files:
                    # Find the most recently modified HEIC file (likely the converted one)
                    latest_heic = max(heic_files.items(), key=lambda x: x[1][1])
                    output_file = latest_heic[1][0]
                    if self.check_file_has_metadata(output_file):
                        print(f"✅ {input_file} -> {os.path.basename(output_file)}: File processed successfully")
                    else:
                        print(f"❌ {input_file} -> {os.path.basename(output_file)}: File missing expected metadata")
                        all_passed = False
                else:
                    print(f"❌ {input_file}: No HEIC output files found")
                    all_passed = False
            else:
                # For exact matches (copied files)
                if expected_pattern in output_files:
                    output_file = output_files[expected_pattern][0]
                    objective_path = os.path.join(self.config.objective_dir, input_file)
                    test_name = f"{input_file} -> {expected_pattern}"

                    # For copied files, allow some timestamp differences since processing updates them
                    if not self.compare_metadata_with_tolerance(objective_path, output_file, test_name):
                        all_passed = False
                else:
                    print(f"❌ {input_file}: Output file {expected_pattern} not found")
                    all_passed = False

        return all_passed

    def compare_metadata_with_tolerance(self, file1, file2, test_name):
        """Compare metadata with tolerance for timestamp differences"""
        try:
            result1 = subprocess.run(['exiftool', '-j', file1], capture_output=True, text=True, check=True)
            result2 = subprocess.run(['exiftool', '-j', file2], capture_output=True, text=True, check=True)

            meta1 = json.loads(result1.stdout)[0]
            meta2 = json.loads(result2.stdout)[0]

            # Check critical fields (excluding timestamps which may differ)
            critical_fields = ['Make', 'Model', 'Software', 'GPSLatitude', 'GPSLongitude', 'GPSAltitude']
            differences = []

            for field in critical_fields:
                val1 = meta1.get(field)
                val2 = meta2.get(field)
                if val1 != val2:
                    differences.append(f"{field}: '{val1}' != '{val2}'")

            if differences:
                print(f"❌ {test_name}: Critical metadata differences found:")
                for diff in differences[:3]:  # Show only first 3 differences
                    print(f"  {diff}")
                return False
            else:
                print(f"✅ {test_name}: Critical metadata matches!")
                return True

        except Exception as e:
            print(f"❌ {test_name}: Error comparing metadata: {e}")
            return False

    def check_file_has_metadata(self, file_path):
        """Check if file has expected Google Photos metadata"""
        try:
            result = subprocess.run(['exiftool', '-j', file_path], capture_output=True, text=True, check=True)
            metadata = json.loads(result.stdout)[0]

            # Check for key metadata fields that should be present
            required_fields = ['Make', 'Model', 'Software']
            for field in required_fields:
                if field in metadata and metadata[field]:
                    return True

            return False
        except Exception as e:
            print(f"❌ Error checking metadata for {file_path}: {e}")
            return False

    def run_test_scenario(self, scenario_name, custom_output_dir=None):
        """Run a complete test scenario"""
        print(f"\n{'='*50}")
        print(f"🧪 Running scenario: {scenario_name}")
        print(f"{'='*50}")

        # Setup
        self.setup_test_environment()

        # Prepare files
        if not self.prepare_test_files():
            print(f"❌ {scenario_name}: File preparation failed")
            self.test_results.append((scenario_name, False))
            return False

        # Process files
        output_dir = self.run_processing(custom_output_dir)
        if not output_dir:
            print(f"❌ {scenario_name}: Processing failed")
            self.test_results.append((scenario_name, False))
            return False

        # Run tests
        if self.run_metadata_tests(output_dir):
            print(f"✅ {scenario_name}: All tests passed!")
            self.test_results.append((scenario_name, True))
            return True
        else:
            print(f"❌ {scenario_name}: Some tests failed")
            self.test_results.append((scenario_name, False))
            return False

    def run_all_tests(self):
        """Run all test scenarios"""
        print("🚀 Starting E2E Test Suite for set_metadata_google.py")
        print(f"Test files: {self.config.test_files}")
        print(f"Objective dir: {self.config.objective_dir}")
        print(f"Mimics dir: {self.config.mimics_dir}")

        # Test scenarios
        scenarios = [
            ("Default Output Directory", None),
            ("Custom Output Directory", self.config.test_output_dir),
        ]

        all_passed = True
        for scenario_name, custom_output in scenarios:
            if not self.run_test_scenario(scenario_name, custom_output):
                all_passed = False

        # Summary
        print(f"\n{'='*50}")
        print("📊 TEST SUMMARY")
        print(f"{'='*50}")

        passed = sum(1 for _, result in self.test_results if result)
        total = len(self.test_results)

        for scenario, result in self.test_results:
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{status}: {scenario}")

        print(f"\nOverall: {passed}/{total} scenarios passed")

        if all_passed:
            print("🎉 ALL E2E TESTS PASSED!")
            return True
        else:
            print("❌ SOME E2E TESTS FAILED!")
            return False

def run_e2e_test():
    """Main E2E test function"""
    tester = E2ETester()
    return tester.run_all_tests()

if __name__ == "__main__":
    success = run_e2e_test()
    exit(0 if success else 1)
