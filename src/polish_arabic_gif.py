from pathlib import Path
p=Path("src/build_arabic_syria_gif.py")
s=p.read_text(encoding="utf-8")
s=s.replace('cb.set_label("NDVI | fixed colour scale across all seasons",fontsize=9)','cb.set_label("",fontsize=9)')
s=s.replace('ax2.set_ylabel("National mean NDVI",fontsize=8)','ax2.set_ylabel("",fontsize=8)')
s=s.replace('ax2.set_title("Winter-season vegetation index | 24 seasons",fontsize=11,fontweight="bold",color="#163c32",pad=8)','ax2.set_title("",fontsize=11)')
s=s.replace('f"الموسم الشتوي {season.replace(\\'-\\', \\'–\\')}  |  {idx+1:02d}/24"','f"الإطار {idx+1:02d}/24  |  الموسم الشتوي  \\\\u202a{season}\\\\u202c"')
needle='dr=ImageDraw.Draw(frame)\n    dr.rounded_rectangle((24,14,frame.width-24,102),radius=17,fill="#123b32")'
insert='''dr=ImageDraw.Draw(frame)
    # Arabic chart labels are drawn with RTL shaping after the scientific plot is rendered.
    dr.text((frame.width//2, 827), "مؤشر الغطاء النباتي NDVI | مقياس لوني موحّد لجميع المواسم",
            font=font(13), fill="#263d32", anchor="mm", direction="rtl", language="ar")
    dr.text((frame.width//2, 872), "تطور مؤشر الغطاء النباتي عبر المواسم الشتوية",
            font=font(18,True), fill="#163c32", anchor="mm", direction="rtl", language="ar")
    dr.text((118, 1060), "متوسط NDVI الوطني", font=font(12,True),
            fill="#263d32", anchor="mm", direction="rtl", language="ar")
    dr.rounded_rectangle((24,14,frame.width-24,102),radius=17,fill="#123b32")'''
s=s.replace(needle,insert)
p.write_text(s,encoding="utf-8")
print("PATCHED", 'Arabic chart titles' in s, 'متوسط NDVI الوطني' in s)
