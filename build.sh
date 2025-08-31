#!/bin/bash
# Drive2iCloud Cross-Platform Build Script
# Creates installable packages for all supported platforms

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Project configuration
PROJECT_NAME="drive2icloud"
FORMAL_NAME="drive2icloud"
VERSION="0.0.1"
BUNDLE_ID="com.example.drive2icloud"

# Function to show usage
show_usage() {
    echo -e "${BLUE}${FORMAL_NAME} - Cross-Platform Build Script${NC}"
    echo -e "${CYAN}Version: ${VERSION}${NC}"
    echo ""
    echo "Usage: $0 [platform] [command]"
    echo ""
    echo "Platforms:"
    echo "  macos     - macOS application (.app)"
    echo "  windows   - Windows executable (.msi)"
    echo "  linux     - Linux AppImage"
    echo "  android   - Android APK"
    echo "  ios       - iOS app (requires macOS)"
    echo "  all       - Build for all platforms"
    echo ""
    echo "Commands:"
    echo "  build     - Build the application"
    echo "  run       - Run the built application"
    echo "  package   - Create distributable package"
    echo "  clean     - Clean build artifacts"
    echo "  status    - Show build status"
    echo ""
    echo "Examples:"
    echo "  $0 macos build"
    echo "  $0 windows package"
    echo "  $0 all build"
    echo "  $0 linux run"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check platform compatibility
check_platform() {
    local platform=$1

    case $platform in
        "macos")
            if [[ "$OSTYPE" != "darwin"* ]]; then
                echo -e "${YELLOW}Warning: Building macOS app on non-macOS system${NC}"
            fi
            ;;
        "ios")
            if [[ "$OSTYPE" != "darwin"* ]]; then
                echo -e "${RED}Error: iOS builds require macOS${NC}"
                exit 1
            fi
            ;;
        "windows")
            if ! command_exists "wine"; then
                echo -e "${YELLOW}Warning: Windows builds work better with Wine installed${NC}"
            fi
            ;;
    esac
}

# Function to build for macOS
build_macos() {
    echo -e "${BLUE}Building macOS application...${NC}"

    # Check if we're on macOS
    if [[ "$OSTYPE" != "darwin"* ]]; then
        echo -e "${YELLOW}Warning: Cross-compiling macOS app${NC}"
    fi

    # Build the app
    briefcase build macOS

    # Check if build was successful
    if [ -d "build/drive2icloud/macos/app" ]; then
        echo -e "${GREEN}macOS app built successfully!${NC}"
        echo -e "${CYAN}App location: build/drive2icloud/macos/app/${PROJECT_NAME}.app${NC}"
    else
        echo -e "${RED}macOS build failed${NC}"
        exit 1
    fi
}

# Function to package for macOS
package_macos() {
    echo -e "${BLUE}Creating macOS DMG package...${NC}"

    # Check if app exists
    if [ ! -d "build/drive2icloud/macos/app" ]; then
        echo -e "${RED}Error: macOS app not found. Run '$0 macos build' first.${NC}"
        exit 1
    fi

    # Create DMG package with ad-hoc signing
    echo "1" | briefcase package macOS

    # Rename the DMG to use consistent naming
    if [ -f "dist/drive2icloud-${VERSION}.dmg" ]; then
        mv "dist/drive2icloud-${VERSION}.dmg" "dist/${PROJECT_NAME}-${VERSION}.dmg"
        echo -e "${GREEN}macOS DMG created successfully!${NC}"
        echo -e "${CYAN}Output: dist/${PROJECT_NAME}-${VERSION}.dmg${NC}"
        echo -e "${CYAN}Size: $(ls -lh "dist/${PROJECT_NAME}-${VERSION}.dmg" | awk '{print $5}')${NC}"
    else
        echo -e "${RED}DMG creation failed${NC}"
        exit 1
    fi
}

# Function to build for Windows
build_windows() {
    echo -e "${BLUE}Building Windows application...${NC}"

    # Build the app
    briefcase build windows

    # Create MSI installer if successful
    if [ -d "build/drive2icloud/windows" ]; then
        echo -e "${GREEN}Creating Windows MSI installer...${NC}"
        briefcase package windows
        echo -e "${GREEN}Windows build complete!${NC}"
        echo -e "${CYAN}Output: dist/${PROJECT_NAME}-${VERSION}.msi${NC}"
    else
        echo -e "${RED}Windows build failed${NC}"
        exit 1
    fi
}

# Function to build for Linux
build_linux() {
    echo -e "${BLUE}Building Linux application...${NC}"

    # Build the app
    briefcase build linux

    # Create AppImage if successful
    if [ -d "build/drive2icloud/linux" ]; then
        echo -e "${GREEN}Creating Linux AppImage...${NC}"
        briefcase package linux
        echo -e "${GREEN}Linux build complete!${NC}"
        echo -e "${CYAN}Output: dist/${PROJECT_NAME}-${VERSION}.AppImage${NC}"
    else
        echo -e "${RED}Linux build failed${NC}"
        exit 1
    fi
}

# Function to build for Android
build_android() {
    echo -e "${BLUE}Building Android application...${NC}"

    # Check if Android SDK is available
    if ! command_exists "adb" && ! command_exists "android"; then
        echo -e "${YELLOW}Warning: Android SDK tools not found${NC}"
        echo -e "${YELLOW}Install Android SDK for better Android support${NC}"
    fi

    # Build the app
    briefcase build android

    # Create APK if successful
    if [ -d "build/drive2icloud/android" ]; then
        echo -e "${GREEN}Creating Android APK...${NC}"
        briefcase package android
        echo -e "${GREEN}Android build complete!${NC}"
        echo -e "${CYAN}Output: dist/${PROJECT_NAME}-${VERSION}.apk${NC}"
    else
        echo -e "${RED}Android build failed${NC}"
        exit 1
    fi
}

# Function to build for iOS
build_ios() {
    echo -e "${BLUE}Building iOS application...${NC}"

    # Verify we're on macOS
    if [[ "$OSTYPE" != "darwin"* ]]; then
        echo -e "${RED}Error: iOS builds require macOS and Xcode${NC}"
        exit 1
    fi

    # Check for Xcode
    if ! command_exists "xcodebuild"; then
        echo -e "${RED}Error: Xcode is required for iOS builds${NC}"
        exit 1
    fi

    # Build the app
    briefcase build iOS

    # Create IPA if successful
    if [ -d "build/drive2icloud/iOS" ]; then
        echo -e "${GREEN}Creating iOS IPA...${NC}"
        briefcase package iOS
        echo -e "${GREEN}iOS build complete!${NC}"
        echo -e "${CYAN}Output: dist/${PROJECT_NAME}-${VERSION}.ipa${NC}"
    else
        echo -e "${RED}iOS build failed${NC}"
        exit 1
    fi
}

# Function to build for all platforms
build_all() {
    echo -e "${PURPLE}Building for all platforms...${NC}"

    # Determine which platforms to build based on current OS
    if [[ "$OSTYPE" == "darwin"* ]]; then
        echo -e "${CYAN}macOS detected - building macOS, iOS, Android, Windows, Linux${NC}"
        build_macos
        build_ios
        build_android
        build_windows
        build_linux
    elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
        echo -e "${CYAN}Windows detected - building Windows, Android, Linux${NC}"
        build_windows
        build_android
        build_linux
    else
        echo -e "${CYAN}Linux detected - building Linux, Android, Windows${NC}"
        build_linux
        build_android
        build_windows
    fi

    echo -e "${GREEN}All platform builds complete!${NC}"
}

# Function to run the built application
run_app() {
    local platform=$1

    case $platform in
        "macos")
            if [[ "$OSTYPE" == "darwin"* ]]; then
                echo -e "${GREEN}Running macOS app...${NC}"
                open "macOS/${PROJECT_NAME}.app"
            else
                echo -e "${YELLOW}Cannot run macOS app on this system${NC}"
            fi
            ;;
        "windows")
            if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
                echo -e "${GREEN}Running Windows app...${NC}"
                "./windows/${PROJECT_NAME}.exe"
            else
                echo -e "${YELLOW}Cannot run Windows app on this system${NC}"
            fi
            ;;
        "linux")
            if [[ "$OSTYPE" == "linux-gnu"* ]]; then
                echo -e "${GREEN}Running Linux app...${NC}"
                "./linux/${PROJECT_NAME}"
            else
                echo -e "${YELLOW}Cannot run Linux app on this system${NC}"
            fi
            ;;
        *)
            echo -e "${YELLOW}Run functionality not available for $platform${NC}"
            ;;
    esac
}

# Function to clean build artifacts
clean_builds() {
    echo -e "${BLUE}Cleaning build artifacts...${NC}"

    # Remove build directories
    rm -rf macOS windows linux android iOS
    rm -rf build dist *.egg-info

    echo -e "${GREEN}Clean complete!${NC}"
}

# Function to show build status
show_status() {
    echo -e "${BLUE}Build Status for ${FORMAL_NAME}${NC}"
    echo -e "${CYAN}Version: ${VERSION}${NC}"
    echo ""

    # Check dist directory for packaged files
    if [ -d "dist" ]; then
        echo -e "${GREEN}Distribution files in dist/:${NC}"
        ls -la dist/ | grep -E "\.dmg$|\.msi$|\.AppImage$|\.apk$|\.ipa$" | while read -r line; do
            echo -e "  ${CYAN}$line${NC}"
        done
    else
        echo -e "${YELLOW}No dist directory found${NC}"
    fi

    echo ""
    echo -e "${PURPLE}To build all platforms: $0 all build${NC}"
    echo -e "${PURPLE}To package all platforms: $0 all package${NC}"
}

# Main script logic
platform=${1:-help}
command=${2:-build}

case $platform in
    "macos")
        check_platform "macos"
        case $command in
            "build") build_macos ;;
            "run") run_app "macos" ;;
            "package") package_macos ;;
            "clean") clean_builds ;;
            *) echo -e "${RED}Unknown command: $command${NC}"; show_usage ;;
        esac
        ;;
    "windows")
        check_platform "windows"
        case $command in
            "build") build_windows ;;
            "run") run_app "windows" ;;
            "package") briefcase package windows ;;
            "clean") clean_builds ;;
            *) echo -e "${RED}Unknown command: $command${NC}"; show_usage ;;
        esac
        ;;
    "linux")
        check_platform "linux"
        case $command in
            "build") build_linux ;;
            "run") run_app "linux" ;;
            "package") briefcase package linux ;;
            "clean") clean_builds ;;
            *) echo -e "${RED}Unknown command: $command${NC}"; show_usage ;;
        esac
        ;;
    "android")
        check_platform "android"
        case $command in
            "build") build_android ;;
            "run") run_app "android" ;;
            "package") briefcase package android ;;
            "clean") clean_builds ;;
            *) echo -e "${RED}Unknown command: $command${NC}"; show_usage ;;
        esac
        ;;
    "ios")
        check_platform "ios"
        case $command in
            "build") build_ios ;;
            "run") run_app "ios" ;;
            "package") briefcase package iOS ;;
            "clean") clean_builds ;;
            *) echo -e "${RED}Unknown command: $command${NC}"; show_usage ;;
        esac
        ;;
    "all")
        case $command in
            "build") build_all ;;
            "clean") clean_builds ;;
            "status") show_status ;;
            *) echo -e "${RED}Unknown command: $command${NC}"; show_usage ;;
        esac
        ;;
    "status")
        show_status
        ;;
    "help"|*)
        show_usage
        ;;
esac
