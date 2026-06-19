"""
🛒 Services Handler - تصفح وإدارة الخدمات
"""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationTypes
from config import SERVICE_CATEGORIES, SERVICE_COMMISSION
from database import db

# حالات المحادثة
SERVICE_CATEGORY = 1
SERVICE_TITLE = 2
SERVICE_DESCRIPTION = 3
SERVICE_PRICE = 4
SERVICE_DELIVERY = 5

async def services_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض تصنيفات الخدمات"""
    user_id = update.effective_user.id
    db.log_action(user_id, "services_command")

    keyboard = []
    row = []

    for cat_id, cat_info in SERVICE_CATEGORIES.items():
        btn = InlineKeyboardButton(
            cat_info['name'],
            callback_data=f"cat_{cat_id}"
        )
        row.append(btn)
        if len(row) == 2:
            keyboard.append(row)
            row = []

    if row:
        keyboard.append(row)

    keyboard.append([InlineKeyboardButton("🔍 البحث", callback_data="search_services")])
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="main_menu")])

    await update.message.reply_text(
        "🛒 *تصفح الخدمات*

"
        "اختر التصنيف:

"
        "Browse services by category:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def category_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض خدمات التصنيف"""
    query = update.callback_query
    await query.answer()

    cat_id = query.data.replace("cat_", "")
    cat_info = SERVICE_CATEGORIES.get(cat_id)

    if not cat_info:
        await query.edit_message_text("❌ التصنيف غير موجود")
        return

    services = db.get_services(category=cat_id)

    if not services:
        await query.edit_message_text(
            f"🛒 *{cat_info['name']}*

"
            f"لا توجد خدمات في هذا التصنيف حالياً.
"
            f"كن أول من يضيف خدمة! ➕ /add_service",
            parse_mode="Markdown"
        )
        return

    message = f"🛒 *{cat_info['name']}*

"
    keyboard = []

    for service in services:
        svc_id, seller_id, _, title, desc, price, delivery, _, _ = service
        keyboard.append([
            InlineKeyboardButton(
                f"{title} - {price} TON",
                callback_data=f"view_service_{svc_id}"
            )
        ])

    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="menu_services")])

    await query.edit_message_text(
        message + f"تم العثور على {len(services)} خدمة:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def view_service_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض تفاصيل الخدمة"""
    query = update.callback_query
    await query.answer()

    service_id = int(query.data.replace("view_service_", ""))
    service = db.get_service(service_id)

    if not service:
        await query.edit_message_text("❌ الخدمة غير موجودة")
        return

    svc_id, seller_id, category, title, desc, price, delivery, status, created = service
    seller = db.get_user(seller_id)
    seller_name = seller[3] if seller else "Unknown"

    commission = price * SERVICE_COMMISSION
    seller_gets = price - commission

    message = f"""
🛒 *{title}*

📝 {desc}

💰 *السعر:* {price} TON
⏱ *مدة التنفيذ:* {delivery}
👤 *البائع:* {seller_name}
📂 *التصنيف:* {SERVICE_CATEGORIES.get(category, {}).get('name', category)}

📊 *تفاصيل الدفع:*
• سعر الخدمة: {price} TON
• عمولة المنصة (10%): {commission:.2f} TON
• البائع يستلم: {seller_gets:.2f} TON

✅ *الدفع آمن عبر العقد الذكي*
"""

    keyboard = [
        [InlineKeyboardButton("🛒 شراء الخدمة", callback_data=f"buy_service_{svc_id}")],
        [InlineKeyboardButton("💬 تواصل مع البائع", callback_data=f"contact_seller_{seller_id}")],
        [InlineKeyboardButton("🔙 رجوع", callback_data=f"cat_{category}")]
    ]

    await query.edit_message_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def add_service_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """بدء إضافة خدمة جديدة"""
    user_id = update.effective_user.id
    db.log_action(user_id, "add_service_start")

    keyboard = []
    row = []

    for cat_id, cat_info in SERVICE_CATEGORIES.items():
        btn = InlineKeyboardButton(
            cat_info['name'],
            callback_data=f"new_service_cat_{cat_id}"
        )
        row.append(btn)
        if len(row) == 2:
            keyboard.append(row)
            row = []

    if row:
        keyboard.append(row)

    await update.message.reply_text(
        "➕ *إضافة خدمة جديدة*

"
        "الخطوة 1/4: اختر تصنيف الخدمة:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def new_service_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """اختيار تصنيف الخدمة الجديدة"""
    query = update.callback_query
    await query.answer()

    cat_id = query.data.replace("new_service_cat_", "")
    context.user_data['service_category'] = cat_id

    await query.edit_message_text(
        "➕ *إضافة خدمة جديدة*

"
        "الخطوة 2/4: أرسل *عنوان الخدمة*:

"
        "مثال: تصميم شعار احترافي لشركتك",
        parse_mode="Markdown"
    )

    return SERVICE_TITLE

async def service_title_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """استقبال عنوان الخدمة"""
    context.user_data['service_title'] = update.message.text

    await update.message.reply_text(
        "➕ *إضافة خدمة جديدة*

"
        "الخطوة 3/4: أرسل *وصفاً تفصيلياً* للخدمة:

"
        "مثال: سأصمم لك شعاراً احترافياً بأسلوب حديث، مع 3 تعديلات مجانية...",
        parse_mode="Markdown"
    )

    return SERVICE_DESCRIPTION

async def service_description_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """استقبال وصف الخدمة"""
    context.user_data['service_description'] = update.message.text

    await update.message.reply_text(
        "➕ *إضافة خدمة جديدة*

"
        "الخطوة 4/4: أرسل *السعر* (بالأرقام فقط) و*مدة التنفيذ*:

"
        "الصيغة: السعر|المدة
"
        "مثال: 5|3 أيام
"
        "أو: 10|24 ساعة",
        parse_mode="Markdown"
    )

    return SERVICE_PRICE

async def service_price_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """استقبال السعر والمدة"""
    user_id = update.effective_user.id

    try:
        text = update.message.text
        price_str, delivery = text.split("|", 1)
        price = float(price_str.strip())
        delivery = delivery.strip()

        # حفظ الخدمة
        service_id = db.add_service(
            seller_id=user_id,
            category=context.user_data['service_category'],
            title=context.user_data['service_title'],
            description=context.user_data['service_description'],
            price=price,
            delivery_time=delivery
        )

        db.log_action(user_id, "service_created", f"service_id={service_id}")

        commission = price * SERVICE_COMMISSION

        await update.message.reply_text(
            f"✅ *تم إضافة الخدمة بنجاح!*

"
            f"📌 رقم الخدمة: #{service_id}
"
            f"📝 {context.user_data['service_title']}
"
            f"💰 السعر: {price} TON
"
            f"⏱ المدة: {delivery}
"
            f"📊 عمولة المنصة: {commission:.2f} TON

"
            f"🎉 الخدمة متاحة الآن للمستخدمين!",
            parse_mode="Markdown"
        )

    except ValueError:
        await update.message.reply_text(
            "❌ صيغة غير صحيحة.
"
            "الصيغة الصحيحة: السعر|المدة
"
            "مثال: 5|3 أيام"
        )
        return SERVICE_PRICE

    return ConversationHandler.END
