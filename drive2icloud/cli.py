#!/usr/bin/env python3
"""
CLI for Google Photos metadata migration tool
"""

import os
from set_metadata_google import process_directory, DEBUG

def main():
    print("Google Photos Metadata Migration Tool")
    print("=" * 40)
    
    # Prompt for input directory
    while True:
        input_dir = input("Enter input directory (containing Google Takeout files): ").strip()
        if os.path.isdir(input_dir):
            break
        print("Invalid directory. Please enter a valid path.")
    
    # Prompt for output directory
    output_dir = input("Enter output directory (press Enter for default 'output'): ").strip()
    if not output_dir:
        output_dir = None
    
    # Prompt for shouldRename
    shouldRename_input = input("Rename files to IMG_XXXX format? (y/n, default: y): ").strip().lower()
    shouldRename = shouldRename_input not in ['n', 'no', 'false']
    
    # Prompt for flat output
    flatOutput_input = input("Flatten directory structure? (y/n, default: n): ").strip().lower()
    flatOutput = flatOutput_input in ['y', 'yes', 'true']
    
    # Prompt for file types to process
    while True:
        file_types_input = input("Process file types (images/videos/all, default: all): ").strip().lower()
        if file_types_input in ['', 'all', 'a', 'images', 'i', 'videos', 'v']:
            if file_types_input in ['', 'all', 'a']:
                file_types = 'all'
            elif file_types_input in ['images', 'i']:
                file_types = 'images'
            else:  # videos or v
                file_types = 'videos'
            break
        print("Invalid option. Please enter: images/i, videos/v, or all/a (default: all)")
    
    if DEBUG:
        print(f"\nProcessing files from: {input_dir}")
        print(f"Output will be saved to: {output_dir or 'output'}")
        print(f"Rename files: {'Yes' if shouldRename else 'No'}")
        print(f"Flatten structure: {'Yes' if flatOutput else 'No'}")
        print(f"File types: {file_types}")
        print("\nStarting processing...")
    
    # Process the directory
    process_directory(input_dir, output_dir, shouldRename, flatOutput, file_types)
    
    if DEBUG:
        print("\nProcessing completed!")

if __name__ == "__main__":
    main()
