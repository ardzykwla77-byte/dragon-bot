import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 7428298199

BANK_TEXT = """قم بالإيداع لرقم الحساب*
        *7740966*
*باسم*
" *عبدالله شمس الدين* "

──────────────────
2-  *[التعليق : مقابل خدمة إلكترونية من DARK * ]
🛑*لا اقبل اشعار بدون تعليق*🛑"""

users = {}
orders = {}
waiting_success_img = {}
waiting_points_btn = {}
session_msgs = {}

CATS = ["60 UC", "325 UC", "660 UC", "1800 UC"]
def main_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🛒 طلب شحن", callback_data="order")],
        [InlineKeyboardButton("💰 الأسعار", callback_data="prices")],
        [InlineKeyboardButton("🎁 نقاطي", callback_data="my_points")],
        [InlineKeyboardButton("📦 طلباتي", callback_data="my_orders")],
        [InlineKeyboardButton("📞 تواصل مع الأدمن", callback_data="support")],
        [InlineKeyboardButton("❌ انهاء الجلسة", callback_data="end_session")],
    ])

def cats_kb():
    kb = [[InlineKeyboardButton(c, callback_data=f"cat_{c}")] for c in CATS]
    kb.append([InlineKeyboardButton("🔙 رجوع", callback_data="back")])
    return InlineKeyboardMarkup(kb)

def admin_kb(uid):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ تأكيد الطلب", callback_data=f"confirm_{uid}")],
        [InlineKeyboardButton("❌ رفض الطلب", callback_data=f"reject_{uid}")],
        [InlineKeyboardButton("📤 طلب الاشعار", callback_data=f"ask_receipt_{uid}")],
        [InlineKeyboardButton("🎁 ارسال نقاط", callback_data=f"addpoints_{uid}")],
        [InlineKeyboardButton("❌ انهاء الجلسة", callback_data="end_session")],
    ])
