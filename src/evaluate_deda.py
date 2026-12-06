from pathlib import Path
from PIL import Image
import argparse
import csv
import re
import subprocess


EXTENSIONS = {".png", ".jpg", ".jpeg", ".tif", ".tiff"}


def run_deda(path):
    # Use the image's DPI when available
    try:
        with Image.open(path) as image:
            dpi = image.info.get("dpi")

        command = ["deda_parse_print"]
        if dpi:
            command += ["-d", str(round(dpi[0]))]
        command.append(str(path))

        result = subprocess.run(command, capture_output=True, text=True, timeout=120)
        output = result.stdout + result.stderr

        match = re.search(r"Detected pattern\s+(\d+)", output)
        if match:
            # Keep identifiers out of the CSV and only save detection info
            return "detected", match.group(1), "Decoded:" in output
        if "No tracking dot pattern detected" in output:
            return "not_detected", "", False
        return "error", "", False

    except (OSError, ValueError, subprocess.TimeoutExpired):
        return "error", "", False


def main():
    parser = argparse.ArgumentParser(description="Test tracking-dot detection with DEDA")
    parser.add_argument("original_dir")
    parser.add_argument("degraded_dir")
    parser.add_argument("output_csv")
    parser.add_argument("--limit", type=int, help="Number of original scans to test")
    parser.add_argument("--originals-only", action="store_true")
    args = parser.parse_args()

    original_dir = Path(args.original_dir)
    degraded_dir = Path(args.degraded_dir)
    if not original_dir.is_dir():
        parser.error("Original image directory does not exist")
    if not args.originals_only and not degraded_dir.is_dir():
        parser.error("Degraded image directory does not exist")
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")

    originals = sorted(p for p in original_dir.rglob("*")
                       if p.is_file() and p.suffix.lower() in EXTENSIONS)
    if args.limit is not None:
        originals = originals[:args.limit]

    output_csv = Path(args.output_csv)
    output_csv.parent.mkdir(parents=True, exist_ok=True)

    conditions = ([ ("downsampling", x, f"scale_{x}.png") for x in (75, 50, 25)]
                  + [("jpeg", x, f"jpeg_{x}.jpg") for x in (95, 75, 50, 25)]
                  + [("cropping", x, f"crop_{x}.png") for x in (75, 50, 25)])

    with output_csv.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["original", "method", "parameter", "image", "status", "pattern", "decoded"])

        for number, original in enumerate(originals, start=1):
            relative = original.relative_to(original_dir)
            print(f"[{number}/{len(originals)}] {relative}", flush=True)

            status, pattern, decoded = run_deda(original)
            writer.writerow([str(relative), "original", "", str(original), status, pattern, decoded])
            file.flush()

            if args.originals_only:
                continue

            folder = degraded_dir / relative.parent
            name = original.name.replace(".", "_")
            for method, parameter, suffix in conditions:
                path = folder / f"{name}_{suffix}"
                if path.exists():
                    status, pattern, decoded = run_deda(path)
                else:
                    status, pattern, decoded = "missing", "", False
                writer.writerow([str(relative), method, parameter, str(path), status, pattern, decoded])
                file.flush()

    print(f"Results saved to {output_csv}")


if __name__ == "__main__":
    main()
