# ممیزی نهایی SENTINEL v8.15.1

## محدوده تغییر

رفع تداخل احتمالی ناوبری Mini App با Back سیستم اندروید و باقی‌ماندن Handlerهای Telegram پس از خروج یا مخفی‌شدن WebView.

## نتیجه فنی

- Closing Confirmation اجباری حذف شد.
- Vertical Swipe استاندارد تلگرام فعال است.
- Back Handler فقط هنگام بازبودن Modal ثبت می‌شود.
- در صفحه اصلی و صفحات عادی، Handler به‌طور کامل با `offClick` جدا و BackButton مخفی می‌شود.
- هنگام `pagehide`، `beforeunload` و مخفی‌شدن صفحه، Cleanup کامل انجام می‌شود.
- هنگام بازگشت، Handler بدون ثبت تکراری و فقط در صورت نیاز نصب می‌شود.
- پیش از `Telegram.WebApp.close()` نیز Cleanup اجرا می‌شود.
- MainButton و BackButton پنهان‌شده از WebView باقی نمی‌مانند.

## آزمون‌ها

- کل تست‌های اجراشده: 298
- پاس: 294
- Skip محیطی: 4
- Fail: 0
- تست اختصاصی Back Navigation: پاس
- تست قرارداد Frontend/Backend: پاس
- تست کامل English UI: پاس
- JavaScript syntax: پاس
- Billing smoke: 60 از 60
- مغایرت Billing: صفر
- Security Scan: پاس
- Circular Import: پاس
- Dependency Boundary: پاس
- Offline Staging: پاس
- Load Smoke: 24 از 24
- Release Gate روی ZIP استخراج‌شده: پاس

## پوشش و محدودیت‌های محیط محلی

- Coverage کل: 17٪
- Coverage مسیرهای حیاتی: 69٪
- چهار تست به دلیل نبود Runtime واقعی `python-telegram-bot` در محیط محلی Skip شدند.
- اجرای مستقیم `python main.py --check` در این محیط به دلیل نصب‌نبودن پکیج Telegram قابل تأیید نبود؛ Dependency موردنیاز با نسخه `22.8` داخل Requirements پروژه ثبت شده و در Docker نصب می‌شود.
- Docker Engine، WebView واقعی Telegram Android، PostgreSQL، Redis و Railway Staging در محیط محلی در دسترس نبودند؛ رفتار نهایی دکمه Back باید پس از Deploy روی گوشی کنترل شود.

## وضعیت انتشار

بسته Candidate از نظر یکپارچگی ZIP، Runtime Bundle، نسخه، Assetهای Mini App و Release Gate تأیید شده است. تأیید Production واقعی وابسته به Deploy روی Railway و تست دستگاه است.
