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

orders = {}
waiting_receipt = set()
waiting_success_img = {}
waiting_review = set()
waiting_screenshot = set()

BANK_TEXT = """قم بالإيداع لرقم الحساب*
        *7740966*
*باسم*
" *عبدالله شمس الدين* "
──────────────────
2-  *[التعليق : مقابل خدمة إلكترونية من 𝐃𝐑𝐀𝐆𝐎𝐍* ]
🛑*لا اقبل اشعار بدون تعليق*🛑"""

def load_data():
    with DATA_LOCK:
        for path in [DATA_FILE, BACKUP_FILE]:
            try:
                with open(path,"r",encoding="utf-8") as f:
                    d = json.load(f)
                    if isinstance(d, dict):
                        if "users" not in d:
                            d = {"users": d, "redeems": {}, "month": datetime.now().strftime("%Y-%m")}
                        return d
            except Exception:
                continue
        return {"users": {}, "redeems": {}, "month": datetime.now().strftime("%Y-%m")}

def save_data(data):
    with DATA_LOCK:
        try:
            if os.path.exists(DATA_FILE):
                shutil.copy(DATA_FILE, BACKUP_FILE)
        except: pass
        tmp = DATA_FILE + ".tmp"
        with open(tmp,"w",encoding="utf-8") as f:
            json.dump(data,f,ensure_ascii=False,indent=2)
        os.replace(tmp, DATA_FILE)

def get_rank(total_spent):
    r = RANKS[0][1]
    for m,n in RANKS:
        if total_spent >= m:
            r = n
    return r

def get_user(data, uid, name):
    users = data.setdefault("users", {})
    cur_month = datetime.now().strftime("%Y-%m")
    if data.get("month") != cur_month:
        data["month"] = cur_month
        for u in users.values():
            u["monthly_points"] = 0
    key = str(uid)
    if key not in users:
        users[key] = {"name": name, "points": 0, "total_spent": 0, "monthly_points": 0}
    users[key].setdefault("total_spent", users[key].get("points",0))
    users[key].setdefault("monthly_points", 0)
    users[key]["name"] = name
    return users[key]

def is_admin(uid): return uid == ADMIN_ID

def main_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🛒 المتجر",url="https://t.me/dragoon_stoore"),InlineKeyboardButton("🎁 نقاطي",callback_data="points")],
        [InlineKeyboardButton("👑 رتبتي",callback_data="rank"),InlineKeyboardButton("🏆 صدارة الشهر",callback_data="top")],
        [InlineKeyboardButton("🎁 استرداد النقاط",callback_data="redeem")],
        [InlineKeyboardButton("⚡ شحن الحساب",callback_data="charge"),InlineKeyboardButton("🛒 شراء حساب",callback_data="buy")],
        [InlineKeyboardButton("💬 الدعم",url="https://t.me/draagon_store")],
    ])
