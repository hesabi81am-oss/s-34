# گزارش نهایی اصلاح و یکپارچه‌سازی SENTINEL v8.13.0

## نتیجه اجرایی

این نسخه مسیر خرید ریالی و تتر را به یک گردش‌کار کاملاً دستی و مشترک تبدیل می‌کند. کاربر برای هر پرداخت مبلغ‌دار باید تصویر رسید ارسال کند؛ TXID تتر اختیاری است و هیچ سرویس بلاکچین یا وضعیت خودکار نمی‌تواند اشتراک را فعال کند. ادمین همان سفارش و همان رسید را از ربات یا مینی‌اپ می‌بیند و فقط با تأیید دستی ادمین، Entitlement و لینک یک‌بارمصرف تلگرام ساخته می‌شوند.

## جریان نهایی خرید

1. کاربر پلن و روش پرداخت «کارت بانکی» یا «تتر» را انتخاب می‌کند.
2. Quote دارای مبلغ دقیق، زمان انقضا و Snapshot اطلاعات پرداخت ساخته می‌شود.
3. برای مبلغ بالاتر از صفر، تصویر رسید اجباری است؛ TXID فقط اطلاعات کمکی اختیاری است.
4. سفارش همیشه با وضعیت `pending` ثبت می‌شود؛ حتی سفارش رایگان یا تخفیف ۱۰۰٪ خودکار فعال نمی‌شود.
5. رسید و سفارش در ربات و مینی‌اپ به یک Order ID مشترک متصل‌اند.
6. فقط سفارش `pending` قابل Claim توسط ادمین است.
7. تأیید از ربات و مینی‌اپ هر دو وارد `vip_payment_orchestrator` می‌شوند.
8. لینک یک‌بارمصرف ساخته و پیش از Finalize در سفارش ذخیره می‌شود.
9. Order و Entitlement در تراکنش دیتابیس نرمال‌شده نهایی می‌شوند.
10. وضعیت به ربات Project، کد تخفیف مصرف و لینک برای کاربر ارسال می‌شود.
11. اگر اعلان تلگرام ناموفق باشد، Order تأییدشده باقی می‌ماند و اعلان با Backoff مجدداً ارسال می‌شود.

## State Machine سخت‌گیرانه

- `pending → approving → approved`
- `pending → rejected | cancelled | needs_receipt | expired`
- `rejected | cancelled | expired → pending` فقط با ارسال مجدد معتبر
- `approved` وضعیت نهایی است و به `rejected` یا `cancelled` برنمی‌گردد.
- دو ادمین نمی‌توانند یک سفارش را هم‌زمان تأیید کنند.
- دو درخواست هم‌زمان یک کاربر نمی‌توانند دو سفارش باز بسازند.

## ایمنی Crash و لینک تلگرام

بازیابی Approval دو‌مرحله‌ای است. اگر Worker پس از ساخت لینک و پیش از Finalize قطع شود، سفارش به مالک سیستمی بازیابی منتقل می‌شود و تا زمانی که Telegram لغو لینک قدیمی را تأیید نکرده است، سفارش `approving` و قفل باقی می‌ماند. فقط پس از لغو قطعی لینک، سفارش دوباره `pending` می‌شود. در نتیجه لینک قدیمی و تأیید جدید هم‌زمان فعال نمی‌شوند.

## یکپارچگی ربات و مینی‌اپ

- سرویس تأیید مشترک برای هر دو رابط
- Projection سفارش، رسید، وضعیت، تاریخ انقضا و لینک به نمای ربات
- مشاهده و تأیید/رد رسید از پنل ادمین مینی‌اپ
- مشاهده و تأیید/رد همان سفارش از Callbackهای ربات
- Idempotency نهایی؛ پاسخ میانی `approving` جای نتیجه نهایی ذخیره نمی‌شود.
- Retry اعلان ادمین و کاربر
- دکمه تأیید فقط برای `pending`
- رسید اجباری برای کارت و تتر
- TXID تتر اختیاری

## قیمت‌گذاری

مبلغ تومان با عدد صحیح ذخیره می‌شود. Schema PostgreSQL ستون‌های مالی را به `BIGINT` تبدیل می‌کند. محاسبه تتر در ربات و مینی‌اپ از موتور مشترک `Decimal` با دقت شش رقم استفاده می‌کند؛ بنابراین اختلاف قبلی دو رقم/شش رقم حذف شده است. نرخ صفر، منفی، NaN یا نامعتبر پذیرفته نمی‌شود.

## دیتابیس

Schema Revision: **8**

کنترل‌های افزوده‌شده:

- قفل Advisory تراکنشی PostgreSQL برای سفارش‌های یک کاربر
- Index صف بررسی سفارش، Quote منقضی و رسید سفارش
- Audit سفارش، رسید، Quote و Entitlement
- شناسایی سفارش مبلغ‌دار بدون رسید
- شناسایی Entitlement فعال برای سفارش غیرتأییدشده
- شناسایی سفارش Approved بدون Entitlement
- شناسایی چند سفارش باز برای یک کاربر
- شناسایی رسید Orphan یا متعلق به کاربر دیگر
- شناسایی Claim رهاشده و لینک باطل‌نشده
- Repair خودکار فقط برای موارد قطعی و غیرمالی
- ممنوعیت Repair خودکار تناقض مالی

Railway `preDeployCommand` پس از Migration این Audit را اجرا می‌کند و در صورت وجود تناقض بحرانی، Deploy را Fail-Closed متوقف می‌کند.

## تست‌های اجراشده

- **۱۳۹ تست خودکار کشف و اجرا شد.**
- **۱۳۹ تست پاس؛ صفر شکست؛ صفر Skip**
- Compile کامل Python: پاس
- Dependency Boundary: پاس
- Circular Import: پاس
- Security Scan داخلی: پاس
- ساخت Mini App assets: پاس
- JavaScript Syntax: پاس
- Smoke هم‌زمانی دیتابیس: ۲۴/۲۴
- Smoke پرداخت دستی: ۶۰/۶۰
- در Smoke پرداخت: ۱۵ رد و ارسال مجدد، ۹ خطای شبیه‌سازی‌شده Telegram، صفر تناقض Integrity
- Stress Repository: ۱۲۰ چرخه کامل پرداخت و Entitlement
- State Machine: ۷۵ سناریوی پارامتری

## پوشش تست

- پوشش کل سورس قابل‌اندازه‌گیری: **۵٪**
- پوشش Critical Set فعلی پروژه: **۳۷٪**
- پوشش مجموعه فایل‌های هسته پرداخت این مرحله: حدود **۵۴٪**
- `modules/vip_order_state.py`: **۸۵٪**
- `repositories/v2/commerce.py`: **۶۲٪**
- `repositories/v2/idempotency.py`: **۷۵٪**
- `modules/payment_pricing.py`: **۱۰۰٪**

عدد پوشش کل پایین است، چون پروژه بسیار بزرگ است و ماژول‌های سیگنال، ژورنال، پوزیشن، اتوماسیون و ده‌ها بخش قدیمی هنوز تست متناسب با اندازه خود ندارند. این نسخه ادعای پوشش کامل کل ربات را نمی‌کند.

## مواردی که در این محیط قابل Attest نبودند

- اجرای Runtime واقعی `python-telegram-bot`
- `main.py --check` با تمام Dependencyهای Production
- Docker Build بدون Cache و Image Digest
- PostgreSQL واقعی Railway
- Redis واقعی
- Bot Token، کانال خصوصی و لینک واقعی Telegram
- Ruff، Bandit و Mypy رسمی؛ این ابزارها در محیط محلی نصب نبودند.
- Lock ترانزیتی کامل و Hash‌دار Python 3.12
- Commit SHA

این موارد داخل `QUALITY_PROOF.json` به‌عنوان Deferred ثبت شده‌اند و پنهان نشده‌اند. بنابراین کانال انتشار **candidate** است.

## فایل‌های اصلی افزوده یا اصلاح‌شده

- `modules/vip_order_state.py`
- `modules/payment_pricing.py`
- `repositories/v2/commerce.py`
- `repositories/v2/idempotency.py`
- `services/vip_payment_orchestrator.py`
- `services/vip_order_projection.py`
- `services/vip_entitlement_projection.py`
- `services/vip_discount_bridge.py`
- `services/actions_v2/commerce.py`
- `core/miniapp_server.py`
- `bot_runtime/commerce_calculator.py`
- `bot_runtime/runtime_jobs.py`
- `core/storage/schema.py`
- `scripts/vip_database_integrity.py`
- `scripts/manual_payment_smoke.py`
- `scripts/predeploy_migrate.py`
- `scripts/quality_gate.py`
- `scripts/coverage_gate_worker.py`
- `webapp/src/commerce-support.js`
- `webapp/src/shell-events.js`

## حکم نهایی

این بسته برای **Deploy در Railway Staging و تست با حساب/کانال واقعی** آماده است. مسیر مالی دستی، State Machine، دیتابیس و ارتباط ربات/مینی‌اپ در تست‌های محلی و Stress اصلاح و تأیید شده‌اند. برای اعلام Production Attested باید Deferredهای بالا در محیط Docker/Railway واقعی پاس شوند و پوشش تست کل سامانه به آستانه تعریف‌شده برسد.
