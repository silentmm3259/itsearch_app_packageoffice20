class font_manager:
    @staticmethod
    def get_persian_font(size=12, weight="normal"):
        # بازگشت یک فونت پیش‌فرض (می‌توانید به دلخواه تغییر دهید)
        from tkinter.font import Font
        return Font(family="Vazir", size=size, weight=weight)

    @staticmethod
    def configure_style_fonts(style):
        # تابع نمونه برای سازگاری با کد اصلی
        pass 