"""myapp package: small example function and version."""

__version__ = "0.1.0"

def greet(name: str) -> str:
    """Return a friendly greeting for `name`."""
    return f"Hello, {name}!"


from myapp.image import cut_image, cut_image_and_save
from myapp.recognition import detect_objects, print_detection_results

__all__ = [
    "greet",
    "cut_image",
    "cut_image_and_save",
    "detect_objects",
    "print_detection_results",
    "__version__",
]
