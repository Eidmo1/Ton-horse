# 🛒 Ton Work Bot

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Telegram](https://img.shields.io/badge/Telegram-Bot-blue)](https://t.me/TonWorkBot)

> منصة خدمات حرة + إعلانات مدفوعة على شبكة TON

## 📋 المميزات

### 🛒 للمستخدمين
- ✅ تصفح الخدمات بأقسامها (8 تصنيفات)
- ✅ شراء الخدمات بدفع آمن بـ TON
- ✅ عرض الخدمات للبيع وكسب الأرباح
- ✅ متابعة الطلبات والمبيعات

### 📢 للمعلنين
- ✅ نشر إعلان بـ 0.5 - 5 TON
- ✅ إحصائيات المشاهدات والنقرات
- ✅ تفعيل فوري بعد الدفع
- ✅ ظهور في القائمة الرئيسية

### 👨‍💼 للمدير
- ✅ إحصائيات المنصة الشاملة
- ✅ إدارة المستخدمين والإعلانات
- ✅ رسائل جماعية
- ✅ سجل المعاملات

## 💰 نموذج الربح

| المصدر | السعر | الوصف |
|--------|-------|-------|
| عمولة الخدمات | 10% | من كل صفقة ناجحة |
| إعلان يومي | 0.5 TON | ظهور 24 ساعة |
| إعلان أسبوعي | 2.0 TON | ظهور 7 أيام |
| إعلان شهري | 5.0 TON | ظهور 30 يوم |

## 🚀 التشغيل السريع

```bash
# 1. استنساخ المستودع
git clone https://github.com/yourusername/ton-work-bot.git
cd ton-work-bot

# 2. تثبيت المكتبات
pip install -r requirements.txt

# 3. الإعداد (عدل config.py)
nano config.py

# 4. التشغيل
python bot.py
```

## 🐳 Docker

```bash
# بناء وتشغيل
docker-compose up -d

# إيقاف
docker-compose down
```

## 📁 هيكل المشروع

```
ton-work-bot/
├── bot.py                 # الملف الرئيسي
├── config.py              # الإعدادات
├── database.py            # قاعدة البيانات SQLite
├── requirements.txt       # المكتبات المطلوبة
├── setup.py               # إعدادات التثبيت
├── Dockerfile             # Docker image
├── docker-compose.yml     # Docker Compose
├── run.sh                 # سكريبت التشغيل
├── .gitignore             # Git ignore
├── .env.example           # نموذج المتغيرات
├── LICENSE                # ترخيص MIT
├── README.md              # هذا الملف
├── INSTALL.md             # دليل التثبيت
└── handlers/
    ├── start.py           # الترحيب والقائمة الرئيسية
    ├── services/          # الخدمات
    │   └── services.py
    ├── ads/               # الإعلانات
    │   └── advertise.py
    ├── payments/          # الدفع والمحفظة
    │   └── payments.py
    └── admin/             # لوحة تحكم المدير
        └── admin.py
```

## ⚙️ الإعدادات

افتح `config.py` وعدل:

```python
BOT_TOKEN = "8796443947:AAHuPtx3lIemx2trMsu-LGbj6MOpoap3hJs"  # توكن البوت
ADMIN_IDS = [123456789]  # ID التيليجرام الخاص بك
WALLET_ADDRESS = "UQA2CLot73qOKb_2BSmqOsUA0TzHYPuyB4QFT3G2quUcZdTg"  # عنوان TON
```

## 📱 الأوامر

### للمستخدمين
| الأمر | الوصف |
|-------|-------|
| `/start` | بدء البوت |
| `/services` | تصفح الخدمات |
| `/add_service` | إضافة خدمة جديدة |
| `/advertise` | نشر إعلان |
| `/wallet` | المحفظة |
| `/orders` | طلباتي |
| `/my_services` | خدماتي |
| `/market` | نظرة السوق |
| `/help` | المساعدة |
| `/settings` | الإعدادات |

### للمدير
| الأمر | الوصف |
|-------|-------|
| `/admin` | لوحة التحكم |
| `/stats` | إحصائيات |

## 🔒 الأمان

- ✅ تشفير البيانات
- ✅ التحقق من المعاملات
- ✅ حماية من الاحتيال
- ✅ سجل النشاطات

## 📄 الترخيص

هذا المشروع مرخص بموجب [MIT License](LICENSE).

## 🤝 المساهمة

نرحب بالمساهمات! الرجاء:
1. Fork المستودع
2. إنشاء فرع جديد (`git checkout -b feature/amazing`)
3. Commit التغييرات (`git commit -m 'Add amazing feature'`)
4. Push للفرع (`git push origin feature/amazing`)
5. فتح Pull Request

## 📞 التواصل

- Telegram: [@TonWorkBot](https://t.me/TonWorkBot)
- Channel: [@Free2045](https://t.me/Free2045)

---

<p align="center">Made with ❤️ for TON Community</p>
