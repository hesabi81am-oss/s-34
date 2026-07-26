# یادداشت انتشار SENTINEL v8.14.0

## تمرکز نسخه
این نسخه یک مرحله سخت‌سازی مینی‌اپ، داده بازار، واچ‌لیست، ژورنال، قرارداد Frontend/Backend و خط کیفیت انتشار است.

## اصلاحات اصلی
- طبقه‌بندی مرکزی و یکسان نمادهای فارکس، فلزات، شاخص‌ها و کریپتو؛ نمادهایی مانند `XRPUSD`، `ADAUSD` و `BTC/USDT` دیگر اشتباه دسته‌بندی نمی‌شوند.
- رد قطعی قیمت‌های صفر، منفی، `NaN` و بی‌نهایت در تمام ورودی‌های قیمت.
- اجماع چند منبع، حذف Outlier، محاسبه پراکندگی، Confidence، Provider Count و Last-Known-Good برای قیمت بازار.
- Quote زنده واچ‌لیست در Backend غنی می‌شود و Frontend ابتدا همان Quote معتبر را مصرف می‌کند.
- مسیرهای ژورنال شامل افزودن، حذف، نتیجه، Partial Close، Import CSV، آمار و خروجی PDF تست شدند.
- نمایش سیگنال بر اساس Visibility/Destination و سطح VIP یکسان شد.
- حذف Signal در دیتابیس نرمال‌شده به‌صورت FK-safe اصلاح شد.
- قرارداد تمام Actionهای استفاده‌شده در JavaScript با Registry سمت Backend بررسی می‌شود.
- قرارداد تمام APIهای استفاده‌شده در Frontend با Routeهای FastAPI بررسی می‌شود.
- Bootstrap، Session، CSRF، Origin، Idempotency، Receipt Upload، Support Attachment، Webhook و Static Cache تست شدند.
- اجرای Coverage در خط انتشار از مدل subprocess مستعد Hang به Worker ایزوله و قطعی منتقل شد.
- Docker Quality دیگر Coverage را با آستانه صفر قبول نمی‌کند.

## کیفیت نسخه
- تست کشف‌شده: 253
- تست پاس: 248
- تست Skip وابسته به Runtime واقعی Telegram: 5
- تست Fail: صفر
- پوشش Branch-aware سطح حیاتی مینی‌اپ و معامله‌گری: 77٪
- پوشش `core/miniapp_server.py`: 70٪
- پوشش کل مخزن: 13٪

این نسخه Release Candidate است؛ اتصال واقعی Telegram/Webhook/PostgreSQL/Redis روی Railway باید پس از Deploy تأیید شود.
