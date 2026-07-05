\# Date Modified → EXIF Date Taken Sync



A lightweight Python script that scans all media files in the same directory and automatically fills missing “Date Taken” metadata using each file’s filesystem \*\*Date Modified\*\* timestamp.



It is designed to help organise photo and video libraries where capture dates are missing or incorrect, while avoiding unnecessary overwrites.



\---



\## Features



\- Updates \*\*EXIF Date Taken\*\* for images based on file modification time

\- Updates \*\*video creation metadata\*\* using ExifTool

\- Skips files that already contain valid “Date Taken” metadata

\- Preserves original filesystem:

&#x20; - Date Modified

&#x20; - Date Accessed

\- Safe to run multiple times (idempotent behaviour)

\- Processes only files in the script’s directory (non-recursive)



\---



\## Supported formats



\### Images

\- .jpg

\- .jpeg

\- .tif

\- .tiff



\### Videos

\- .mp4

\- .mov

\- .m4v

\- .3gp



\---



\## Requirements



\### Python packages

```bash

pip install piexif pillow

