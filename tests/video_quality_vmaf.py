"""
Week 4 - Day 5: VMAF (Video Multi-Method Assessment Fusion) Setup
Netflix's perceptual video quality metric

Target: > 90/100 for HD content

Note: VMAF requires ffmpeg with libvmaf, which is complex to set up.
This script provides a placeholder and instructions for VMAF setup.

Usage:
    python tests/video_quality_vmaf.py
"""

import sys
import subprocess
from pathlib import Path


def check_ffmpeg_vmaf():
    """
    Check if ffmpeg with libvmaf is available
    
    Returns:
        True if available, False otherwise
    """
    try:
        result = subprocess.run(
            ['ffmpeg', '-version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            # Check if libvmaf is available
            if 'libvmaf' in result.stdout.lower() or 'vmaf' in result.stdout.lower():
                return True
            else:
                print("[INFO] ffmpeg found but libvmaf not detected")
                return False
        return False
    except FileNotFoundError:
        return False
    except Exception:
        return False


def calculate_vmaf(reference_video: str, distorted_video: str, output_file: str = "vmaf_output.txt"):
    """
    Calculate VMAF using ffmpeg with libvmaf
    
    Args:
        reference_video: Path to reference video
        distorted_video: Path to distorted/compressed video
        output_file: Path to save VMAF output
    
    Returns:
        VMAF score (0-100) or None if error
    """
    if not check_ffmpeg_vmaf():
        print("[ERROR] ffmpeg with libvmaf not available")
        return None
    
    # VMAF model path (default location)
    vmaf_model = "vmaf_v0.6.1.json"
    
    # Try common locations
    possible_paths = [
        vmaf_model,
        f"/usr/local/share/model/{vmaf_model}",
        f"C:/ffmpeg/share/model/{vmaf_model}",
    ]
    
    model_path = None
    for path in possible_paths:
        if Path(path).exists():
            model_path = path
            break
    
    if not model_path:
        print(f"[WARN] VMAF model not found. Expected: {vmaf_model}")
        print("[INFO] You may need to download the model from:")
        print("       https://github.com/Netflix/vmaf/tree/master/model")
        return None
    
    try:
        # Run ffmpeg with libvmaf
        cmd = [
            'ffmpeg',
            '-i', reference_video,
            '-i', distorted_video,
            '-lavfi', f'libvmaf="model_path={model_path}"',
            '-f', 'null',
            '-'
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5 minutes max
        )
        
        # Parse VMAF score from output
        # VMAF output format: "VMAF score: XX.XX"
        for line in result.stderr.split('\n'):
            if 'VMAF score' in line or 'vmaf' in line.lower():
                # Extract score
                import re
                match = re.search(r'(\d+\.?\d*)', line)
                if match:
                    return float(match.group(1))
        
        print("[WARN] Could not parse VMAF score from ffmpeg output")
        return None
        
    except subprocess.TimeoutExpired:
        print("[ERROR] VMAF calculation timed out")
        return None
    except Exception as e:
        print(f"[ERROR] Failed to calculate VMAF: {e}")
        return None


def test_vmaf_setup():
    """Test VMAF setup and provide instructions"""
    print("="*70)
    print("WEEK 4 - DAY 5: VMAF SETUP TEST")
    print("="*70)
    print()
    
    print("VMAF (Video Multi-Method Assessment Fusion)")
    print("-"*70)
    print("VMAF is Netflix's perceptual video quality metric.")
    print("It combines multiple quality metrics to predict human perception.")
    print()
    
    # Check if ffmpeg is available
    print("Checking ffmpeg availability...")
    has_ffmpeg = check_ffmpeg_vmaf()
    
    if has_ffmpeg:
        print("[PASS] ffmpeg with libvmaf is available")
        print()
        print("VMAF Calculation:")
        print("-"*70)
        print("To calculate VMAF, use:")
        print("  ffmpeg -i reference.mp4 -i compressed.mp4 \\")
        print("    -lavfi libvmaf=\"model_path=/path/to/vmaf/model/vmaf_v0.6.1.json\" \\")
        print("    -f null -")
        print()
        print("Target: VMAF > 90/100 for HD content")
    else:
        print("[WARN] ffmpeg with libvmaf is not available")
        print()
        print("Setup Instructions:")
        print("-"*70)
        print("1. Install ffmpeg with libvmaf support:")
        print("   - Linux: Compile ffmpeg with --enable-libvmaf")
        print("   - Windows: Use pre-built ffmpeg with vmaf support")
        print("   - macOS: brew install ffmpeg --with-libvmaf")
        print()
        print("2. Download VMAF model:")
        print("   https://github.com/Netflix/vmaf/tree/master/model")
        print("   Place vmaf_v0.6.1.json in a known location")
        print()
        print("3. Alternative: Use Docker image with ffmpeg + vmaf")
        print("   docker run -it --rm -v $(pwd):/work ffmpeg-vmaf")
        print()
        print("Note: VMAF setup is complex and optional for Week 4.")
        print("      PSNR and SSIM are sufficient for basic quality testing.")
    
    print()
    print("="*70)
    print("ASSESSMENT")
    print("="*70)
    
    if has_ffmpeg:
        print("[PASS] VMAF tools available - ready for quality testing")
        print("[INFO] VMAF calculation requires reference and compressed videos")
    else:
        print("[INFO] VMAF setup is optional - PSNR and SSIM are sufficient")
        print("[INFO] VMAF can be set up later when needed for advanced testing")
    
    print("="*70)
    print()
    
    return has_ffmpeg


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Week 4: VMAF Setup (Optional)")
    parser.add_argument(
        "--reference",
        type=str,
        help="Path to reference video (for actual VMAF calculation)"
    )
    parser.add_argument(
        "--distorted",
        type=str,
        help="Path to distorted/compressed video (for actual VMAF calculation)"
    )
    
    args = parser.parse_args()
    
    # Test setup
    has_vmaf = test_vmaf_setup()
    
    # If videos provided, try to calculate VMAF
    if args.reference and args.distorted:
        print("\n" + "="*70)
        print("CALCULATING VMAF")
        print("="*70)
        
        if not has_vmaf:
            print("[ERROR] Cannot calculate VMAF - ffmpeg with libvmaf not available")
            return 1
        
        vmaf_score = calculate_vmaf(args.reference, args.distorted)
        
        if vmaf_score is not None:
            print(f"\nVMAF Score: {vmaf_score:.2f}/100")
            
            target = 90.0
            if vmaf_score >= target:
                print(f"[PASS] VMAF {vmaf_score:.2f} >= {target} target")
            else:
                print(f"[WARN] VMAF {vmaf_score:.2f} < {target} target")
            
            return 0
        else:
            return 1
    
    return 0 if has_vmaf else 0  # Return success either way (optional test)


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


