"""Command-line entry for myapp."""

from __future__ import annotations

import argparse
from pathlib import Path
from . import greet, cut_image_and_save, detect_objects, print_detection_results


def detect_objects_interactive() -> None:
    """Interactive dialog to detect objects in an image."""
    print("\n=== Object Detection ===\n")
    
    # Prompt for image file path
    while True:
        image_path = input("Enter the path to the image file: ").strip()
        if not image_path:
            print("Error: Please provide a file path.")
            continue
        
        if not Path(image_path).exists():
            print(f"Error: File not found: {image_path}")
            continue
        
        break
    
    # Prompt for confidence threshold
    while True:
        try:
            conf_input = input("Enter confidence threshold (0.0-1.0) [default: 0.5]: ").strip()
            confidence = float(conf_input) if conf_input else 0.5
            if confidence < 0 or confidence > 1:
                print("Error: Confidence must be between 0.0 and 1.0.")
                continue
            break
        except ValueError:
            print("Error: Please enter a valid number.")
    
    # Perform object detection
    try:
        results = detect_objects(image_path, confidence_threshold=confidence)
        print_detection_results(results)
    except Exception as e:
        print(f"\nError: {e}")


def cut_image_interactive() -> None:
    """Interactive dialog to cut an image into pieces."""
    print("\n=== Image Cutter ===\n")
    
    # Prompt for image file path
    while True:
        image_path = input("Enter the path to the image file: ").strip()
        if not image_path:
            print("Error: Please provide a file path.")
            continue
        
        if not Path(image_path).exists():
            print(f"Error: File not found: {image_path}")
            continue
        
        break
    
    # Prompt for number of rows
    while True:
        try:
            rows_input = input("Enter the number of rows to divide the image [default: 2]: ").strip()
            rows = int(rows_input) if rows_input else 2
            if rows < 1:
                print("Error: Rows must be at least 1.")
                continue
            break
        except ValueError:
            print("Error: Please enter a valid number.")
    
    # Prompt for number of columns
    while True:
        try:
            cols_input = input("Enter the number of columns to divide the image [default: 2]: ").strip()
            cols = int(cols_input) if cols_input else 2
            if cols < 1:
                print("Error: Columns must be at least 1.")
                continue
            break
        except ValueError:
            print("Error: Please enter a valid number.")
    
    # Prompt for output directory
    output_dir = input("Enter the output directory [default: ./output]: ").strip()
    if not output_dir:
        output_dir = "./output"
    
    # Perform the cutting and saving
    try:
        print(f"\nCutting image into {rows}x{cols} pieces...")
        saved_paths = cut_image_and_save(
            image_path,
            output_dir,
            rows=rows,
            cols=cols,
            prefix="piece"
        )
        
        print(f"\n✓ Successfully saved {len(saved_paths)} image pieces to {output_dir}")
        for path in saved_paths:
            print(f"  - {path}")
    except Exception as e:
        print(f"\nError: {e}")


def main() -> None:
    p = argparse.ArgumentParser(prog="myapp")
    subparsers = p.add_subparsers(dest="command", help="Available commands")
    
    # Greet command
    greet_parser = subparsers.add_parser("greet", help="Greet someone")
    greet_parser.add_argument("name", nargs="?", default="World", help="Name to greet")
    
    # Cut image command
    subparsers.add_parser("cut", help="Cut an image into pieces (interactive)")
    
    # Detect objects command
    subparsers.add_parser("detect", help="Detect objects in an image (interactive)")
    
    args = p.parse_args()
    
    if args.command == "cut":
        cut_image_interactive()
    elif args.command == "detect":
        detect_objects_interactive()
    elif args.command == "greet" or args.command is None:
        # Default to greet if no command or greet command specified
        name = args.name if hasattr(args, "name") else "World"
        print(greet(name))


if __name__ == "__main__":
    main()
