"""
🚀 Start Handler - الترحيب والقائمة الرئيسية
"""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import WELCOME_MESSAGE, MAIN_MENU_AR, WALLET_ADDRESS
from database import db
from handlers.ads.advertise import show_active_ads

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """أمر البدء /start"""
    user = update.effective_user

    # تسجيل المستخدم
    db.add_user(
        user_id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name
    )

    db.log_action(user.id, "start")

    # عرض إعلان نشط إن وجد
    ad_data = await show_active_ads(update, context)

    if ad_data:
        ad_message, ad_keyboard = ad_data
        await update.message.reply_text(
            ad_message,
            reply_markup=InlineKeyboardMarkup(ad_keyboard) if ad_keyboard else None,
            parse_mode="Markdown"
        )

    # اختيار اللغة
    keyboard = [
        [
            InlineKeyboardButton("🇦🇪 العربية", callback_data="lang_ar"),
            InlineKeyboardButton("🇺🇸 English", callback_data="lang_en")
        ]
    ]

    await update.message.reply_text(
        WELCOME_MESSAGE,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة اختيار اللغة"""
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    lang = query.data.replace("lang_", "")

    db.set_language(user_id, lang)
    db.log_action(user_id, f"set_language_{lang}")

    await main_menu(update, context)

async def main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض القائمة الرئيسية"""
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    user = db.get_user(user_id)
    lang = user[4] if user else "ar"

    db.update_last_active(user_id)

    # عرض إعلان نشط
    ad_data = await show_active_ads(update, context)

    message = "🛒 *القائمة الرئيسية - Ton Work*

"
    message += "🎯 *اختر ما تريد:*

"

    keyboard = [
        [
            InlineKeyboardButton("🛒 الخدمات", callback_data="menu_services"),
            InlineKeyboardButton("➕ أضف خدمة", callback_data="menu_add_service")
        ],
        [
            InlineKeyboardButton("📋 طلباتي", callback_data="menu_orders"),
            InlineKeyboardButton("📦 خدماتي", callback_data="menu_my_services")
        ],
        [
            InlineKeyboardButton("💰 محفظتي", callback_data="menu_wallet"),
            InlineKeyboardButton("📢 إعلانات", callback_data="menu_advertise")
        ],
        [
            InlineKeyboardButton("📊 السوق", callback_data="menu_market"),
            InlineKeyboardButton("❓ المساعدة", callback_data="menu_help")
        ],
        [
            InlineKeyboardButton("⚙️ الإعدادات", callback_data="menu_settings")
        ]
    ]

    if ad_data:
        ad_message, ad_keyboard = ad_data
        message += f"
📢 *إعلان:*
{ad_message}
"

    await query.edit_message_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة اختيار من القائمة"""
    query = update.callback_query
    await query.answer()

    choice = query.data.replace("menu_", "")

    if choice == "services":
        from handlers.services.services import services_command
        await services_command(update, context)
    elif choice == "add_service":
        from handlers.services.services import add_service_command
        await add_service_command(update, context)
    elif choice == "advertise":
        from handlers.ads.advertise import advertise_command
        await advertise_command(update, context)
    elif choice == "wallet":
        from handlers.payments.payments import wallet_command
        await wallet_command(update, context)
    elif choice == "orders":
        await my_orders_command(update, context)
    elif choice == "my_services":
        await my_services_command(update, context)
    elif choice == "market":
        await market_overview(update, context)
    elif choice == "help":
        await help_command(update, context)
    elif choice == "settings":
        await settings_command(update, context)

async def my_orders_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض طلبات المستخدم"""
    user_id = update.effective_user.id
    orders = db.get_user_orders(user_id, as_buyer=True)

    if not orders:
        await update.message.reply_text(
            "📋 *لا توجد طلبات*

"
            "لم تقم بأي مشتريات بعد.
"
            "تصفح الخدمات: /services",
            parse_mode="Markdown"
        )
        return

    message = "📋 *طلباتي:*

"

    for order in orders:
        order_id, service_id, _, _, price, _, status, created, completed = order
        service = db.get_service(service_id)
        title = service[3] if service else "Unknown"
        status_emoji = {"pending": "⏳", "completed": "✅", "cancelled": "❌"}.get(status, "❓")

        message += f"{status_emoji} #{order_id} - {title} - {price} TON
"

    await update.message.reply_text(message, parse_mode="Markdown")

async def my_services_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض خدمات المستخدم"""
    user_id = update.effective_user.id
    services = db.get_user_services(user_id)

    if not services:
        await update.message.reply_text(
            "📦 *لا توجد خدمات*

"
            "لم تضف أي خدمات بعد.
"
            "أضف خدمتك الأولى: /add_service",
            parse_mode="Markdown"
        )
        return

    message = "📦 *خدماتي:*

"

    for service in services:
        svc_id, _, category, title, _, price, _, status, created = service
        status_emoji = "✅" if status == 'active' else "⏸"
        message += f"{status_emoji} #{svc_id} - {title} - {price} TON
"

    await update.message.reply_text(message, parse_mode="Markdown")

async def market_overview(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """نظرة عامة على السوق"""
    stats = db.get_stats()

    message = f"""
📊 *نظرة عامة على Ton Work*

👥 *إجمالي المستخدمين:* {stats['total_users']}
🛒 *الخدمات النشطة:* {stats['active_services']}
📦 *إجمالي الطلبات:* {stats['total_orders']}
📢 *الإعلانات النشطة:* {stats['active_ads']}

💰 *إيرادات المنصة:*
• من العمولات: {stats['total_commission']:.2f} TON
• من الإعلانات: {stats['total_ad_revenue']:.2f} TON

🎉 انضم للمنصة الأسرع نمواً!
"""

    keyboard = [
        [InlineKeyboardButton("🔙 رجوع", callback_data="main_menu")]
    ]

    await update.message.reply_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض المساعدة"""
    message = """
❓ *مركز المساعدة - Ton Work*

🛒 *للمشترين:*
• تصفح الخدمات بأقسامها
• اضغط "شراء" وأرسل الدفع
• تواصل مع البائع للتفاصيل

💼 *للبائعين:*
• أضف خدمتك بسعرك
• استلم الطلبات
• انجز العمل واستلم أرباحك

📢 *للمعلنين:*
• اختر مدة الإعلان
• ادفع بـ TON
• احصل على مشاهدات حقيقية

💰 *العمولة:* 10% فقط!

📌 *عنوان الدفع:*
`UQA2CLot73qOKb_2BSmqOsUA0TzHYPuyB4QFT3G2quUcZdTg`

⚠️ *تنبيه:*
• تحقق من البائع قبل الشراء
• لا ترسل أموالاً خارج المنصة
• احتفظ بإيصالات الدفع
"""

    keyboard = [
        [InlineKeyboardButton("🔙 رجوع", callback_data="main_menu")]
    ]

    await update.message.reply_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def settings_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض الإعدادات"""
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    lang = user[4] if user else "ar"

    lang_text = "🇦🇪 العربية" if lang == "ar" else "🇺🇸 English"

    message = f"""
⚙️ *الإعدادات*

🌐 *اللغة الحالية:* {lang_text}

📌 *عنوان المحفظة:*
`{user[6] or "غير محدد"}`

*يمكنك تغيير:*
"""

    keyboard = [
        [
            InlineKeyboardButton("🇦🇪 العربية", callback_data="set_lang_ar"),
            InlineKeyboardButton("🇺🇸 English", callback_data="set_lang_en")
        ],
        [InlineKeyboardButton("💳 تعديل المحفظة", callback_data="set_wallet")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="main_menu")]
    ]

    await update.message.reply_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )
