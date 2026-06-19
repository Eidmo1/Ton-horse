"""
💰 Payments & Wallet Handler - الدفع والمحفظة
"""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import WALLET_ADDRESS, SERVICE_COMMISSION
from database import db

async def wallet_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض محفظة المستخدم"""
    user_id = update.effective_user.id
    user = db.get_user(user_id)

    if not user:
        db.add_user(
            user_id=user_id,
            username=update.effective_user.username,
            first_name=update.effective_user.first_name,
            last_name=update.effective_user.last_name
        )
        user = db.get_user(user_id)

    balance = user[5] or 0.0
    wallet_addr = user[6] or "غير محدد"

    message = f"""
💰 *محفظتي - Ton Work*

💎 *الرصيد الحالي:*
`{balance:.2f} TON`

📌 *عنوان محفظتي:*
`{wallet_addr}`

📊 *الإحصائيات:*
"""

    # جلب إحصائيات المستخدم
    orders = db.get_user_orders(user_id, as_buyer=True)
    sales = db.get_user_orders(user_id, as_buyer=False)

    message += f"• مشتريات: {len(orders)}
"
    message += f"• مبيعات: {len(sales)}
"

    keyboard = [
        [InlineKeyboardButton("💳 إضافة/تعديل عنوان المحفظة", callback_data="set_wallet")],
        [InlineKeyboardButton("📊 سجل المعاملات", callback_data="tx_history")],
        [InlineKeyboardButton("💸 طلب سحب", callback_data="withdraw_request")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="main_menu")]
    ]

    await update.message.reply_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def set_wallet_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """طلب تعيين عنوان المحفظة"""
    query = update.callback_query
    await query.answer()

    await query.edit_message_text(
        "💳 *إضافة عنوان محفظة TON*

"
        "أرسل عنوان محفظة TON الخاص بك:

"
        "مثال: UQA2CLot73qOKb_2BSmqOsUA0TzHYPuyB4QFT3G2quUcZdTg

"
        "⚠️ تأكد من صحة العنوان - لا يمكن التراجع!",
        parse_mode="Markdown"
    )

async def wallet_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """حفظ عنوان المحفظة"""
    user_id = update.effective_user.id
    wallet = update.message.text.strip()

    # التحقق البسيط من صحة العنوان
    if not wallet.startswith("UQ") or len(wallet) < 40:
        await update.message.reply_text(
            "❌ عنوان غير صحيح.
"
            "عنوان TON يبدأ بـ UQ وطوله 48 حرفاً.
"
            "حاول مرة أخرى:"
        )
        return

    db.set_user_wallet(user_id, wallet)
    db.log_action(user_id, "wallet_set", wallet)

    await update.message.reply_text(
        f"✅ *تم حفظ عنوان المحفظة!*

"
        f"`{wallet}`

"
        f"يمكنك الآن استلام الأرباح على هذا العنوان.",
        parse_mode="Markdown"
    )

async def buy_service_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة شراء خدمة"""
    query = update.callback_query
    await query.answer()

    service_id = int(query.data.replace("buy_service_", ""))
    service = db.get_service(service_id)

    if not service:
        await query.edit_message_text("❌ الخدمة غير متوفرة")
        return

    svc_id, seller_id, category, title, desc, price, delivery, status, created = service
    buyer_id = update.effective_user.id

    if buyer_id == seller_id:
        await query.answer("❌ لا يمكنك شراء خدمتك!")
        return

    commission = price * SERVICE_COMMISSION

    message = f"""
🛒 *تأكيد الشراء*

📌 الخدمة: {title}
💰 السعر: {price} TON
⏱ المدة: {delivery}

📊 *تفاصيل الدفع:*
• سعر الخدمة: {price} TON
• عمولة المنصة: {commission:.2f} TON
• الإجمالي: {price:.2f} TON

📌 *عنوان الدفع:*
`{WALLET_ADDRESS}`

الخطوات:
1️⃣ أرسل {price:.2f} TON إلى العنوان أعلاه
2️⃣ أرسل هاش المعاملة (TX Hash) هنا
3️⃣ سيتم توجيهك للبائع لإنجاز الخدمة

✅ *الدفع آمن ومحمي*
"""

    keyboard = [
        [InlineKeyboardButton("❌ إلغاء", callback_data=f"view_service_{service_id}")]
    ]

    await query.edit_message_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )
