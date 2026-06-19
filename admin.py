"""
👨‍💼 Admin Handler - لوحة تحكم المدير
"""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import ADMIN_IDS, WALLET_ADDRESS
from database import db

async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إحصائيات المنصة"""
    user_id = update.effective_user.id

    if user_id not in ADMIN_IDS:
        await update.message.reply_text("⛔ ليس لديك صلاحية الوصول")
        return

    stats = db.get_stats()

    message = f"""
👨‍💼 *لوحة تحكم المدير - Ton Work*

📊 *إحصائيات المنصة:*

👥 *المستخدمين:*
• إجمالي: {stats['total_users']}
• نشطين: قريباً

🛒 *الخدمات:*
• نشطة: {stats['active_services']}
• إجمالي الطلبات: {stats['total_orders']}

📢 *الإعلانات:*
• نشطة: {stats['active_ads']}

💰 *الإيرادات:*
• عمولات الخدمات: {stats['total_commission']:.2f} TON
• إيرادات الإعلانات: {stats['total_ad_revenue']:.2f} TON
• الإجمالي: {stats['total_commission'] + stats['total_ad_revenue']:.2f} TON

📌 *عنوان المحفظة:*
`{WALLET_ADDRESS}`
"""

    keyboard = [
        [InlineKeyboardButton("👥 المستخدمين", callback_data="admin_users")],
        [InlineKeyboardButton("📢 إدارة الإعلانات", callback_data="admin_ads")],
        [InlineKeyboardButton("🛒 إدارة الخدمات", callback_data="admin_services")],
        [InlineKeyboardButton("💰 سجل المعاملات", callback_data="admin_transactions")],
        [InlineKeyboardButton("📢 إرسال رسالة جماعية", callback_data="admin_broadcast")]
    ]

    await update.message.reply_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def admin_users_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """قائمة المستخدمين"""
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("⛔ ليس لديك صلاحية")
        return

    users = db.get_all_users()

    message = "👥 *قائمة المستخدمين*

"

    for user in users[:20]:
        uid, username, first_name, _, lang, wallet, balance, joined, last_active, is_active = user
        status = "✅" if is_active else "❌"
        message += f"{status} {uid} | @{username or 'N/A'} | {first_name or 'N/A'} | {joined[:10]}
"

    if len(users) > 20:
        message += f"
... و {len(users) - 20} مستخدم آخر"

    keyboard = [
        [InlineKeyboardButton("🔙 رجوع", callback_data="admin_stats")]
    ]

    await query.edit_message_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def admin_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إرسال رسالة جماعية"""
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("⛔ ليس لديك صلاحية")
        return

    await query.edit_message_text(
        "📢 *إرسال رسالة جماعية*

"
        "أرسل الرسالة التي تريد إرسالها لجميع المستخدمين:

"
        "أو أرسل 'إلغاء' للتراجع:",
        parse_mode="Markdown"
    )

    context.user_data['awaiting_broadcast'] = True

async def process_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة الرسالة الجماعية"""
    user_id = update.effective_user.id

    if user_id not in ADMIN_IDS:
        return

    if not context.user_data.get('awaiting_broadcast'):
        return

    message = update.message.text

    if message == 'إلغاء':
        context.user_data['awaiting_broadcast'] = False
        await update.message.reply_text("❌ تم الإلغاء")
        return

    users = db.get_all_users()
    sent = 0
    failed = 0

    for user in users:
        try:
            await context.bot.send_message(
                chat_id=user[0],
                text=f"📢 *رسالة من إدارة Ton Work*

{message}",
                parse_mode="Markdown"
            )
            sent += 1
        except Exception as e:
            failed += 1

    context.user_data['awaiting_broadcast'] = False

    await update.message.reply_text(
        f"✅ *تم الإرسال!*

"
        f"📬 نجح: {sent}
"
        f"❌ فشل: {failed}"
    )

async def admin_ads_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إدارة الإعلانات"""
    query = update.callback_query
    await query.answer()

    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await query.edit_message_text("⛔ ليس لديك صلاحية")
        return

    ads = db.get_active_ads()

    message = "📢 *الإعلانات النشطة*

"

    if not ads:
        message += "لا توجد إعلانات نشطة"
    else:
        for ad in ads:
            ad_id, _, title, desc, link, _, duration, price, tx_hash, status, start, end, views, clicks = ad
            message += (
                f"📌 #{ad_id} - {title}
"
                f"👁 {views} | 🖱 {clicks}
"
                f"💰 {price} TON | 📅 {duration} يوم

"
            )

    keyboard = [
        [InlineKeyboardButton("🔙 رجوع", callback_data="admin_stats")]
    ]

    await query.edit_message_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )
