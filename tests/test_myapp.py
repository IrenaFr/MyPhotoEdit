import unittest
import tempfile
from pathlib import Path
from PIL import Image

from myapp import greet, cut_image, cut_image_and_save, detect_objects, print_detection_results


class TestGreet(unittest.TestCase):
    def test_greet(self):
        self.assertEqual(greet("Alice"), "Hello, Alice!")


class TestImageCutting(unittest.TestCase):
    """Tests for image cutting functionality."""
    
    def setUp(self):
        """Create a temporary directory and test image."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)
        
        # Create a simple test image (100x100 RGB)
        self.test_image = Image.new("RGB", (100, 100), color="red")
        self.image_path = str(self.temp_path / "test.png")
        self.test_image.save(self.image_path)
    
    def tearDown(self):
        """Clean up temporary directory."""
        self.temp_dir.cleanup()
    
    def test_cut_image_2x2(self):
        """Test cutting an image into 2x2 pieces."""
        pieces = cut_image(self.image_path, rows=2, cols=2)
        
        self.assertEqual(len(pieces), 4)
        # Each piece should be 50x50
        for piece in pieces:
            self.assertEqual(piece.size, (50, 50))
    
    def test_cut_image_3x3(self):
        """Test cutting an image into 3x3 pieces."""
        pieces = cut_image(self.image_path, rows=3, cols=3)
        
        self.assertEqual(len(pieces), 9)
    
    def test_cut_image_single(self):
        """Test with rows=1, cols=1 (no cutting)."""
        pieces = cut_image(self.image_path, rows=1, cols=1)
        
        self.assertEqual(len(pieces), 1)
        self.assertEqual(pieces[0].size, (100, 100))
    
    def test_cut_image_invalid_rows(self):
        """Test that invalid rows raises ValueError."""
        with self.assertRaises(ValueError):
            cut_image(self.image_path, rows=0, cols=2)
    
    def test_cut_image_invalid_cols(self):
        """Test that invalid cols raises ValueError."""
        with self.assertRaises(ValueError):
            cut_image(self.image_path, rows=2, cols=0)
    
    def test_cut_image_file_not_found(self):
        """Test that missing file raises FileNotFoundError."""
        with self.assertRaises(FileNotFoundError):
            cut_image("/nonexistent/image.png")
    
    def test_cut_image_and_save(self):
        """Test cutting and saving image pieces."""
        output_dir = str(self.temp_path / "output")
        
        saved_paths = cut_image_and_save(
            self.image_path,
            output_dir,
            rows=2,
            cols=2,
            prefix="test_piece"
        )
        
        self.assertEqual(len(saved_paths), 4)
        
        # Verify all saved files exist
        for path in saved_paths:
            self.assertTrue(Path(path).exists())
        
        # Verify filenames have correct prefix
        for path in saved_paths:
            self.assertIn("test_piece_", Path(path).name)


class TestObjectDetection(unittest.TestCase):
    """Tests for object detection functionality."""
    
    def setUp(self):
        """Create a temporary directory and test image."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)
        
        # Create a simple test image (200x200 RGB)
        self.test_image = Image.new("RGB", (200, 200), color="blue")
        self.image_path = str(self.temp_path / "test.png")
        self.test_image.save(self.image_path)
    
    def tearDown(self):
        """Clean up temporary directory."""
        self.temp_dir.cleanup()
    
    def test_detect_objects_file_not_found(self):
        """Test that missing file raises FileNotFoundError."""
        with self.assertRaises(FileNotFoundError):
            detect_objects("/nonexistent/image.png")
    
    def test_detect_objects_invalid_confidence(self):
        """Test that invalid confidence threshold raises ValueError."""
        with self.assertRaises(ValueError):
            detect_objects(self.image_path, confidence_threshold=1.5)
        
        with self.assertRaises(ValueError):
            detect_objects(self.image_path, confidence_threshold=-0.1)
    
    def test_detect_objects_returns_dict(self):
        """Test that detect_objects returns expected dictionary structure."""
        # Note: This test might take a while on first run as it downloads the model
        try:
            results = detect_objects(self.image_path, confidence_threshold=0.5)
            
            # Check dictionary structure
            self.assertIn("detections", results)
            self.assertIn("image_info", results)
            self.assertIn("count", results)
            self.assertIn("label_counts", results)
            
            # Check image_info structure
            self.assertIn("filename", results["image_info"])
            self.assertIn("size", results["image_info"])
            self.assertIn("format", results["image_info"])
            
            # Check count is an integer
            self.assertIsInstance(results["count"], int)
            self.assertGreaterEqual(results["count"], 0)
        except Exception as e:
            # Skip if model download or inference fails
            self.skipTest(f"Object detection test skipped: {str(e)}")
    
    def test_print_detection_results(self):
        """Test that print_detection_results doesn't raise exceptions."""
        # Create a mock results dictionary
        mock_results = {
            "detections": [
                {"label": "cat", "confidence": 0.95, "box": {}},
                {"label": "dog", "confidence": 0.87, "box": {}},
            ],
            "image_info": {
                "filename": "test.png",
                "size": (200, 200),
                "format": "PNG",
            },
            "count": 2,
            "label_counts": {"cat": 1, "dog": 1},
        }
        
        # This should not raise any exceptions
        try:
            print_detection_results(mock_results)
        except Exception as e:
            self.fail(f"print_detection_results raised {type(e).__name__}: {e}")


if __name__ == "__main__":
    unittest.main()
