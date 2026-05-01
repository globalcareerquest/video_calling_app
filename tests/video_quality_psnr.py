"""
Week 4 - Day 1-2: PSNR (Peak Signal-to-Noise Ratio) Calculation
Measures video quality by comparing original and compressed frames

Target: > 40 dB @ 720p/1080p

Usage:
    python tests/video_quality_psnr.py
"""

import cv2
import numpy as np
import sys
from pathlib import Path
from typing import Optional, Tuple


def calculate_psnr(original: np.ndarray, compressed: np.ndarray) -> float:
    """
    Calculate PSNR (Peak Signal-to-Noise Ratio) between two images
    
    Args:
        original: Original image (numpy array)
        compressed: Compressed/processed image (numpy array)
    
    Returns:
        PSNR value in dB (float('inf') if images are identical)
    
    Formula:
        PSNR = 20 * log10(MAX_PIXEL / sqrt(MSE))
        where MSE = mean((original - compressed)^2)
    """
    # Ensure images have same shape
    if original.shape != compressed.shape:
        # Resize compressed to match original
        compressed = cv2.resize(compressed, (original.shape[1], original.shape[0]))
    
    # Convert to float to avoid overflow
    original = original.astype(np.float64)
    compressed = compressed.astype(np.float64)
    
    # Calculate Mean Squared Error (MSE)
    mse = np.mean((original - compressed) ** 2)
    
    # If images are identical, return infinity
    if mse == 0:
        return float('inf')
    
    # Maximum pixel value (255 for 8-bit images)
    max_pixel = 255.0
    
    # Calculate PSNR in dB
    psnr = 20 * np.log10(max_pixel / np.sqrt(mse))
    
    return psnr


def calculate_psnr_from_files(original_path: str, compressed_path: str) -> Optional[float]:
    """
    Calculate PSNR from two image files
    
    Args:
        original_path: Path to original image
        compressed_path: Path to compressed image
    
    Returns:
        PSNR value in dB, or None if error
    """
    try:
        original = cv2.imread(original_path)
        compressed = cv2.imread(compressed_path)
        
        if original is None:
            print(f"[ERROR] Could not load original image: {original_path}")
            return None
        
        if compressed is None:
            print(f"[ERROR] Could not load compressed image: {compressed_path}")
            return None
        
        return calculate_psnr(original, compressed)
    
    except Exception as e:
        print(f"[ERROR] Failed to calculate PSNR: {e}")
        return None


def generate_test_images(output_dir: str = "test_images") -> Tuple[str, str]:
    """
    Generate test images for PSNR calculation
    
    Args:
        output_dir: Directory to save test images
    
    Returns:
        Tuple of (original_path, compressed_path)
    """
    Path(output_dir).mkdir(exist_ok=True)
    
    # Create a test image (720p resolution)
    width, height = 1280, 720
    original = np.random.randint(0, 256, (height, width, 3), dtype=np.uint8)
    
    # Add some structure (gradient)
    for y in range(height):
        for x in range(width):
            original[y, x] = [
                int((x / width) * 255),
                int((y / height) * 255),
                int(((x + y) / (width + height)) * 255)
            ]
    
    # Create compressed version with slight quality loss
    # Simulate compression by adding small noise
    compressed = original.copy().astype(np.float64)
    noise = np.random.normal(0, 5, compressed.shape)  # Small noise
    compressed = np.clip(compressed + noise, 0, 255).astype(np.uint8)
    
    original_path = str(Path(output_dir) / "reference_frame.png")
    compressed_path = str(Path(output_dir) / "received_frame.png")
    
    cv2.imwrite(original_path, original)
    cv2.imwrite(compressed_path, compressed)
    
    print(f"[INFO] Generated test images:")
    print(f"  Original: {original_path}")
    print(f"  Compressed: {compressed_path}")
    
    return original_path, compressed_path


def test_psnr_with_synthetic_images():
    """Test PSNR calculation with synthetic images"""
    print("="*70)
    print("WEEK 4 - PSNR CALCULATION TEST")
    print("="*70)
    print()
    
    # Generate test images
    print("Generating test images...")
    original_path, compressed_path = generate_test_images()
    print()
    
    # Calculate PSNR
    print("Calculating PSNR...")
    psnr_value = calculate_psnr_from_files(original_path, compressed_path)
    
    if psnr_value is None:
        print("[ERROR] Failed to calculate PSNR")
        return False
    
    print(f"\n{'='*70}")
    print("PSNR TEST RESULTS")
    print(f"{'='*70}")
    print(f"Original Image: {original_path}")
    print(f"Compressed Image: {compressed_path}")
    print(f"PSNR Value: {psnr_value:.2f} dB")
    print()
    
    # Assessment
    target_psnr = 40.0  # Target: > 40 dB
    
    print("ASSESSMENT:")
    print("-"*70)
    
    if psnr_value >= target_psnr:
        print(f"[PASS] PSNR {psnr_value:.2f} dB >= {target_psnr} dB target")
    else:
        print(f"[WARN] PSNR {psnr_value:.2f} dB < {target_psnr} dB target")
        print(f"   Difference: {target_psnr - psnr_value:.2f} dB")
    
    # Quality interpretation
    print()
    print("Quality Interpretation:")
    print("-"*70)
    if psnr_value >= 50:
        print(f"  {psnr_value:.2f} dB: Excellent quality")
    elif psnr_value >= 40:
        print(f"  {psnr_value:.2f} dB: Good quality (meets target)")
    elif psnr_value >= 30:
        print(f"  {psnr_value:.2f} dB: Acceptable quality")
    else:
        print(f"  {psnr_value:.2f} dB: Poor quality (needs improvement)")
    
    print("="*70)
    print()
    
    return psnr_value >= target_psnr


def test_psnr_with_identical_images():
    """Test PSNR with identical images (should return infinity)"""
    print("Testing PSNR with identical images...")
    
    # Create a simple test image
    test_image = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
    
    psnr = calculate_psnr(test_image, test_image)
    
    if psnr == float('inf'):
        print("[PASS] Identical images return PSNR = infinity")
        return True
    else:
        print(f"[WARN] Identical images returned PSNR = {psnr:.2f} dB (expected infinity)")
        return False


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Week 4: PSNR Calculation")
    parser.add_argument(
        "--original",
        type=str,
        help="Path to original image (if not provided, will generate test images)"
    )
    parser.add_argument(
        "--compressed",
        type=str,
        help="Path to compressed image (if not provided, will generate test images)"
    )
    
    args = parser.parse_args()
    
    # Test with identical images first
    print("="*70)
    print("TEST 1: Identical Images")
    print("="*70)
    test_psnr_with_identical_images()
    print()
    
    # Test with provided images or generate test images
    if args.original and args.compressed:
        print("="*70)
        print("TEST 2: User-Provided Images")
        print("="*70)
        psnr_value = calculate_psnr_from_files(args.original, args.compressed)
        if psnr_value:
            print(f"PSNR: {psnr_value:.2f} dB")
            target = 40.0
            if psnr_value >= target:
                print(f"[PASS] PSNR {psnr_value:.2f} dB >= {target} dB target")
            else:
                print(f"[WARN] PSNR {psnr_value:.2f} dB < {target} dB target")
    else:
        print("="*70)
        print("TEST 2: Synthetic Test Images")
        print("="*70)
        success = test_psnr_with_synthetic_images()
        return 0 if success else 1
    
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


