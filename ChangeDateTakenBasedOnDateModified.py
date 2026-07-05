import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime

from PIL import Image
import piexif

SCRIPT_NAME = Path(__file__).name

PHOTO_EXTENSIONS = {
    ".jpg", ".jpeg", ".tif", ".tiff"
}

VIDEO_EXTENSIONS = {
    ".mp4", ".mov", ".m4v", ".3gp"
}


def format_exif_datetime(dt: datetime):
    return dt.strftime("%Y:%m:%d %H:%M:%S")


def restore_timestamps(path: Path, atime: float, mtime: float):
    os.utime(path, (atime, mtime))


def update_photo(path: Path):
    stat = path.stat()
    original_atime = stat.st_atime
    original_mtime = stat.st_mtime

    dt = datetime.fromtimestamp(original_mtime)
    exif_time = format_exif_datetime(dt)

    try:
        img = Image.open(path)

        try:
            exif_dict = piexif.load(img.info.get("exif", b""))
        except Exception:
            exif_dict = {
                "0th": {},
                "Exif": {},
                "GPS": {},
                "Interop": {},
                "1st": {},
                "thumbnail": None,
            }

        # Skip if Date Taken already exists
        existing = exif_dict.get("Exif", {}).get(piexif.ExifIFD.DateTimeOriginal)
        if existing and existing.decode(errors="ignore").strip():
            print(f"[PHOTO] Skipped {path.name} (Date Taken exists)")
            return

        exif_dict["0th"][piexif.ImageIFD.DateTime] = exif_time.encode()
        exif_dict["Exif"][piexif.ExifIFD.DateTimeOriginal] = exif_time.encode()
        exif_dict["Exif"][piexif.ExifIFD.DateTimeDigitized] = exif_time.encode()

        exif_bytes = piexif.dump(exif_dict)
        img.save(path, exif=exif_bytes)

        restore_timestamps(path, original_atime, original_mtime)

        print(f"[PHOTO] Updated {path.name}")

    except Exception as e:
        print(f"[PHOTO] Failed {path.name}: {e}")


def update_video(path: Path):
    stat = path.stat()
    original_atime = stat.st_atime
    original_mtime = stat.st_mtime

    dt = datetime.fromtimestamp(original_mtime)
    exif_time = dt.strftime("%Y:%m:%d %H:%M:%S")

    try:
        # Check if CreateDate already exists
        result = subprocess.run(
            ["exiftool", "-CreateDate", "-s3", str(path)],
            capture_output=True,
            text=True,
            check=True
        )

        if result.stdout.strip():
            print(f"[VIDEO] Skipped {path.name} (Date Taken exists)")
            return

        cmd = [
            "exiftool",
            "-overwrite_original",
            f"-CreateDate={exif_time}",
            f"-ModifyDate={exif_time}",
            f"-TrackCreateDate={exif_time}",
            f"-TrackModifyDate={exif_time}",
            f"-MediaCreateDate={exif_time}",
            f"-MediaModifyDate={exif_time}",
            str(path),
        ]

        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        restore_timestamps(path, original_atime, original_mtime)

        print(f"[VIDEO] Updated {path.name}")

    except FileNotFoundError:
        print("ERROR: exiftool is not installed or not in PATH.")
        sys.exit(1)

    except subprocess.CalledProcessError as e:
        print(f"[VIDEO] Failed {path.name}")
        print(e.stderr.decode())


def main():
    folder = Path(__file__).parent

    for path in folder.iterdir():
        if not path.is_file():
            continue

        if path.name == SCRIPT_NAME:
            continue

        ext = path.suffix.lower()

        if ext in PHOTO_EXTENSIONS:
            update_photo(path)

        elif ext in VIDEO_EXTENSIONS:
            update_video(path)


if __name__ == "__main__":
    main()