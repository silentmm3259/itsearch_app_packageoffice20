#!/usr/bin/env python3
"""
Direct test script for image viewer functionality
"""

import tkinter as tk
from tkinter import ttk
import os
import sys
import time

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_direct_image_viewer():
    """Test the image viewer directly"""
    print("Testing direct image viewer...")
    
    try:
        # Import the image viewer class
        from room_entry import TemporaryImageViewer
        
        # Create root window
        root = tk.Tk()
        root.title("Image Viewer Test")
        root.geometry("800x600")
        
        # Create image viewer
        viewer = TemporaryImageViewer()
        
        # Test images
        test_images = [
            ("photos/test_room.jpg", "111"),
            ("photos/Screenshot 2024-11-21 172458.png", "112"),
            ("photos/Screenshot 2025-05-08 090246.png", "121"),
        ]
        
        # Create buttons to test
        frame = ttk.Frame(root)
        frame.pack(pady=20)
        
        for i, (image_path, room_number) in enumerate(test_images):
            if os.path.exists(image_path):
                btn = ttk.Button(
                    frame,
                    text=f"Open {room_number}",
                    command=lambda path=image_path, room=room_number: viewer.open_image(path, room)
                )
                btn.pack(side="left", padx=10)
                print(f"✓ Created button for {room_number}: {image_path}")
            else:
                print(f"✗ Image not found: {image_path}")
        
        # Add close button
        close_btn = ttk.Button(
            frame,
            text="Close All",
            command=lambda: [viewer.close_window(w) for w, _ in viewer.image_windows]
        )
        close_btn.pack(side="left", padx=10)
        
        # Add info label
        info_label = ttk.Label(
            root,
            text="Click buttons to open images. Windows will auto-close after 3 minutes.",
            font=("Arial", 12)
        )
        info_label.pack(pady=20)
        
        print("✓ Image viewer test window created")
        print("Click buttons to test image opening...")
        
        # Auto-close after 10 seconds for testing
        root.after(10000, root.quit)
        
        root.mainloop()
        
        print("✓ Direct image viewer test completed")
        return True
        
    except Exception as e:
        print(f"✗ Direct image viewer test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        try:
            root.destroy()
        except:
            pass

def test_pil_installation():
    """Test if PIL/Pillow is properly installed"""
    print("\nTesting PIL/Pillow installation...")
    
    try:
        from PIL import Image, ImageTk
        print("✓ PIL/Pillow is installed")
        
        # Test image loading
        test_image = "photos/test_room.jpg"
        if os.path.exists(test_image):
            img = Image.open(test_image)
            print(f"✓ Successfully loaded image: {test_image}")
            print(f"  Image size: {img.size}")
            print(f"  Image mode: {img.mode}")
        else:
            print(f"✗ Test image not found: {test_image}")
        
        return True
        
    except ImportError as e:
        print(f"✗ PIL/Pillow not installed: {e}")
        print("Please install Pillow: pip install Pillow")
        return False
    except Exception as e:
        print(f"✗ PIL test failed: {e}")
        return False

def test_photo_paths():
    """Test actual photo paths in the system"""
    print("\nTesting photo paths...")
    
    try:
        photo_dir = "photos"
        if not os.path.exists(photo_dir):
            print(f"✗ Photo directory not found: {photo_dir}")
            return False
        
        photo_files = []
        for file in os.listdir(photo_dir):
            if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp')):
                photo_files.append(file)
        
        print(f"Found {len(photo_files)} photo files:")
        for file in photo_files:
            full_path = os.path.join(photo_dir, file)
            exists = os.path.exists(full_path)
            print(f"  {file}: {'✓' if exists else '✗'}")
            
            if exists:
                # Test if it's a valid image
                try:
                    from PIL import Image
                    img = Image.open(full_path)
                    print(f"    ✓ Valid image: {img.size}")
                except Exception as e:
                    print(f"    ✗ Invalid image: {e}")
        
        return len(photo_files) > 0
        
    except Exception as e:
        print(f"✗ Photo path test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("DIRECT IMAGE VIEWER TEST")
    print("=" * 60)
    
    tests = [
        ("PIL Installation", test_pil_installation),
        ("Photo Paths", test_photo_paths),
        ("Direct Image Viewer", test_direct_image_viewer),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        print("-" * 40)
        if test_func():
            passed += 1
        print()
    
    print("=" * 60)
    print(f"RESULTS: {passed}/{total} tests passed")
    
    if passed == total:
        print("✓ All tests passed! Image viewer should work.")
        print("\nIf images still don't show in the main app:")
        print("1. Check if the table selection event is being triggered")
        print("2. Verify the photo paths in the database")
        print("3. Check the application logs")
    else:
        print("✗ Some tests failed. Please check the issues above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 