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
