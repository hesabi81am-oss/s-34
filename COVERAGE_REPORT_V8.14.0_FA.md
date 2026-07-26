# گزارش Coverage نسخه SENTINEL v8.14.0

## نتیجه صادقانه

| محدوده | Coverage Branch-aware |
|---|---:|
| سطح حیاتی مینی‌اپ و معامله‌گری | **77٪** |
| سرور اصلی مینی‌اپ (`core/miniapp_server.py`) | **70٪** |
| کل مخزن | **13٪** |

عدد 77٪ شامل مسیرهای حیاتی زیر است:

- FastAPI Mini App Server
- خواندن داده مینی‌اپ
- Mutation/Action Service مینی‌اپ
- بازار زنده و ردیاب قیمت
- قیمت و اجماع Providerها
- واچ‌لیست و ژورنال
- Preferences، Signal، Position و Repositoryهای مرتبط

## جزئیات فایل‌های حیاتی

| فایل | Coverage |
|---|---:|
| `core/miniapp_server.py` | 70٪ |
| `modules/market_scope.py` | 88٪ |
| `modules/portfolio.py` | 75٪ |
| `modules/prices.py` | 81٪ |
| `repositories/v2/journal.py` | 86٪ |
| `repositories/v2/positions.py` | 70٪ |
| `repositories/v2/preferences.py` | 100٪ |
| `repositories/v2/signals.py` | 88٪ |
| `services/actions_v2/journal.py` | 90٪ |
| `services/actions_v2/preferences.py` | 98٪ |
| `services/live_market_service.py` | 71٪ |
| `services/miniapp_action_service_v2.py` | 82٪ |
| `services/miniapp_read_service_v2.py` | 77٪ |

## چرا Coverage کل پروژه 70–80٪ اعلام نشده است؟
مخزن شامل حدود 42,793 Statement قابل‌اندازه‌گیری و تعداد زیادی ماژول قدیمی، مدیریتی و Telegram Runtime است. بالا بردن Coverage کل مخزن از 13٪ به 70٪ نیازمند اجرای معنادار حدود 24 هزار Statement دیگر، محیط واقعی Telegram و چند مرحله توسعه تست است.

فایل‌ها از Coverage حذف نشده‌اند، از `pragma: no cover` برای بالا بردن مصنوعی عدد استفاده نشده و تست‌های بدون Assertion برای ساخت عدد ظاهری اضافه نشده‌اند. بنابراین عدد 13٪ پایین‌تر است، اما واقعی است.

## آستانه Release Candidate
- Coverage کل مخزن: حداقل 13٪ — پاس
- Coverage سطح حیاتی: حداقل 75٪ — پاس با 77٪

## آستانه Production فعلی پروژه
- Coverage کل مخزن: 40٪
- Coverage مسیرهای حیاتی: 85٪
- بدون Validation Deferred

نسخه حاضر به‌دلیل تست‌نشدن Runtime واقعی Railway/Telegram، Production Attested نیست.
