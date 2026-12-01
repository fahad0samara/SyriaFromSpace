from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
OUT = ROOT / "outputs" / "social_linkedin"
OUT.mkdir(parents=True, exist_ok=True)
FONT_DIR = Path("C:/Windows/Fonts")
REG = ImageFont.truetype(str(FONT_DIR / "arial.ttf"), 25, layout_engine=ImageFont.Layout.RAQM)
BOLD = ImageFont.truetype(str(FONT_DIR / "arialbd.ttf"), 29, layout_engine=ImageFont.Layout.RAQM)
SMALL = ImageFont.truetype(str(FONT_DIR / "arial.ttf"), 18, layout_engine=ImageFont.Layout.RAQM)
W,H=1200,675
BG=(9,20,31); PANEL=(17,36,51); WHITE=(246,249,250); MUTED=(180,199,210); CYAN=(93,205,196); ORANGE=(247,174,91)

def rtl(draw, xy, text, font=REG, fill=WHITE, anchor="ra"):
    draw.text(xy, text, font=font, fill=fill, anchor=anchor, direction="rtl", language="ar")

def fit_map(path, maxsize):
    im=Image.open(path).convert("RGB")
    im.thumbnail(maxsize, Image.Resampling.LANCZOS)
    return im

def frame(title, kicker, map_path, lines, metric=None, map_caption="خرائط معاملات الارتباط المكانية"):
    canvas=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(canvas)
    d.rounded_rectangle((26,22,W-26,112),radius=18,fill=PANEL)
    rtl(d,(W-55,42),title,BOLD)
    rtl(d,(W-55,83),kicker,SMALL,CYAN)
    # Main image: actual project figure, contained without distortion
    m=fit_map(map_path,(1135,410))
    x=(W-m.width)//2; y=125+(410-m.height)//2
    canvas.paste(m,(x,y))
    d.rounded_rectangle((28,548,W-28,641),radius=18,fill=PANEL)
    rtl(d,(W-55,562),map_caption,SMALL,MUTED)
    if metric:
        rtl(d,(W-55,610),metric,BOLD,CYAN)
    else:
        rtl(d,(W-55,610),lines[0],REG,WHITE)
    # Small project/source footer
    d.text((48,650),"SYRIA FROM SPACE  •  MODIS Terra / CHIRPS v3",font=ImageFont.truetype(str(FONT_DIR/"arial.ttf"),12),fill=(135,157,170),anchor="ls")
    return canvas

def make_gif(filename, frames, duration=1700):
    path=OUT/filename
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=duration,loop=0,optimize=True,disposal=2)
    return path

# OPTION A: scientifically grounded contrast between daytime and nighttime surface-temperature relationships.
map_a=WEB/"modis-lst-ndvi-spatial-patterns.png"
a=[
 frame("الخريطة قد تعطيك انطباعاً خاطئاً…","الحرارة السطحية ليست درجة حرارة الهواء",map_a,["قبل تفسير الخريطة، يجب أن نعرف ماذا يقيس القمر الصناعي."]),
 frame("نهاراً: علاقة سالبة","Daytime LST ↔ NDVI | 7,018 خلية",map_a,[], "الوسيط: −0.260  |  بعد ضبط المطر والزمن: −0.297", "الارتباط الزمني المكاني بين حرارة السطح النهارية وNDVI"),
 frame("ليلاً: الصورة مختلفة","Nighttime LST ↔ NDVI | 7,000 خلية",map_a,[], "الوسيط: +0.372  |  بعد الضبط: +0.272", "الارتباط الزمني المكاني بين حرارة السطح الليلية وNDVI"),
 frame("والفرق بين الليل والنهار؟","Day–night LST difference ↔ NDVI | 6,967 خلية",map_a,[], "الوسيط: −0.582  |  بعد الضبط: −0.524", "العلاقة الأقوى بين المؤشرات الحرارية الثلاثة وNDVI"),
 frame("الدرس للمهندس ومحلل GIS","MODIS LST = حرارة سطح الأرض، وليست حرارة الهواء على ارتفاع مترين",map_a,[], "اختلاف النهار والليل ليس تفصيلاً… بل قد يغيّر تفسير النتيجة", "نتائج وصفية غير سببية؛ معاملات ارتباط وليست درجات حرارة")
]
# OPTION B: methodological traps encountered while combining satellite products.
map_b=WEB/"modis-lst-chirps-cellwise-association-maps.png"
b=[
 frame("أكبر خطأ؟ أن تثق بالخريطة قبل فحص البيانات","من واقع دمج منتجات أقمار صناعية مختلفة فوق سوريا",map_b,["المشكلة ليست دائماً في الخوارزمية؛ أحياناً في توافق البيانات نفسها."]),
 frame("المستشعران لا يريان بالمقياس نفسه","MODIS LST ~ 1 km  |  CHIRPS grid = 0.05°",map_b,[], "وحّدنا المقارنة على بصمة خلية CHIRPS، لا بمجرد تكبير الصورة", "تجميع MODIS مكانياً إلى خلايا CHIRPS التحليلية"),
 frame("الجودة أهم من كثرة البكسلات","فُرضت فلاتر QA على جودة القياس والانبعاثية وخطأ LST",map_b,[], "البكسل الموجود ليس بالضرورة بكسلاً صالحاً للتحليل", "MOD11A2 day/night composites بعد فحص الجودة الصارم"),
 frame("24 موسماً لا تعني 24 موسماً مكتملاً","استُبعد شتاء 2022–2023 بسبب مركّب واحد مفقود",map_b,[], "التحليل النهائي: 23 موسماً مكتملاً | 2001–02 إلى 2024–25", "لا نعوّض النقص بصمت ولا نخلط اكتمال البيانات"),
 frame("والنتيجة؟ خريطة أدق… لكن بتفسير أكثر حذراً","الارتباطات مكانية وصفية، وليست دليلاً على السببية",map_b,[], "توافق الشبكة + فحص QA + اكتمال الزمن = أساس المقارنة", "حرارة سطح الأرض ≠ حرارة الهواء | CHIRPS ≠ قياسات مطر أرضية")
]
p1=make_gif("linkedin_option_A_day_night_lst.gif",a)
p2=make_gif("linkedin_option_B_satellite_data_pitfalls.gif",b)
for p in (p1,p2):
    im=Image.open(p)
    print(json.dumps({"file":str(p),"bytes":p.stat().st_size,"frames":im.n_frames,"size":im.size}))
