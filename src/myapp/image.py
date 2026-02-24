"""Image processing utilities for cutting/splitting images."""

from pathlib import Path
from PIL import Image
from typing import List, Tuple


def cut_image(image_path: str, rows: int = 2, cols: int = 2) -> List[Image.Image]:
    """
    Cut an image into a grid of smaller images.
    
    Args:
        image_path: Path to the image file
        rows: Number of rows to divide the image into
        cols: Number of columns to divide the image into
    
    Returns:
        List of PIL Image objects containing the cut pieces
    
    Raises:
        FileNotFoundError: If the image file doesn't exist
        ValueError: If rows or cols is less than 1
    """
    if rows < 1 or cols < 1:
        raise ValueError("rows and cols must be at least 1")
    
    image_path = Path(image_path)
    if not image_path.exists():
        raise FileNotFoundError(f"Image file not found: {image_path}")
    
    img = Image.open(image_path)
    width, height = img.size
    
    piece_width = width // cols
    piece_height = height // rows
    
    pieces = []
    for row in range(rows):
        for col in range(cols):
            left = col * piece_width
            top = row * piece_height
            right = left + piece_width
            bottom = top + piece_height
            
            # Handle edge cases for the last row/column
            if col == cols - 1:
                right = width
            if row == rows - 1:
                bottom = height
            
            piece = img.crop((left, top, right, bottom))
            pieces.append(piece)
    
    return pieces


def cut_image_and_save(
    image_path: str,
    output_dir: str,
    rows: int = 2,
    cols: int = 2,
    prefix: str = "piece"
) -> List[str]:
    """
    Cut an image into pieces and save them to disk.
    
    Args:
        image_path: Path to the image file
        output_dir: Directory to save the cut pieces
        rows: Number of rows to divide the image into
        cols: Number of columns to divide the image into
        prefix: Prefix for the output filenames
    
    Returns:
        List of paths to the saved image pieces
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    pieces = cut_image(image_path, rows, cols)
    
    # Get the original image format
    original_img = Image.open(image_path)
    ext = original_img.format or "PNG"
    ext = ext.lower()
    
    saved_paths = []
    for i, piece in enumerate(pieces):
        filename = f"{prefix}_{i}.{ext}"
        filepath = output_path / filename
        piece.save(str(filepath))
        saved_paths.append(str(filepath))
    
    return saved_paths
