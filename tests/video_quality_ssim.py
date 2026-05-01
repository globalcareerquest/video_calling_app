"""
Week 4 - Day 3: SSIM (Structural Similarity Index) Calculation
Measures structural similarity between two images

Target: > 0.95 @ 720p/1080p

Usage:
    python tests/video_quality_ssim.py
"""

import cv2
import numpy as np
import sys
from pathlib import Path
from typing import Optional

try:
    from skimage.metrics import structural_similarity as ssim
    SKIMAGE_AVAILABLE = True
except ImportError:
    SKIMAGE_AVAILABLE = False
    print("[WARN] scikit-image not available. Install with: pip install scikit-image")


def calculate_ssim_simple(img1: np.ndarray, img2: np.ndarray) -> float:
    """
    Calculate SSIM using a simple implementation (if scikit-image not available)
    
    Args:
        img1: First image (numpy array)
        img2: Second image (numpy array)
    
    Returns:
        SSIM value (0.0 to 1.0, where 1.0 is identical)
    """
    # Convert to grayscale if needed
    if len(img1.shape) == 3:
        img1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    if len(img2.shape) == 3:
        img2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
    
    # Ensure same size
    if img1.shape != img2.shape:
        img2 = cv2.resize(img2, (img1.shape[1], img1.shape[0]))
    
    # Convert to float
    img1 = img1.astype(np.float64)
    img2 = img2.astype(np.float64)
    
    # Constants
    C1 = (0.01 * 255) ** 2
    C2 = (0.03 * 255) ** 2
    
    # Calculate means
    mu1 = np.mean(img1)
    mu2 = np.mean(img2)
    
    # Calculate variances and covariance
    sigma1_sq = np.var(img1)
    sigma2_sq = np.var(img2)
    sigma12 = np.mean((img1 - mu1) * (img2 - mu2))
    
    # Calculate SSIM
    numerator = (2 * mu1 * mu2 + C1) * (2 * sigma12 + C2)
    denominator = (mu1 ** 2 + mu2 ** 2 + C1) * (sigma1_sq + sigma2_sq + C2)
    
    ssim_value = numerator / denominator if denominator != 0 else 0.0
    
    return ssim_value


def calculate_ssim(img1: np.ndarray, img2: np.ndarray) -> float:
    """
    Calculate SSIM between two images
    
    Args:
        img1: First image (numpy array)
        img2: Second image (numpy array)
    
    Returns:
        SSIM value (0.0 to 1.0, where 1.0 is identical)
    """
    # Convert to grayscale
    if len(img1.shape) == 3:
        gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    else:
        gray1 = img1
    
    if len(img2.shape) == 3:
        gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
    else:
        gray2 = img2
    
    # Ensure same size
    if gray1.shape != gray2.shape:
        gray2 = cv2.resize(gray2, (gray1.shape[1], gray1.shape[0]))
    
    if SKIMAGE_AVAILABLE:
        # Use scikit-image implementation (more accurate)
        score = ssim(gray1, gray2, data_range=255)
    else:
        # Use simple implementation
        score = calculate_ssim_simple(img1, img2)
    
    return score


def calculate_ssim_from_files(original_path: str, compressed_path: str) -> Optional[float]:
    """
    Calculate SSIM from two image files
    
    Args:
        original_path: Path to original image
        compressed_path: Path to compressed image
    
    Returns:
        SSIM value (0.0 to 1.0), or None if error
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
        
        return calculate_ssim(original, compressed)
    
    except Exception as e:
        print(f"[ERROR] Failed to calculate SSIM: {e}")
        return None


def generate_test_images(output_dir: str = "test_images") -> tuple:
    """
    Generate test images for SSIM calculation
    
    Args:
        output_dir: Directory to save test images
    
    Returns:
        Tuple of (original_path, compressed_path)
    """
    Path(output_dir).mkdir(exist_ok=True)
    
    # Create a test image (720p resolution)
    width, height = 1280, 720
    original = np.zeros((height, width, 3), dtype=np.uint8)
    
    # Add some structure (gradient and patterns)
    for y in range(height):
        for x in range(width):
            original[y, x] = [
                int((x / width) * 255),
                int((y / height) * 255),
                int(((x + y) / (width + height)) * 255)
            ]
    
    # Add some patterns
    for y in range(0, height, 50):
        for x in range(0, width, 50):
            cv2.rectangle(original, (x, y), (x+25, y+25), (255, 255, 255), -1)
    
    # Create compressed version with slight quality loss
    compressed = original.copy().astype(np.float64)
    noise = np.random.normal(0, 3, compressed.shape)  # Small noise
    compressed = np.clip(compressed + noise, 0, 255).astype(np.uint8)
    
    original_path = str(Path(output_dir) / "reference_frame.png")
    compressed_path = str(Path(output_dir) / "received_frame.png")
    
    cv2.imwrite(original_path, original)
    cv2.imwrite(compressed_path, compressed)
    
    print(f"[INFO] Generated test images:")
    print(f"  Original: {original_path}")
    print(f"  Compressed: {compressed_path}")
    
    return original_path, compressed_path


def test_ssim_with_synthetic_images():
    """Test SSIM calculation with synthetic images"""
    print("="*70)
    print("WEEK 4 - SSIM CALCULATION TEST")
    print("="*70)
    print()
    
    # Generate test images
    print("Generating test images...")
    original_path, compressed_path = generate_test_images()
    print()
    
    # Calculate SSIM
    print("Calculating SSIM...")
    ssim_value = calculate_ssim_from_files(original_path, compressed_path)
    
    if ssim_value is None:
        print("[ERROR] Failed to calculate SSIM")
        return False
    
    print(f"\n{'='*70}")
    print("SSIM TEST RESULTS")
    print(f"{'='*70}")
    print(f"Original Image: {original_path}")
    print(f"Compressed Image: {compressed_path}")
    print(f"SSIM Value: {ssim_value:.4f}")
    print()
    
    # Assessment
    target_ssim = 0.95  # Target: > 0.95
    
    print("ASSESSMENT:")
    print("-"*70)
    
    if ssim_value >= target_ssim:
        print(f"[PASS] SSIM {ssim_value:.4f} >= {target_ssim} target")
    else:
        print(f"[WARN] SSIM {ssim_value:.4f} < {target_ssim} target")
        print(f"   Difference: {target_ssim - ssim_value:.4f}")
    
    # Quality interpretation
    print()
    print("Quality Interpretation:")
    print("-"*70)
    if ssim_value >= 0.98:
        print(f"  {ssim_value:.4f}: Excellent quality (nearly identical)")
    elif ssim_value >= 0.95:
        print(f"  {ssim_value:.4f}: Good quality (meets target)")
    elif ssim_value >= 0.90:
        print(f"  {ssim_value:.4f}: Acceptable quality")
    else:
        print(f"  {ssim_value:.4f}: Poor quality (needs improvement)")
    
    print("="*70)
    print()
    
    return ssim_value >= target_ssim


def test_ssim_with_identical_images():
    """Test SSIM with identical images (should return 1.0)"""
    print("Testing SSIM with identical images...")
    
    # Create a simple test image
    test_image = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
    
    ssim_val = calculate_ssim(test_image, test_image)
    
    if abs(ssim_val - 1.0) < 0.01:  # Allow small floating point error
        print(f"[PASS] Identical images return SSIM = {ssim_val:.4f} (expected ~1.0)")
        return True
    else:
        print(f"[WARN] Identical images returned SSIM = {ssim_val:.4f} (expected ~1.0)")
        return False


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Week 4: SSIM Calculation")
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
    test_ssim_with_identical_images()
    print()
    
    # Test with provided images or generate test images
    if args.original and args.compressed:
        print("="*70)
        print("TEST 2: User-Provided Images")
        print("="*70)
        ssim_value = calculate_ssim_from_files(args.original, args.compressed)
        if ssim_value is not None:
            print(f"SSIM: {ssim_value:.4f}")
            target = 0.95
            if ssim_value >= target:
                print(f"[PASS] SSIM {ssim_value:.4f} >= {target} target")
            else:
                print(f"[WARN] SSIM {ssim_value:.4f} < {target} target")
    else:
        print("="*70)
        print("TEST 2: Synthetic Test Images")
        print("="*70)
        success = test_ssim_with_synthetic_images()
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


