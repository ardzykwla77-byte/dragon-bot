import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 123456789  # <-- غير الرقم ده برقم الآيدي حقك انت

BANK_TEXT = """🏦 بنكك: 1234567 - اسمك
💳 فودافون: 0912345678"""

users = {}
orders = {}
waiting_success_img = {}
waiting_points = {}
session_msgs = {}

CATS = {
    "60 UC": 5,
    "325 UC": 15,
    "660 UC": 30,
    "1800 UC": 80,
}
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
