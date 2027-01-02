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
