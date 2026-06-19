"""
⚙️ Ton Work Bot - Configuration
منصة خدمات حرة + إعلانات مدفوعة
"""

import os

# ─── Bot Settings ───
BOT_NAME = "Ton Work"
BOT_USERNAME = "@TonWorkBot"
BOT_TOKEN = "8796443947:AAHuPtx3lIemx2trMsu-LGbj6MOpoap3hJs"

# ─── Payment Settings ───
# عنوان محفظة TON للإيداع (الإعلانات + العمولات)
WALLET_ADDRESS = "UQA2CLot73qOKb_2BSmqOsUA0TzHYPuyB4QFT3G2quUcZdTg"

# ─── Commission Settings ───
SERVICE_COMMISSION = 0.10  # 10% عمولة من كل خدمة

# ─── Ad Pricing (in TON) ───
AD_PRICES = {
    "1_day": 0.5,      # يوم واحد
    "7_days": 2.0,     # أسبوع
    "30_days": 5.0,    # شهر
}

# ─── Database ───
DB_PATH = "database/ton_work.db"

# ─── Admin Settings ───
ADMIN_IDS = [123456789]  # ضع ID التيليجرام الخاص بك

# ─── Supported Services Categories ───
SERVICE_CATEGORIES = {
    "design": {"name": "🎨 تصميم", "name_en": "Design"},
    "programming": {"name": "💻 برمجة", "name_en": "Programming"},
    "writing": {"name": "📝 كتابة", "name_en": "Writing"},
    "translation": {"name": "🌐 ترجمة", "name_en": "Translation"},
    "marketing": {"name": "📢 تسويق", "name_en": "Marketing"},
    "education": {"name": "🎓 تعليم", "name_en": "Education"},
    "video": {"name": "🎬 مونتاج", "name_en": "Video Editing"},
    "other": {"name": "📌 أخرى", "name_en": "Other"},
}

# ─── Messages ───
WELCOME_MESSAGE = """
🛒 *مرحباً بك في Ton Work!*

منصة الخدمات الحرة الأولى على TON

🎯 *ما يمكنك فعله:*
• 🛒 تصفح وشراء خدمات
• ➕ عرض خدماتك للبيع
• 📢 نشر إعلانك (مدفوع)
• 💰 ربح من مهاراتك

💎 *نسبة العمولة:* 10% فقط!

🌐 *Welcome to Ton Work!*
The first freelance platform on TON

*Choose your language:*
"""

MAIN_MENU_AR = """
🛒 *القائمة الرئيسية - Ton Work*

🎯 *اختر ما تريد:*

🛒 /services - تصفح الخدمات
➕ /add_service - أضف خدمة جديدة
📋 /my_orders - طلباتي
📦 /my_services - خدماتي
💰 /wallet - محفظتي

📢 /advertise - نشر إعلان
📊 /market - نظرة عامة
❓ /help - المساعدة
⚙️ /settings - الإعدادات
"""

AD_MENU_AR = """
📢 *قسم الإعلانات*

انشر إعلانك في البوت ووصل لآلاف المستخدمين!

💰 *الأسعار:*
• 📅 يوم واحد: `0.5 TON`
• 📅 أسبوع: `2.0 TON`
• 📅 شهر: `5.0 TON`

✅ *المميزات:*
• ظهور في القائمة الرئيسية
• رابط قابل للضغط
• إحصائيات المشاهدات
• تفعيل فوري بعد الدفع

📌 *عنوان الدفع:*
`{wallet}`

اضغط "➕ نشر إعلان" للبدء
"""
