"""Image recognition module for object detection and image analysis."""

from pathlib import Path
from typing import List, Dict, Any
from PIL import Image

try:
    from transformers import pipeline
except ImportError:
    raise ImportError("transformers library is required. Install with: pip install transformers torch")


def detect_objects(image_path: str, confidence_threshold: float = 0.5) -> Dict[str, Any]:
    """
    Detect objects in an image using a pretrained DETR model.
    
    Args:
        image_path: Path to the image file
        confidence_threshold: Minimum confidence score for detection (0.0 to 1.0)
    
    Returns:
        Dictionary containing:
        - 'detections': List of detected objects with labels and confidence scores
        - 'image_info': Information about the image
        - 'count': Total number of detections
    
    Raises:
        FileNotFoundError: If the image file doesn't exist
        ValueError: If confidence_threshold is not between 0 and 1
    """
    if confidence_threshold < 0 or confidence_threshold > 1:
        raise ValueError("confidence_threshold must be between 0 and 1")
    
    image_path = Path(image_path)
    if not image_path.exists():
        raise FileNotFoundError(f"Image file not found: {image_path}")
    
    # Open image to get info
    img = Image.open(image_path)
    image_info = {
        "filename": image_path.name,
        "size": img.size,
        "format": img.format,
    }
    
    # Load the object detection pipeline
    print(f"Loading object detection model... (this may take a moment on first run)")
    detector = pipeline("object-detection", model="facebook/detr-resnet-50")
    
    # Run detection
    print(f"Detecting objects in {image_path.name}...")
    results = detector(str(image_path))
    
    # Filter by confidence threshold
    detections = [
        {
            "label": item["label"],
            "confidence": round(item["score"], 4),
            "box": item.get("box", {})
        }
        for item in results
        if item["score"] >= confidence_threshold
    ]
    
    # Count objects by label
    label_counts = {}
    for detection in detections:
        label = detection["label"]
        label_counts[label] = label_counts.get(label, 0) + 1
    
    return {
        "detections": detections,
        "image_info": image_info,
        "count": len(detections),
        "label_counts": label_counts,
    }


def print_detection_results(results: Dict[str, Any]) -> None:
    """
    Pretty print object detection results.
    
    Args:
        results: Dictionary returned from detect_objects()
    """
    info = results["image_info"]
    print(f"\n=== Object Detection Results ===")
    print(f"Image: {info['filename']}")
    print(f"Size: {info['size'][0]}x{info['size'][1]} pixels")
    print(f"Format: {info['format']}")
    print(f"\nObjects Found: {results['count']}")
    
    if results['count'] > 0:
        print("\nDetected Objects:")
        print("-" * 50)
        
        # Print detections grouped by label
        for label, count in results['label_counts'].items():
            print(f"  {label}: {count}")
        
        print("\nDetailed Detections:")
        print("-" * 50)
        for i, detection in enumerate(results['detections'], 1):
            print(f"  {i}. {detection['label']}")
            print(f"     Confidence: {detection['confidence']:.1%}")
            if detection['box']:
                box = detection['box']
                print(f"     Location: x1={box.get('x1', 'N/A')}, y1={box.get('y1', 'N/A')}, "
                      f"x2={box.get('x2', 'N/A')}, y2={box.get('y2', 'N/A')}")
    else:
        print("No objects detected with the specified confidence threshold.")
