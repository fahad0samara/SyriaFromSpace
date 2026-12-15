from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"outputs"/"social_linkedin"
FB="C:/Windows/Fonts/arialbd.ttf"; FR="C:/Windows/Fonts/arial.ttf"
def f(n,b=False): return ImageFont.truetype(FB if b else FR,n,layout_engine=ImageFont.Layout.RAQM)
def polish(src,season):
    im=src.convert("RGB")
    d=ImageDraw.Draw(im)
    W,H=im.size
    # Remove only the malformed Matplotlib-rendered text; preserve plot, grid, axes and data.
    d.rectangle((360,1137,1450,1207),fill="#f7faf7")
    d.text((900,1170),"مؤشر الغطاء النباتي NDVI  |  مقياس لوني موحّد لجميع المواسم",
           font=f(20),fill="#263d32",anchor="mm",direction="rtl",language="ar")
    d.rectangle((1080,1225,1745,1295),fill="#fbfdfb")
    d.text((1410,1260),"متوسط NDVI الوطني حسب الموسم الشتوي",
           font=f(22,True),fill="#163c32",anchor="mm",direction="rtl",language="ar")
    # Cover malformed y-axis title and replace it with a correctly shaped vertical Arabic label.
    d.rectangle((0,1400,92,1810),fill="#fbfdfb")
    layer=Image.new("RGBA",(430,48),(0,0,0,0))
    ld=ImageDraw.Draw(layer)
    ld.text((215,24),"متوسط NDVI الوطني",font=f(19,True),fill="#263d32",
            anchor="mm",direction="rtl",language="ar")
    layer=layer.rotate(90,expand=True,resample=Image.Resampling.BICUBIC)
    im.paste(layer,(28,1485),layer)
    d=ImageDraw.Draw(im)
    # Replace the x-axis label.
    d.rectangle((520,1985,1290,2075),fill="#f7faf7")
    d.text((900,2025),"الموسم الشتوي",font=f(20,True),fill="#263d32",
           anchor="mm",direction="rtl",language="ar")
    # Replace the two extrema annotations with shaped Arabic labels.
    d.rectangle((1240,1270,1515,1345),fill="#fbfdfb")
    d.text((1378,1305),f"الأعلى  0.286",font=f(19,True),fill="#087443",
           anchor="mm",direction="rtl",language="ar")
    d.rectangle((400,1835,690,1915),fill="#fbfdfb")
    d.text((545,1875),f"الأدنى  0.148",font=f(19,True),fill="#b54c35",
           anchor="mm",direction="rtl",language="ar")
    return im
gif=OUT/"07_syria_ndvi_map_chart_professional.gif"
g=Image.open(gif); frames=[]; durations=[]
for i in range(g.n_frames):
    g.seek(i); frames.append(polish(g.copy(),i).convert("P",palette=Image.Palette.ADAPTIVE,colors=256))
    durations.append(g.info.get("duration",950))
frames[0].save(gif,save_all=True,append_images=frames[1:],duration=durations,loop=0,optimize=True,disposal=2)
files=["07a_2001_2002.png","07b_peak_2018_2019.png","07c_low_2007_2008.png","07d_2024_2025.png"]
for name in files:
    p=OUT/name
    if p.exists():
        im=Image.open(p)
        # static frame dates and highlighted values are the same; this helper draws common Arabic labels.
        # Avoid reprocessing the GIF's first-frame export here; export canonical frames below instead.
for name,idx in zip(files,[0,17,6,23]):
    g.seek(idx)
    polish(g.copy(),idx).save(OUT/name,optimize=True,dpi=(300,300))
print("ARABIC_LAYOUT_POLISHED",gif.stat().st_size,"bytes","frames",len(frames),"size",frames[0].size)
