from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "outputs" / "figures"
OUT = ROOT / "outputs" / "social_linkedin"
OUT.mkdir(parents=True, exist_ok=True)

FONT_DIR = Path("C:/Windows/Fonts")
def font(size, bold=False):
    candidates = ["arialbd.ttf", "Arial Bold.ttf"] if bold else ["arial.ttf"]
    for name in candidates:
        p = FONT_DIR / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()

NAVY = (18, 43, 65)
MUTED = (85, 103, 117)
GREEN = (34, 112, 79)
WHITE = (255, 255, 255)

def fit_image(path, box):
    im = Image.open(path).convert("RGB")
    im.thumbnail(box, Image.Resampling.LANCZOS)
    return im

def make_slide(filename, title, subtitle, source_image, footer):
    W, H = 1200, 900
    canvas = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((36, 28, W-36, 142), radius=22, fill=NAVY)
    d.text((66, 48), title, font=font(38, True), fill=WHITE)
    d.text((68, 101), subtitle, font=font(20), fill=(218, 231, 237))
    img = fit_image(FIG / source_image, (W-84, 680))
    x = (W-img.width)//2
    y = 155 + (680-img.height)//2
    canvas.paste(img, (x, y))
    d.line((42, 830, W-42, 830), fill=(220, 228, 232), width=2)
    d.text((52, 850), footer, font=font(15), fill=MUTED)
    canvas.save(OUT / filename, quality=95, optimize=True)

make_slide(
    "01_syria_through_time_overview.png",
    "SYRIA THROUGH TIME",
    "24 winter seasons | 2001–2002 to 2024–2025",
    "syria_green_watch_atlas.png",
    "MODIS Terra MOD13Q1.061 NDVI + CHIRPS v3 rainfall | Seasonal remote-sensing summary"
)
make_slide(
    "02_governorate_vegetation_trends.png",
    "VEGETATION TRENDS BY GOVERNORATE",
    "A 24-season descriptive view across 14 administrative units",
    "syria_governorate_ndvi_trends.png",
    "MODIS Terra MOD13Q1.061 | OLS trend direction is descriptive; robustness differs by governorate"
)
make_slide(
    "03_rainfall_and_vegetation_2024_25.png",
    "THE 2024–2025 WINTER",
    "Rainfall and vegetation indicators across Syria",
    "syria_governorate_ndvi_rainfall_2024_2025.png",
    "CHIRPS v3 + MODIS Terra MOD13Q1.061 | COD-AB v02 ADM1 aggregation boundaries"
)

# Add an explicit season label and timeline to each frame of the existing 24-season GIF.
src_gif = FIG / "syria_green_pulse_2001_2025.gif"
gif = Image.open(src_gif)
if getattr(gif, "n_frames", 1) != 24:
    raise RuntimeError(f"Expected 24 seasonal frames, found {getattr(gif, 'n_frames', 1)}")
frames = []
durations = []
for i in range(24):
    gif.seek(i)
    frame = gif.convert("RGBA").resize((1080, 999), Image.Resampling.LANCZOS)
    overlay = Image.new("RGBA", frame.size, (0,0,0,0))
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle((28, 22, 1052, 120), radius=18, fill=(12, 34, 52, 218))
    season = f"{2001+i}\u2013{2002+i}"
    od.text((58, 42), "SYRIA THROUGH TIME", font=font(30, True), fill=(255,255,255,255))
    od.text((810, 49), season, font=font(31, True), fill=(255,255,255,255))
    od.rounded_rectangle((42, 960, 1038, 978), radius=8, fill=(255,255,255,150))
    progress_w = int(996 * (i+1) / 24)
    od.rounded_rectangle((42, 960, 42+progress_w, 978), radius=8, fill=(42,150,100,255))
    od.text((48, 986), "MODIS Terra NDVI | Winter-season composites | 2001–2025", font=font(16), fill=(255,255,255,255), stroke_width=2, stroke_fill=(0,0,0,180))
    frames.append(Image.alpha_composite(frame, overlay).convert("P", palette=Image.Palette.ADAPTIVE, colors=256))
    durations.append(gif.info.get("duration", 900))
frames[0].save(
    OUT / "04_syria_through_time_2001_2025.gif",
    save_all=True, append_images=frames[1:], duration=durations,
    loop=0, optimize=True, disposal=2
)

manifest = {
    "title": "Syria Through Time",
    "period": "2001-2002 to 2024-2025",
    "seasonal_frames": 24,
    "monthly_pipeline_status": "separate and still running; not used in these visuals",
    "inputs": [
        "outputs/figures/syria_green_watch_atlas.png",
        "outputs/figures/syria_governorate_ndvi_trends.png",
        "outputs/figures/syria_governorate_ndvi_rainfall_2024_2025.png",
        "outputs/figures/syria_green_pulse_2001_2025.gif"
    ],
    "notes": [
        "Visuals are derived from existing seasonal products, not the incomplete monthly series.",
        "Governorate boundaries are COD-AB v02 aggregation units, not legal boundary claims.",
        "Trend and rainfall-vegetation relationships are descriptive, not causal."
    ],
    "files": sorted(p.name for p in OUT.iterdir() if p.is_file())
}
(OUT / "visual_package_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print("CREATED", json.dumps(manifest, ensure_ascii=False))
