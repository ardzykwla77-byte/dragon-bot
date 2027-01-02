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
        [InlineKeyboardButton("🎁 نقاطي", callback_data="my_points")],
        [InlineKeyboardButton("❌ انهاء الجلسة", callback_data="end_session")],
    ])

def cats_kb():
    kb = [[InlineKeyboardButton(c, callback_data=f"cat_{c}")] for c in CATS]
    kb.append([InlineKeyboardButton("🔙 رجوع", callback_data="back")])
    return InlineKeyboardMarkup(kb)

async def track(context, chat_id, msg):
    session_msgs.setdefault(chat_id, []).append(msg.message_id)
