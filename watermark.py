import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]

def get_font(size):
    for f in FONT_CANDIDATES:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()

def watermark(path, out_path, text="Dania Hasnain", corner_text="© Dania Hasnain"):
    base = Image.open(path).convert("RGBA")
    w, h = base.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # --- Diagonal repeated tile watermark (anti-crop, very low opacity) ---
    tile_font_size = max(16, int(min(w, h) * 0.035))
    font = get_font(tile_font_size)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

    tile = Image.new("RGBA", (tw + 140, th + 140), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(tile)
    tdraw.text((70, 70), text, font=font, fill=(255, 255, 255, 40))
    tile = tile.rotate(-28, expand=True, resample=Image.BICUBIC)

    step_x, step_y = tile.width, tile.height
    for y in range(-step_y, h + step_y, step_y):
        for x in range(-step_x, w + step_x, step_x):
            overlay.alpha_composite(tile, (x, y))

    # --- Bold corner signature mark (bottom-right) ---
    corner_size = max(18, int(min(w, h) * 0.032))
    cfont = get_font(corner_size)
    cbbox = draw.textbbox((0, 0), corner_text, font=cfont)
    cw, ch = cbbox[2] - cbbox[0], cbbox[3] - cbbox[1]
    pad = int(corner_size * 0.9)
    cx = w - cw - pad * 2
    cy = h - ch - pad * 2

    # subtle backdrop pill for legibility over any background
    pill = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(pill)
    pdraw.rounded_rectangle(
        [cx - pad, cy - pad * 0.6, cx + cw + pad, cy + ch + pad * 1.4],
        radius=int(pad * 0.8), fill=(16, 36, 36, 90)
    )
    overlay = Image.alpha_composite(overlay, pill)
    draw = ImageDraw.Draw(overlay)
    draw.text((cx, cy), corner_text, font=cfont, fill=(255, 255, 255, 205))

    out = Image.alpha_composite(base, overlay)
    if out_path.lower().endswith((".jpg", ".jpeg")):
        out = out.convert("RGB")
    out.save(out_path, quality=92)
    print(f"watermarked: {out_path}")

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    watermark(src, dst)
