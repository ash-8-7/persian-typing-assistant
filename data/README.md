# فرهنگ واژگان

برنامه فایل `persian-core.tsv` را مستقیم از مخزن Persian Lexicon می‌خواند و آن را داخل این پروژه کپی نمی‌کند.

مسیر پیش‌فرض روی ویندوز:

`%USERPROFILE%\Desktop\code\persian-lexicon-0.1.0\dist\persian-core.tsv`

اگر فایل جای دیگری است، متغیر محیطی `PERSIAN_LEXICON_PATH` را تنظیم کن یا مقدار `DICTIONARY_PATH` را در `app/config.py` تغییر بده. ساختار مورد انتظار TSV شامل ستون‌های `word`, `frequency_score` و `status` است.
