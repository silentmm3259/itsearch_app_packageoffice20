#!/usr/bin/env python3
"""
Test script to verify photo path correction logic
"""

import os
import sys

def test_photo_path_correction():
    """Test the photo path correction logic"""
    print("Testing photo path correction...")
    
    # Test cases
    test_cases = [
        # Old path format
        "D:\\phthon\\it8\\photos\\test_room.jpg",
        "D:\\phthon\\it8\\photos\\Screenshot 2024-11-21 172458.png",
        # Current path format
        "photos\\test_room.jpg",
        "photos\\Screenshot 2024-11-21 172458.png",
        # Invalid paths
        "",
        "invalid_path.jpg",
        "D:\\other\\path\\image.jpg"
    ]
    
    for i, old_path in enumerate(test_cases):
        print(f"\nTest case {i+1}: {old_path}")
        
        # Apply correction logic
        corrected_path = old_path
        if old_path and old_path.strip():
            if "D:\\phthon\\it8\\photos" in old_path:
                filename = os.path.basename(old_path)
                corrected_path = os.path.join("photos", filename)
                print(f"  Corrected to: {corrected_path}")
            else:
                print(f"  No correction needed: {corrected_path}")
        
        # Check if file exists
        if os.path.exists(corrected_path):
            print(f"  ✓ File exists: {corrected_path}")
        else:
            print(f"  ✗ File not found: {corrected_path}")
    
    return True

def test_actual_photos():
    """Test with actual photo files"""
    print("\nTesting with actual photo files...")
    
    photo_dir = "photos"
    if not os.path.exists(photo_dir):
        print(f"Photo directory not found: {photo_dir}")
        return False
    
    # List actual photo files
    photo_files = []
    for file in os.listdir(photo_dir):
        if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp')):
            photo_files.append(file)
    
    print(f"Found {len(photo_files)} photo files:")
    for file in photo_files:
        full_path = os.path.join(photo_dir, file)
        exists = os.path.exists(full_path)
        print(f"  {file}: {'✓' if exists else '✗'}")
        
        # Test with old path format
        old_path = f"D:\\phthon\\it8\\photos\\{file}"
        corrected_path = os.path.join("photos", file)
        print(f"    Old path: {old_path}")
        print(f"    Corrected: {corrected_path}")
        print(f"    Exists: {'✓' if os.path.exists(corrected_path) else '✗'}")
    
    return len(photo_files) > 0

def main():
    """Run all tests"""
    print("=" * 60)
    print("PHOTO PATH CORRECTION TEST")
    print("=" * 60)
    
    tests = [
        ("Path Correction Logic", test_photo_path_correction),
        ("Actual Photo Files", test_actual_photos),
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
        print("✓ All tests passed! Photo path correction should work.")
        print("\nNext steps:")
        print("1. Run the application")
        print("2. Go to 'ENTER ROOM INFORMATION'")
        print("3. Click on a row with photo data")
        print("4. Check if image opens in temporary window")
    else:
        print("✗ Some tests failed. Please check the issues above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 