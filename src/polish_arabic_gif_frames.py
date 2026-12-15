from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs"/"social_linkedin"
fb="C:/Windows/Fonts/arialbd.ttf"; fr="C:/Windows/Fonts/arial.ttf"
def F(n,b=False): return ImageFont.truetype(fb if b else fr,n,layout_engine=ImageFont.Layout.RAQM)
def polish(im, season, idx):
    im=im.convert("RGB"); d=ImageDraw.Draw(im)
    # Replace the English legend label and chart title with Arabic, retaining plotted data and axes.
    d.rectangle((250,815,950,846),fill="#f5faf6")
    d.text((600,831),"مؤشر الغطاء النباتي NDVI | مقياس لوني موحّد لجميع المواسم",font=F(13),fill="#263d32",anchor="mm",direction="rtl",language="ar")
    d.rectangle((245,850,960,891),fill="#f5faf6")
    d.text((600,871),"تطور مؤشر الغطاء النباتي عبر المواسم الشتوية",font=F(18,True),fill="#163c32",anchor="mm",direction="rtl",language="ar")
    # Arabic annotation for the highlighted seasonal value.
    d.text((112,1060),"متوسط NDVI الوطني",font=F(12,True),fill="#263d32",anchor="mm",direction="rtl",language="ar")
    # Correct season order explicitly with LTR directional marks.
    d.rectangle((660,62,1150,96),fill="#123b32")
    label=f"الموسم الشتوي: \u202a{season}\u202c  |  الإطار {idx:02d}/24"
    d.text((1135,79),label,font=F(16),fill="#dceee4",anchor="ra",direction="rtl",language="ar")
    return im
gifp=OUT/"06_syria_arabic_through_time_2001_2025.gif"
g=Image.open(gifp); durations=[]; frames=[]
for i in range(g.n_frames):
    g.seek(i); durations.append(g.info.get("duration",850))
    season=f"{2001+i}-{2002+i}"
    frames.append(polish(g.copy(),season,i+1).convert("P",palette=Image.Palette.ADAPTIVE,colors=256))
frames[0].save(gifp,save_all=True,append_images=frames[1:],duration=durations,loop=0,optimize=True,disposal=2)
static=[("06a_winter_2001_2002.png","2001-2002",1),("06b_highest_ndvi_2018_2019.png","2018-2019",18),("06c_lowest_ndvi_2007_2008.png","2007-2008",7),("06d_winter_2024_2025.png","2024-2025",24)]
for name,season,idx in static:
    p=OUT/name
    polish(Image.open(p),season,idx).save(p,optimize=True)
print("POLISHED_ARABIC_GIF",gifp.stat().st_size,"bytes","frames",len(frames))
