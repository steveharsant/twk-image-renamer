# twk-image-renamer
Quick and dirty Python app to rename and watermark images sequentially.

Building (Windows):

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install Pillow pyinstaller
pyinstaller --onefile --windowed --name "Image Renamer" image_renamer.py
```
