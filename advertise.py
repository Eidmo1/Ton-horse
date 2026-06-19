"""
📢 Advertise Handler - قسم الإعلانات
"""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationTypes, MessageHandler, filters
from config import AD_PRICES, WALLET_ADDRESS
from database import db

# حالات المحادثة
AD_TITLE = 1
AD_DESCRIPTION = 2
AD_LINK = 3
AD_DURATION = 4
AD_TX_HASH = 5

async def advertise_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض قسم الإعلانات"""
    user_id = update.effective_user.id
    db.log_action(user_id, "advertise_command")

    message = f"""
📢 *قسم الإعلانات - Ton Work*

انشر إعلانك ووصل لآلاف المستخدمين!

💰 *الأسعار:*
• 📅 يوم واحد: `0.5 TON`
• 📅 أسبوع (7 أيام): `2.0 TON`
• 📅 شهر (30 يوم): `5.0 TON`

✅ *المميزات:*
• ظهور في القائمة الرئيسية
• رابط قابل للضغط
• إحصائيات المشاهدات والنقرات
• تفعيل فوري بعد تأكيد الدفع

📌 *عنوان الدفع:*
`{WALLET_ADDRESS}`

⬇️ *اختر مدة الإعلان:*
"""

    keyboard = [
        [InlineKeyboardButton("📅 يوم واحد - 0.5 TON", callback_data="ad_1_day")],
        [InlineKeyboardButton("📅 أسبوع - 2.0 TON", callback_data="ad_7_days")],
        [InlineKeyboardButton("📅 شهر - 5.0 TON", callback_data="ad_30_days")],
        [InlineKeyboardButton("📊 إعلاناتي", callback_data="my_ads")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="main_menu")]
    ]

    await update.message.reply_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def ad_duration_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """اختيار مدة الإعلان"""
    query = update.callback_query
    await query.answer()

    duration = query.data.replace("ad_", "")
    context.user_data['ad_duration'] = duration
    context.user_data['ad_price'] = AD_PRICES.get(duration, 0.5)

    duration_text = {
        "1_day": "يوم واحد",
        "7_days": "أسبوع",
        "30_days": "شهر"
    }.get(duration, duration)

    await query.edit_message_text(
        f"📢 *نشر إعلان جديد*

"
        f"المدة المختارة: *{duration_text}*
"
        f"السعر: *{context.user_data['ad_price']} TON*

"
        f"الخطوة 1/4: أرسل *عنوان الإعلان* (النص الرئيسي):

"
        f"مثال: 🚀 خصم 50% على تصميم الشعارات!",
        parse_mode="Markdown"
    )

    return AD_TITLE

async def ad_title_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """استقبال عنوان الإعلان"""
    context.user_data['ad_title'] = update.message.text

    await update.message.reply_text(
        "📢 *الخطوة 2/4: وصف الإعلان*

"
        "أرسل وصفاً تفصيلياً للإعلان:

"
        "مثال: أقدم خدمات تصميم احترافية للشعارات والبنرات بأسعار مميزة...",
        parse_mode="Markdown"
    )

    return AD_DESCRIPTION

async def ad_description_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """استقبال وصف الإعلان"""
    context.user_data['ad_description'] = update.message.text

    await update.message.reply_text(
        "📢 *الخطوة 3/4: رابط الإعلان*

"
        "أرسل الرابط الذي سيتم توجيه المستخدمين إليه عند الضغط على الإعلان:

"
        "مثال: https://t.me/yourchannel أو https://yourwebsite.com

"
        "أو أرسل 'لا' إذا لا تريد رابط:",
        parse_mode="Markdown"
    )

    return AD_LINK

async def ad_link_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """استقبال رابط الإعلان"""
    link = update.message.text
    context.user_data['ad_link'] = link if link.lower() != 'لا' else None

    duration = context.user_data['ad_duration']
    price = context.user_data['ad_price']
    duration_text = {
        "1_day": "يوم واحد",
        "7_days": "أسبوع",
        "30_days": "شهر"
    }.get(duration, duration)

    await update.message.reply_text(
        f"📢 *الخطوة 4/4: تأكيد الدفع*

"
        f"ملخص الإعلان:
"
        f"📌 العنوان: {context.user_data['ad_title']}
"
        f"📝 الوصف: {context.user_data['ad_description'][:50]}...
"
        f"🔗 الرابط: {context.user_data['ad_link'] or 'لا يوجد'}
"
        f"📅 المدة: {duration_text}
"
        f"💰 السعر: {price} TON

"
        f"📌 *عنوان الدفع:*
"
        f"`{WALLET_ADDRESS}`

"
        f"أرسل مبلغ *{price} TON* إلى العنوان أعلاه،
"
        f"ثم أرسل *هاش المعاملة (TX Hash)* هنا للتفعيل:",
        parse_mode="Markdown"
    )

    return AD_TX_HASH

async def ad_tx_hash_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """استقبال هاش المعاملة وتفعيل الإعلان"""
    user_id = update.effective_user.id
    tx_hash = update.message.text

    # حفظ الإعلان في قاعدة البيانات
    ad_id = db.add_advertisement(
        advertiser_id=user_id,
        title=context.user_data['ad_title'],
        description=context.user_data['ad_description'],
        link=context.user_data['ad_link'],
        image_url=None,
        duration_days=int(context.user_data['ad_duration'].split('_')[0]),
        price_paid=context.user_data['ad_price'],
        tx_hash=tx_hash
    )

    # تفعيل الإعلان تلقائياً (يمكن تعديله ليتطلب موافقة المدير)
    db.activate_ad(ad_id)

    # تسجيل المعاملة
    db.add_transaction(
        user_id=user_id,
        type='ad_payment',
        amount=context.user_data['ad_price'],
        description=f'إعلان #{ad_id}',
        tx_hash=tx_hash,
        status='completed'
    )

    db.log_action(user_id, "ad_created", f"ad_id={ad_id}, price={context.user_data['ad_price']}")

    await update.message.reply_text(
        f"✅ *تم نشر الإعلان بنجاح!*

"
        f"📌 رقم الإعلان: #{ad_id}
"
        f"📅 المدة: {context.user_data['ad_duration']}
"
        f"💰 المدفوع: {context.user_data['ad_price']} TON

"
        f"📊 يمكنك متابعة إحصائيات الإعلان من قسم 'إعلاناتي'

"
        f"شكراً لاستخدام Ton Work! 🎉",
        parse_mode="Markdown"
    )

    return ConversationHandler.END

async def my_ads_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض إعلانات المستخدم"""
    user_id = update.effective_user.id
    ads = db.get_user_ads(user_id)

    if not ads:
        await update.message.reply_text(
            "📢 *لا توجد إعلانات*

"
            "لم تنشر أي إعلانات بعد.
"
            "اضغط /advertise لنشر إعلانك الأول!",
            parse_mode="Markdown"
        )
        return

    message = "📢 *إعلاناتك:*

"

    for ad in ads:
        ad_id, _, title, desc, link, _, duration, price, tx_hash, status, start, end, views, clicks = ad
        status_emoji = "✅" if status == 'active' else "⏳"

        message += (
            f"{status_emoji} *إعلان #{ad_id}*
"
            f"📌 {title}
"
            f"👁 المشاهدات: {views} | 🖱 النقرات: {clicks}
"
            f"📅 من {start[:10]} إلى {end[:10]}
"
            f"💰 {price} TON

"
        )

    keyboard = [
        [InlineKeyboardButton("➕ إعلان جديد", callback_data="advertise_new")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="main_menu")]
    ]

    await update.message.reply_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def show_active_ads(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض الإعلانات النشطة (للعرض في القائمة الرئيسية)"""
    ads = db.get_active_ads()

    if not ads:
        return None

    # اختيار إعلان عشوائي أو الأحدث
    ad = ads[0]
    ad_id, _, title, desc, link, _, _, _, _, _, _, _, views, clicks = ad

    # زيادة عدد المشاهدات
    db.increment_ad_views(ad_id)

    message = f"""
📢 *إعلان*

📌 *{title}*
{desc}

👁 {views + 1} مشاهدة
"""

    keyboard = []
    if link:
        keyboard.append([InlineKeyboardButton("🔗 زيارة الرابط", url=link)])

    return message, keyboard
