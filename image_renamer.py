import os
import shutil
from tkinter import Tk, Button, Label, filedialog, messagebox, StringVar
from PIL import Image, ImageDraw, ImageFont


SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".webp"}


def get_watermark_font(size):
    """Get a font for watermarking, falling back to default if needed."""
    for name in [
        "C:\\Windows\\Fonts\\arial.ttf",
        "C:\\Windows\\Fonts\\verdana.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    ]:
        if os.path.exists(name):
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()


def add_watermark(image_path, number, output_path):
    """Add a number watermark to the bottom-right corner of the image."""
    img = Image.open(image_path).convert("RGBA")
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    font_size = max(20, min(img.width, img.height) // 10)
    font = get_watermark_font(font_size)
    text = str(number)

    bbox = draw.textbbox((0, 0), text, font=font)
    text_w, text_h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    padding = font_size // 3
    x = img.width - text_w - padding
    y = img.height - text_h - padding

    draw.text((x, y), text, font=font, fill=(255, 255, 255, 220))

    composited = Image.alpha_composite(img, overlay)

    # Save as RGB for jpg, RGBA-capable for png
    ext = os.path.splitext(output_path)[1].lower()
    if ext in (".jpg", ".jpeg"):
        composited = composited.convert("RGB")
    composited.save(output_path)


def process_folder(folder_path):
    """Rename images sequentially and create watermarked copies."""
    files = sorted(
        f
        for f in os.listdir(folder_path)
        if os.path.isfile(os.path.join(folder_path, f))
        and os.path.splitext(f)[1].lower() in SUPPORTED_EXTENSIONS
    )

    if not files:
        messagebox.showwarning("No Images", "No supported image files found in the selected folder.")
        return 0

    watermark_dir = os.path.join(folder_path, "watermarked")
    os.makedirs(watermark_dir, exist_ok=True)

    # First pass: rename to temp names to avoid collisions
    temp_map = {}
    for i, filename in enumerate(files, start=1):
        ext = os.path.splitext(filename)[1]
        src = os.path.join(folder_path, filename)
        temp_name = f"__temp_{i}{ext}"
        temp_path = os.path.join(folder_path, temp_name)
        shutil.move(src, temp_path)
        temp_map[i] = (temp_path, ext)

    # Second pass: rename to final sequential names and watermark
    for number, (temp_path, ext) in temp_map.items():
        final_name = f"{number}{ext}"
        final_path = os.path.join(folder_path, final_name)
        shutil.move(temp_path, final_path)

        watermark_path = os.path.join(watermark_dir, final_name)
        add_watermark(final_path, number, watermark_path)

    return len(temp_map)


def select_and_process():
    folder = filedialog.askdirectory(title="Select Image Folder")
    if not folder:
        return

    status_var.set("Processing...")
    root.update()

    try:
        count = process_folder(folder)
        if count:
            status_var.set(f"Done! {count} images renamed & watermarked.")
            messagebox.showinfo("Complete", f"Processed {count} images.\nWatermarked copies saved in:\n{os.path.join(folder, 'watermarked')}")
        else:
            status_var.set("No images found.")
    except Exception as e:
        status_var.set("Error occurred.")
        messagebox.showerror("Error", str(e))


root = Tk()
root.title("Image Renamer & Watermarker")
root.geometry("400x150")
root.resizable(False, False)

Label(root, text="Select a folder of images to rename\nand watermark sequentially.", pady=10).pack()

Button(root, text="Select Folder", command=select_and_process, padx=20, pady=5).pack()

status_var = StringVar(value="")
Label(root, textvariable=status_var, pady=10).pack()

root.mainloop()
