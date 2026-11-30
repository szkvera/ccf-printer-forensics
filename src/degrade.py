from pathlib import Path
from PIL import Image
import argparse
import csv


def degrade_image(image_path, output_dir):
    image_path = Path(image_path)
    output_dir = Path(output_dir)
    
    image = Image.open(image_path)
    print(f"Image mode: {image.mode}")
    print(f"Image format: {image.format}")
    icc_profile = image.info.get("icc_profile")    
    dpi = image.info.get("dpi")

    save_options = {}
    if icc_profile:
        save_options["icc_profile"] = icc_profile
    if dpi:
        save_options["dpi"] = dpi    

    print(f"ICC profile present: {'icc_profile' in image.info}")
    name = image_path.name.replace(".", "_")
    width, height = image.size

    results = []

    # 1. Downsampling
    # Reduce the number of pixels to simulate a lower-resolution scan
    for scale in [0.75, 0.5, 0.25]:
        new_size = (max(1, int(width * scale)), max(1, int(height * scale)))

        try:
            resized = image.resize(new_size, Image.Resampling.LANCZOS)
        except (ValueError, OSError):
            print(f"Skipping downsampling for {image_path.name}: unsupported mode")
            break        

        filename = f"{name}_scale_{int(scale * 100)}.png"

        # Reduce the DPI because we are simulating a lower-resolution scan
        scale_options = save_options.copy()
        if dpi:
            scale_options["dpi"] = (dpi[0] * scale, dpi[1] * scale)

        resized.save(output_dir / filename, **scale_options)        

        results.append([image_path.name, "downsampling", scale, filename])

    # 2. JPEG compression
    # Lower quality values mean stronger compression
    if image.mode not in ("RGB", "L"):
        print(f"Skipping JPEG for {image_path.name}: unsupported mode {image.mode}")
    else:
        for quality in [95, 75, 50, 25]:
            filename = f"{name}_jpeg_{quality}.jpg"
            image.save(output_dir / filename, quality=quality, **save_options)
            
            results.append([image_path.name, "jpeg", quality, filename])

    # 3. Cropping
    # Keep the centre of the image and remove the outer parts
    for fraction in [0.75, 0.5, 0.25]:
        crop_width = max(1, int(width * fraction))
        crop_height = max(1, int(height * fraction))

        # Calculate the coordinates of the central crop
        left = (width - crop_width) // 2
        top = (height - crop_height) // 2

        cropped = image.crop((left, top, left + crop_width, top + crop_height))

        filename = f"{name}_crop_{int(fraction * 100)}.png"
        cropped.save(output_dir / filename, **save_options)

        results.append([image_path.name, "cropping", fraction, filename])

    return results



def main():
    parser = argparse.ArgumentParser(description="Generate degraded versions of printer scans.")
    parser.add_argument("input_dir", help="Folder containing original scans")
    parser.add_argument("output_dir", help="Folder for degraded images")
    parser.add_argument("--limit", type=int, default=None, help="Maximum number of images to process")
    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)

    if not input_dir.is_dir():
        parser.error(f"Input directory does not exist: {input_dir}")

    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")

    output_dir.mkdir(parents=True, exist_ok=True)

    extensions = {".png", ".jpg", ".jpeg", ".tif", ".tiff"}

    # Find images in the folder and all its subfolders
    image_files = sorted(
        p for p in input_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in extensions)

    if args.limit is not None:
        image_files = image_files[:args.limit]

    all_results = []

    for image_path in image_files:
        print(f"Processing {image_path}")

        # Keep the original subfolder structure
        relative_folder = image_path.parent.relative_to(input_dir)
        image_output = output_dir / relative_folder
        
        # Create the corresponding output folder if it does not exist
        image_output.mkdir(parents=True, exist_ok=True)

        try:
            results = degrade_image(image_path, image_output)
            all_results.extend(results)
        except (OSError, ValueError) as e:
            print(f"Could not process {image_path}: {e}")

    with open(output_dir / "degradation_log.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["original", "method", "parameter", "output", "original_mode", "output_mode"])
        writer.writerows(all_results)

    print(f"Done. Created {len(all_results)} images.")


if __name__ == "__main__":
    main()
