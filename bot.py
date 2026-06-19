"""
🛒 Ton Work Bot - Main File
منصة خدمات حرة + إعلانات مدفوعة على TON
"""

import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ConversationHandler,
    MessageHandler,
    filters,
    ContextTypes
)

from config import BOT_TOKEN, ADMIN_IDS
from database import db

# Import handlers
from handlers.start import (
    start_command, language_callback, main_menu, menu_callback,
    my_orders_command, my_services_command, market_overview,
    help_command, settings_command
)
from handlers.services.services import (
    services_command, category_callback, view_service_callback,
    add_service_command, new_service_category,
    service_title_input, service_description_input, service_price_input
)
from handlers.ads.advertise import (
    advertise_command, ad_duration_callback, ad_title_input,
    ad_description_input, ad_link_input, ad_tx_hash_input,
    my_ads_command
)
from handlers.payments.payments import (
    wallet_command, set_wallet_callback, wallet_input,
    buy_service_callback
)
from handlers.admin.admin import (
    admin_stats, admin_users_list, admin_broadcast,
    process_broadcast, admin_ads_list
)

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ─── Error Handler ───
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f"Update {update} caused error {context.error}")
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "❌ حدث خطأ. الرجاء المحاولة مرة أخرى."
        )

# ─── Main Function ───
def main():
    application = Application.builder().token(BOT_TOKEN).build()

    # ─── Conversation Handlers ───

    # إضافة خدمة
    add_service_conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(new_service_category, pattern="^new_service_cat_")
        ],
        states={
            1: [MessageHandler(filters.TEXT & ~filters.COMMAND, service_title_input)],
            2: [MessageHandler(filters.TEXT & ~filters.COMMAND, service_description_input)],
            3: [MessageHandler(filters.TEXT & ~filters.COMMAND, service_price_input)]
        },
        fallbacks=[CommandHandler("cancel", lambda u, c: u.message.reply_text("تم الإلغاء"))]
    )

    # إضافة إعلان
    add_ad_conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(ad_duration_callback, pattern="^ad_1_day$|^ad_7_days$|^ad_30_days$")
        ],
        states={
            1: [MessageHandler(filters.TEXT & ~filters.COMMAND, ad_title_input)],
            2: [MessageHandler(filters.TEXT & ~filters.COMMAND, ad_description_input)],
            3: [MessageHandler(filters.TEXT & ~filters.COMMAND, ad_link_input)],
            4: [MessageHandler(filters.TEXT & ~filters.COMMAND, ad_tx_hash_input)]
        },
        fallbacks=[CommandHandler("cancel", lambda u, c: u.message.reply_text("تم الإلغاء"))]
    )

    # ─── Command Handlers ───
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("services", services_command))
    application.add_handler(CommandHandler("add_service", add_service_command))
    application.add_handler(CommandHandler("advertise", advertise_command))
    application.add_handler(CommandHandler("my_ads", my_ads_command))
    application.add_handler(CommandHandler("wallet", wallet_command))
    application.add_handler(CommandHandler("orders", my_orders_command))
    application.add_handler(CommandHandler("my_services", my_services_command))
    application.add_handler(CommandHandler("market", market_overview))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("settings", settings_command))

    # ─── Admin Commands ───
    application.add_handler(CommandHandler("admin", admin_stats))
    application.add_handler(CommandHandler("stats", admin_stats))

    # ─── Callback Query Handlers ───
    application.add_handler(CallbackQueryHandler(language_callback, pattern="^lang_"))
    application.add_handler(CallbackQueryHandler(main_menu, pattern="^main_menu$"))
    application.add_handler(CallbackQueryHandler(menu_callback, pattern="^menu_"))

    # Services
    application.add_handler(CallbackQueryHandler(category_callback, pattern="^cat_"))
    application.add_handler(CallbackQueryHandler(view_service_callback, pattern="^view_service_"))
    application.add_handler(CallbackQueryHandler(buy_service_callback, pattern="^buy_service_"))

    # Ads
    application.add_handler(CallbackQueryHandler(my_ads_command, pattern="^my_ads$"))
    application.add_handler(CallbackQueryHandler(ad_duration_callback, pattern="^advertise_new$"))

    # Payments
    application.add_handler(CallbackQueryHandler(set_wallet_callback, pattern="^set_wallet$"))

    # Admin
    application.add_handler(CallbackQueryHandler(admin_users_list, pattern="^admin_users$"))
    application.add_handler(CallbackQueryHandler(admin_ads_list, pattern="^admin_ads$"))
    application.add_handler(CallbackQueryHandler(admin_broadcast, pattern="^admin_broadcast$"))
    application.add_handler(CallbackQueryHandler(admin_stats, pattern="^admin_stats$"))

    # ─── Conversation Handlers ───
    application.add_handler(add_service_conv)
    application.add_handler(add_ad_conv)

    # ─── Message Handlers ───
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, wallet_input))

    # ─── Error Handler ───
    application.add_error_handler(error_handler)

    # ─── Start Bot ───
    logger.info("🛒 Ton Work Bot is starting...")
    print("🛒 Ton Work Bot is starting...")
    print("=" * 50)
    print("Commands:")
    print("  /start - بدء البوت")
    print("  /services - تصفح الخدمات")
    print("  /add_service - إضافة خدمة")
    print("  /advertise - نشر إعلان")
    print("  /wallet - المحفظة")
    print("  /orders - طلباتي")
    print("  /my_services - خدماتي")
    print("  /market - السوق")
    print("  /help - المساعدة")
    print("=" * 50)
    print("Admin Commands:")
    print("  /admin - لوحة التحكم")
    print("  /stats - إحصائيات")
    print("=" * 50)

    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
