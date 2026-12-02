<p align="center">
    <img src="logo.webp" width="200" alt="egyptian-national-id logo">
</p>

# egyptian-national-id — مكتبة الرقم القومي المصري

[![tests](https://github.com/baselprof2020/egyptian-national-id/actions/workflows/tests.yml/badge.svg)](https://github.com/baselprof2020/egyptian-national-id/actions)
[![PyPI version](https://img.shields.io/pypi/v/egyptian-national-id.svg)](https://pypi.org/project/egyptian-national-id/)
[![Python versions](https://img.shields.io/pypi/pyversions/egyptian-national-id.svg)](https://pypi.org/project/egyptian-national-id/)
[![Downloads](https://img.shields.io/pypi/dm/egyptian-national-id)](https://pypi.org/project/egyptian-national-id/)

مكتبة بايثون لتحليل أرقام الرقم القومي المصري والتحقق منها —
**تعمل بالكامل على جهازك، بدون إنترنت، وبدون أي مكتبات خارجية**.

[Read in English](README.md)

> كل الأرقام الموجودة في هذا التوثيق **أرقام صناعية (synthetic)** أُنشئت
> لغرض الشرح والاختبارات، ولا تخص أي شخص حقيقي.

## المميزات

- تحليل الرقم القومي (١٤ رقمًا) إلى مكوناته: تاريخ الميلاد، ومحافظة
  الميلاد (بالإنجليزية والعربية)، والنوع، والرقم التسلسلي.
- تحقق بنيوي مع رسائل خطأ واضحة لكل حالة: طول خاطئ، أو حروف غير رقمية،
  أو رقم قرن غير صالح، أو تاريخ ميلاد مستحيل أو في المستقبل، أو كود
  محافظة غير معروف.
- قبول الأرقام العربية المشرقية (٠١٢٣٤٥٦٧٨٩) والأرقام الفارسية
  (۰۱۲۳۴۵۶۷۸۹)، والمسافات والشرطات داخل الرقم.
- حساب العمر (`age` و `age_on(date)`).
- أداة سطر أوامر: `egyptian-national-id`.
- دعم الأنواع (`py.typed`)، بايثون 3.9 فأحدث، رخصة MIT.

## ⚠️ ملحوظة صادقة بخصوص رقم التحقق (الرقم الأخير)

الخوارزمية الرسمية لرقم التحقق **غير منشورة** من الجهات المصرية.
هذه المكتبة تستخدم الأسلوب الشائع الذي توصل إليه المجتمع بالهندسة
العكسية (أوزان `[2, 7, 6, 5, 4, 3, 2, 7, 6, 5, 4, 3, 2]` على الأرقام
من ١ إلى ١٣ بنظام mod-11).

ولأن هذا الأسلوب غير رسمي، فإن **التحقق من رقم التحقق اختياري ومغلق
افتراضيًا**: الدالتان `parse()` و `is_valid()` لا ترفضان أي رقم بسبب
رقم التحقق إلا إذا مررت `verify_checksum=True`. وبالتالي فعدم تطابق
رقم التحقق لا يثبت وحده أن رقمًا حقيقيًا غير صالح.

## التثبيت

```bash
pip install egyptian-national-id
```

## مثال سريع

```python
from egyptian_national_id import parse, is_valid

# رقم صناعي للشرح فقط (ليس رقم شخص حقيقي)
nid = parse("29503082904221")

print(nid.birth_date)           # 1995-03-08
print(nid.governorate_name_ar)  # الأقصر
print(nid.governorate_name_en)  # Luxor
print(nid.gender)               # female
print(nid.age)                  # العمر حتى اليوم

print(is_valid("29503082904221"))                        # True
print(is_valid("123"))                                   # False
print(is_valid("29503082904221", verify_checksum=True))  # True (اختياري)

# الأرقام العربية والمسافات والشرطات مقبولة:
print(parse("٢٩٥٠٣٠٨٢٩٠٤٢٢١").governorate_name_ar)  # الأقصر
```

## مكونات الرقم

| الأرقام | المعنى |
| ------- | ------ |
| ١ | القرن: `2` = مواليد 1900–1999، و `3` = مواليد 2000–2099 |
| ٢–٧ | تاريخ الميلاد (`YYMMDD`) |
| ٨–٩ | كود محافظة الميلاد (مثال: `01` القاهرة، `29` الأقصر، `88` مولود بالخارج) |
| ١٠–١٣ | الرقم التسلسلي؛ والرقم ١٣ يحدد النوع (فردي = ذكر، زوجي = أنثى) |
| ١٤ | رقم التحقق (انظر الملحوظة أعلاه) |

## استخدام سطر الأوامر

```bash
egyptian-national-id 29503082904221
egyptian-national-id 29503082904221 --json
```

كود الخروج `0` للرقم الصالح بنيويًا و `1` للرقم غير الصالح، مع طباعة
سبب الخطأ على stderr. أضف `--verify-checksum` لفرض التحقق من رقم
التحقق (غير الرسمي) أيضًا.

## الخصوصية

المعالجة **محلية بالكامل وبدون إنترنت**: المكتبة لا تحتوي أي كود شبكي
وليس لها أي اعتماديات، والرقم الذي تحلله لا يغادر جهازك أبدًا.

## خارج النطاق عمدًا

المكتبة تحلّل الأرقام وتتحقق منها فقط؛ هي **لا تولّد ولا تصنع** أرقامًا
قومية كاملة. (دالة `compute_check_digit` موجودة فقط لأن التحقق
يحتاجها.)

## المساهمة

انظر [CONTRIBUTING.md](CONTRIBUTING.md). لا تنشر أبدًا رقمًا قوميًّا
حقيقيًّا لأي شخص في بلاغ أو اختبار أو مثال؛ أنشئ أرقامًا صناعية بدلًا
من ذلك.

## الرخصة

MIT — انظر [LICENSE](LICENSE). حقوق النشر (c) 2026 Mahmoud.
