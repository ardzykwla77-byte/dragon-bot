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
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private": return
    data=load_data()
    user=update.effective_user
    u=get_user(data,user.id,user.username or user.first_name)
    save_data(data)
    if is_admin(user.id):
        txt = f"🐉 👑 DRAGON STORE 👑 🐉\n\nأهلا بيك يا مالك المتجر 👑 {user.first_name}\n\nانت في وضع المالك، ما زبون.\n\nاختار من تحت 👇"
    else:
        txt = f"🐉 👑 DRAGON STORE 👑 🐉\n\nأهلا بيك يا {user.first_name}\n\n🎁 نقاطك: {u['points']}\n👑 رتبتك: {get_rank(u['total_spent'])}\n\nاختار من تحت 👇\n\n💡 لإرسال إشعار الدفع، ارسل صورة الإشعار هنا"
    if update.callback_query:
        q=update.callback_query
        try: await q.edit_message_reply_markup(reply_markup=None)
        except: pass
        try: await q.message.delete()
        except: pass
        await q.message.reply_text(txt, reply_markup=main_kb())
    else:
        await update.message.reply_text(txt, reply_markup=main_kb())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query=update.callback_query
    await query.answer()
    try: await query.edit_message_reply_markup(reply_markup=None)
    except: pass
    try: await query.message.delete()
    except: pass
    data=load_data()
    user=query.from_user
    u=get_user(data,user.id,user.username or user.first_name)
    save_data(data)
    back=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 رجوع",callback_data="back")]])
    d=query.data

    if d=="buy":
        await query.message.reply_text(f"🛒 لشراء حساب تواصل مع الأدمن:\n{ADMIN_USER}", reply_markup=back)
        return
    if d=="charge":
        kb=InlineKeyboardMarkup([
            [InlineKeyboardButton("60 UC",callback_data="cat_60"),InlineKeyboardButton("300 UC",callback_data="cat_300")],
            [InlineKeyboardButton("600 UC",callback_data="cat_600"),InlineKeyboardButton("1500 UC",callback_data="cat_1500")],
            [InlineKeyboardButton("3000 UC",callback_data="cat_3000")],
            [InlineKeyboardButton("🔙 رجوع",callback_data="back")],
        ])
        await query.message.reply_text("⚡ اختار فئة الشحن:", reply_markup=kb)
        return
    if d.startswith("cat_"):
        cat=d.replace("cat_","")+" UC"
        orders[user.id]={"cat":cat,"step":"confirm"}
        kb=InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ تأكيد",callback_data="confirm_cat")],
            [InlineKeyboardButton("🔙 رجوع للفئات",callback_data="charge")],
        ])
        await query.message.reply_text(f"اخترت: {cat}\nتأكد ودوس تأكيد:", reply_markup=kb)
        return
    if d=="confirm_cat":
        if user.id in orders:
            orders[user.id]["step"]="pubg_id"
        await query.message.reply_text("اكتب الـ ID بتاعك في ببجي:")
        return
    if d=="send_receipt":
        waiting_receipt.add(user.id)
        await query.message.reply_text("ارسل صورة الاشعار هسي 📸")
        return
    if d.startswith("confirm_order_"):
        if not is_admin(user.id):
            await query.message.reply_text("❌ ما عندك صلاحية")
            return
        target=int(d.replace("confirm_order_",""))
        waiting_success_img[user.id]=target
        await query.message.reply_text("تمام ✅\nارسل صورة تم الشحن بنجاح عشان ارسلها للزبون 📸")
        return
    if d.startswith("end_session_"):
        if not is_admin(user.id):
            await query.message.reply_text("❌ ما عندك صلاحية")
            return
        target=int(d.replace("end_session_",""))
        orders.pop(target,None)
        waiting_review.discard(target)
        waiting_screenshot.discard(target)
        waiting_receipt.discard(target)
        await query.message.reply_text("✅ تم إنهاء الجلسة ومسح كل البيانات.")
        return
    if d.startswith(("approve_redeem_","reject_redeem_","verify_","send_points_")):
        if not is_admin(user.id):
            await query.message.reply_text("❌ ما عندك صلاحية")
            return
    if d=="back":
        if is_admin(user.id):
            await query.message.reply_text(f"🐉 👑 DRAGON STORE 👑 🐉\n\nأهلا بيك يا مالك المتجر 👑", reply_markup=main_kb())
        else:
            await query.message.reply_text(f"🐉 👑 DRAGON STORE 👑 🐉\n\nأهلا بيك يا {user.first_name}\n\n🎁 نقاطك: {u['points']}\n👑 رتبتك: {get_rank(u['total_spent'])}\n\nاختار من تحت 👇", reply_markup=main_kb())
        return
    if d=="points":
        await query.message.reply_text(f"🎁 نقاطك: {u['points']}\n💰 إجمالي صرفك: {u['total_spent']}\n📅 نقاط الشهر: {u['monthly_points']}", reply_markup=back)
        return
    if d=="rank":
        await query.message.reply_text(f"👑 رتبتك: {get_rank(u['total_spent'])}\n\n🥉 برونزي: 0\n🥈 فضي: 500\n🥇 ذهبي: 1500\n💎 بلاتيني: 3000\n👑 ماسي: 6000\n🐉 تنين: 10000", reply_markup=back)
        return
    if d=="top":
        users=sorted(data.get("users",{}).values(), key=lambda x: x.get("monthly_points",0), reverse=True)[:10]
        txt="🏆 صدارة الشهر 🏆\n\n"
        for i,x in enumerate(users,1):
            txt+=f"{i}. {x.get('name','-')} - {x.get('monthly_points',0)} نقطة\n"
        if not users: txt+="لسه مافي نقاط الشهر دا"
        await query.message.reply_text(txt, reply_markup=back)
        return
    if d=="redeem":
        if u['points'] < 1000:
            await query.message.reply_text(f"❌ نقاطك غير كافية\n\nنقاطك: {u['points']}\nلازم 1000 على الأقل", reply_markup=back)
            return
        context.user_data['redeem_step']='awaiting_game_id'
        await query.message.reply_text("🎁 استرداد النقاط\n\nاكتب الـ Game ID حقك:", reply_markup=back)
        return
    if d.startswith("approve_redeem_"):
        rid=d.replace("approve_redeem_","")
        redeems=data.setdefault("redeems",{})
        if rid not in redeems:
            await query.message.reply_text("❌ الطلب ما موجود")
            return
        r=redeems[rid]
        if r.get("status")!="pending":
            await query.message.reply_text("⚠️ الطلب اتعالج قبل كدا")
            return
        uid=str(r["user_id"])
        target=data["users"].get(uid)
        if not target or target["points"] < r["points"]:
            r["status"]="rejected"
            save_data(data)
            await query.message.reply_text("❌ نقاط الزبون ما كافية")
            return
        target["points"]-=r["points"]
        r["status"]="approved"
        save_data(data)
        await query.message.reply_text(f"✅ تم قبول استرداد {r['points']} نقطة لـ {target.get('name')}")
        try:
            await context.bot.send_message(chat_id=r["user_id"], text=f"✅ تم قبول طلبك!\nتم خصم {r['points']} نقطة\nGame ID: {r.get('game_id')}")
        except: pass
        return
    if d.startswith("reject_redeem_"):
        rid=d.replace("reject_redeem_","")
        redeems=data.setdefault("redeems",{})
        if rid in redeems:
            redeems[rid]["status"]="rejected"
            save_data(data)
            await query.message.reply_text("❌ تم رفض الطلب")
            try:
                await context.bot.send_message(chat_id=redeems[rid]["user_id"], text="❌ تم رفض طلب الاسترداد")
            except: pass
        return
    if d.startswith("verify_"):
        pid=d.replace("verify_","")
        await query.message.reply_text(f"📸 صورة {pid} تم استلامها للمراجعة\n\nللإضافة اكتب في البوت:\n/sendpoints <id> <نقاط>", reply_markup=back)
        return
