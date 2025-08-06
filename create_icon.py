from PIL import Image, ImageDraw, ImageFont
import os

def create_icon():
    # ابعاد آیکون (ویندوز معمولاً از 256x256 پشتیبانی می‌کند)
    size = 256
    
    # ایجاد یک تصویر جدید با پس‌زمینه شفاف
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # رنگ‌ها
    background_color = (41, 128, 185)  # آبی
    text_color = (255, 255, 255)      # سفید
    
    # کشیدن دایره پس‌زمینه
    draw.ellipse([(10, 10), (size-10, size-10)], fill=background_color)
    
    try:
        # سعی در استفاده از فونت سیستم
        font_size = size // 2
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        # اگر فونت یافت نشد، از فونت پیش‌فرض استفاده کن
        font = ImageFont.load_default()
    
    # متن وسط آیکون
    text = "IT"
    
    # محاسبه اندازه متن
    text_bbox = draw.textbbox((0, 0), text, font=font)
    text_width = text_bbox[2] - text_bbox[0]
    text_height = text_bbox[3] - text_bbox[1]
    
    # محاسبه موقعیت متن برای قرارگیری در مرکز
    x = (size - text_width) // 2
    y = (size - text_height) // 2
    
    # کشیدن متن
    draw.text((x, y), text, font=font, fill=text_color)
    
    # ذخیره آیکون
    icon_path = "icon.ico"
    img.save(icon_path, format='ICO', sizes=[(256, 256)])
    print(f"آیکون با موفقیت در {os.path.abspath(icon_path)} ذخیره شد.")

if __name__ == "__main__":
    create_icon()
