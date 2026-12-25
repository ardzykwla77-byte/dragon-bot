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
MAX_POINTS_PER_SEND = 10000
PHOTO_COOLDOWN = 10

RANKS = [(0,"🥉 برونزي"),(500,"🥈 فضي"),(1500,"🥇 ذهبي"),(3000,"💎 بلاتيني"),(6000,"👑 ماسي"),(10000,"🐉 تنين")]
DATA_LOCK = threading.Lock()
LAST_PHOTO = {}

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
        [InlineKeyboardButton("💬 الدعم",url="https://t.me/draagon_store")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private": return
    data=load_data()
    user=update.effective_user
    u=get_user(data,user.id,user.username or user.first_name)
    save_data(data)
    if update.callback_query:
        q=update.callback_query
        try: await q.edit_message_reply_markup(reply_markup=None)
        except: pass
        try: await q.message.delete()
        except: pass
        await q.message.reply_text(f"🐉 👑 DRAGON STORE 👑 🐉\n\nأهلا بيك يا {user.first_name}\n\n🎁 نقاطك: {u['points']}\n👑 رتبتك: {get_rank(u['total_spent'])}\n\nاختار من تحت 👇\n\n💡 لإرسال إشعار الدفع، ارسل صورة الإشعار هنا", reply_markup=main_kb())
    else:
        await update.message.reply_text(f"🐉 👑 DRAGON STORE 👑 🐉\n\nأهلا بيك يا {user.first_name}\n\n🎁 نقاطك: {u['points']}\n👑 رتبتك: {get_rank(u['total_spent'])}\n\nاختار من تحت 👇\n\n💡 لإرسال إشعار الدفع، ارسل صورة الإشعار هنا", reply_markup=main_kb())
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

    if d.startswith(("approve_redeem_","reject_redeem_","verify_","send_points_")):
        if not is_admin(user.id):
            await query.message.reply_text("❌ ما عندك صلاحية")
            return

    if d=="back":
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
        # التحقق من صورة الدفع - الأدمن يضيف النقاط يدويا بعدها
        await query.message.reply_text(f"📸 صورة {pid} تم استلامها للمراجعة\n\nللإضافة اكتب في البوت:\n/sendpoints <id> <نقاط>", reply_markup=back)
        return
async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private": return
    user=update.effective_user
    # خطوة الاسترداد
    if context.user_data.get('redeem_step')=='awaiting_game_id':
        game_id=update.message.text.strip()
        context.user_data['redeem_game_id']=game_id
        context.user_data['redeem_step']='awaiting_points'
        await update.message.reply_text("كم نقطة داير تسترد؟ (1000 أو أكتر)\n\nمثال: 1000")
        return
    if context.user_data.get('redeem_step')=='awaiting_points':
        try:
            pts=int(update.message.text.strip())
        except:
            await update.message.reply_text("❌ اكتب رقم بس، مثال: 1000")
            return
        data=load_data()
        u=get_user(data,user.id,user.username or user.first_name)
        if pts < 1000:
            await update.message.reply_text("❌ أقل شي 1000 نقطة")
            return
        if pts > u['points']:
            await update.message.reply_text(f"❌ نقاطك ما كافية، عندك {u['points']}")
            return
        rid=str(uuid.uuid4())[:8]
        data.setdefault("redeems",{})[rid]={"user_id":user.id,"game_id":context.user_data.get('redeem_game_id'),"points":pts,"status":"pending","time":datetime.now().isoformat()}
        save_data(data)
        context.user_data.clear()
        await update.message.reply_text(f"✅ تم إرسال طلبك!\n\n🎮 Game ID: {data['redeems'][rid]['game_id']}\n🎁 النقاط: {pts}\n⏳ في انتظار موافقة الأدمن")
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("✅ قبول",callback_data=f"approve_redeem_{rid}"),InlineKeyboardButton("❌ رفض",callback_data=f"reject_redeem_{rid}")]])
        try:
            await context.bot.send_message(chat_id=ADMIN_ID, text=f"🔔 طلب استرداد جديد\n\n👤 {user.username or user.first_name} ({user.id})\n🎮 Game ID: {data['redeems'][rid]['game_id']}\n🎁 النقاط: {pts}", reply_markup=kb)
        except: pass
        return
    # لو رسل صورة إشعار دفع
    if update.message.photo:
        now=time.time()
        last=LAST_PHOTO.get(user.id,0)
        if now-last < PHOTO_COOLDOWN:
            await update.message.reply_text(f"⏳ انتظر {int(PHOTO_COOLDOWN-(now-last))} ثانية قبل ما ترسل تاني")
            return
        LAST_PHOTO[user.id]=now
        data=load_data()
        u=get_user(data,user.id,user.username or user.first_name)
        save_data(data)
        pid=str(uuid.uuid4())[:8]
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("✅ مراجعة",callback_data=f"verify_{pid}")]])
        await update.message.reply_text("✅ تم استلام صورة الإشعار!\n⏳ في انتظار مراجعة الأدمن")
        try:
            await context.bot.send_photo(chat_id=ADMIN_ID, photo=update.message.photo[-1].file_id, caption=f"📸 إشعار دفع جديد\n\n👤 {user.username or user.first_name} ({user.id})\n🆔 {pid}", reply_markup=kb)
        except: pass
        return
    # أي رسالة عادية
    await update.message.reply_text("👋 ارسل /start عشان تشوف القائمة", reply_markup=main_kb())

async def sendpoints(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ ما عندك صلاحية")
        return
    if len(context.args) < 2:
        await update.message.reply_text("الاستخدام: /sendpoints <id> <نقاط>\nمثال: /sendpoints 123456 500")
        return
    try:
        target_id=int(context.args[0]); pts=int(context.args[1])
    except:
        await update.message.reply_text("❌ الأرقام غلط")
        return
    if pts > MAX_POINTS_PER_SEND:
        await update.message.reply_text(f"❌ أقصى حد {MAX_POINTS_PER_SEND} في المرة")
        return
    data=load_data()
    u=get_user(data,target_id, str(target_id))
    u["points"]+=pts; u["total_spent"]+=pts; u["monthly_points"]+=pts
    save_data(data)
    await update.message.reply_text(f"✅ تم إضافة {pts} نقطة لـ {target_id}\nنقاطو هسي: {u['points']}")
    try:
        await context.bot.send_message(chat_id=target_id, text=f"🎁 تم إضافة {pts} نقطة ليك!\n🎁 نقاطك هسي: {u['points']}\n👑 رتبتك: {get_rank(u['total_spent'])}")
    except: pass

def main():
    app=Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("sendpoints", sendpoints))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT | filters.PHOTO, on_message))
    print("Bot is running...", flush=True)
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
