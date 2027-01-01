import os, json, time, threading, uuid, shutil
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("BOT_TOKEN ناقص في Railway Variables")
DATA_FILE = "data.json"
BACKUP_FILE = "data.json.bak"
ADMIN_ID = 7428298199
ADMIN_USER = "@DRAAGON_STORE"
MAX_POINTS_PER_SEND = 10000
PHOTO_COOLDOWN = 10

RANKS = [(0,"🥉 برونزي"),(500,"🥈 فضي"),(1500,"🥇 ذهبي"),(3000,"💎 بلاتيني"),(6000,"👑 ماسي"),(10000,"🐉 تنين")]
DATA_LOCK = threading.Lock()
LAST_PHOTO = {}

# === ذاكرة طلبات الشحن ===
orders = {}
waiting_receipt = set()
waiting_success_img = {}  # admin_id -> target_id
waiting_review = set()
waiting_screenshot = set()

BANK_TEXT = """قم بالإيداع لرقم الحساب*
        *7740966*
*باسم*
" *عبدالله شمس الدين* "
──────────────────
2-  *[التعليق : مقابل خدمة إلكترونية من 𝐃𝐑𝐀𝐆𝐎𝐍* ]
🛑*لا اقبل اشعار بدون تعليق*🛑"""
