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
async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private": return
    user=update.effective_user
    if is_admin(user.id) and update.message.text and update.message.text.startswith("/price"):
        try:
            parts=update.message.text.split(" ",2)
            target=int(parts[1]); price_msg=parts[2]
            full=f"{price_msg}\n\n{BANK_TEXT}"
            kb=InlineKeyboardMarkup([[InlineKeyboardButton("📤 إرسال الاشعار",callback_data="send_receipt")]])
            await context.bot.send_message(target, full, reply_markup=kb)
            await update.message.reply_text("✅ اترسلت للزبون")
        except:
            await update.message.reply_text("الصيغة: /price ID السعر\nمثال: /price 123456 سعر الـ 300 UC بي 70ج.س لي اكمال الطلب")
        return
    if is_admin(user.id) and user.id in waiting_success_img and update.message.photo:
        target=waiting_success_img.pop(user.id)
        await context.bot.send_photo(target, update.message.photo[-1].file_id, caption="✅ تم شحن حسابك بنجاح! شكراً لثقتك في 𝐃𝐑𝐀𝐆𝐎𝐍 🐉")
        await context.bot.send_message(target, "اكتب كلمة حلوة للمتجر ❤️")
        waiting_review.add(target)
        await update.message.reply_text("✅ اترسلت للزبون")
        return
    if user.id in orders:
        o=orders[user.id]
        if o.get("step")=="pubg_id" and update.message.text:
            o["pubg_id"]=update.message.text.strip()
            o["step"]="player_name"
            await update.message.reply_text("اكتب اسم اللاعب بتاعك:")
            return
        if o.get("step")=="player_name" and update.message.text:
            o["name"]=update.message.text.strip()
            o["step"]="done"
            uname=f"@{user.username}" if user.username else "بدون يوزر"
            admin_msg=f"📦 طلب شحن جديد\n\nاسم الزبون: {user.first_name}\nالويزر: {uname}\nبده شحن: {o['cat']}\nID: {o['pubg_id']}\nاسم اللاعب: {o['name']}"
            await context.bot.send_message(chat_id=ADMIN_ID, text=admin_msg)
            await update.message.reply_text("✅ تم استلام طلبك، انتظر رسالة السعر من الأدمن...")
            return
    if user.id in waiting_receipt and update.message.photo:
        waiting_receipt.discard(user.id)
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("✅ تم التأكيد",callback_data=f"confirm_order_{user.id}")]])
        await context.bot.send_photo(chat_id=ADMIN_ID, photo=update.message.photo[-1].file_id, caption=f"📸 اشعار شحن من {user.first_name} (@{user.username}) - ID: {user.id}", reply_markup=kb)
        await update.message.reply_text("✅ تم ارسال الاشعار للأدمن، انتظر التأكيد...")
        return
    if user.id in waiting_review and update.message.text:
        waiting_review.discard(user.id)
        waiting_screenshot.add(user.id)
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("🏁 إنهاء الجلسة",callback_data=f"end_session_{user.id}")]])
        await context.bot.send_message(chat_id=ADMIN_ID, text=f"💬 كلمة من الزبون {user.first_name} (@{user.username}):\n{update.message.text}", reply_markup=kb)
        await update.message.reply_text("شكراً ليك ❤️\nاعمل لقطة شاشة لكلامك وارسلها هنا عشان ننشرها في المتجر 📸")
        return
    if user.id in waiting_screenshot and update.message.photo:
        waiting_screenshot.discard(user.id)
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("🏁 إنهاء الجلسة",callback_data=f"end_session_{user.id}")]])
        await context.bot.send_photo(chat_id=ADMIN_ID, photo=update.message.photo[-1].file_id, caption=f"📸 لقطة شاشة من {user.first_name} (@{user.username})", reply_markup=kb)
        await update.message.reply_text("✅ شكراً ليك، تم استلامها ❤️")
        return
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
        async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private": return
    user=update.effective_user
    if is_admin(user.id) and update.message.text and update.message.text.startswith("/price"):
        try:
            parts=update.message.text.split(" ",2)
            target=int(parts[1]); price_msg=parts[2]
            full=f"{price_msg}\n\n{BANK_TEXT}"
            kb=InlineKeyboardMarkup([[InlineKeyboardButton("📤 إرسال الاشعار",callback_data="send_receipt")]])
            await context.bot.send_message(target, full, reply_markup=kb)
            await update.message.reply_text("✅ اترسلت للزبون")
        except:
            await update.message.reply_text("الصيغة: /price ID السعر\nمثال: /price 123456 سعر الـ 300 UC بي 70ج.س لي اكمال الطلب")
        return
    if is_admin(user.id) and user.id in waiting_success_img and update.message.photo:
        target=waiting_success_img.pop(user.id)
        await context.bot.send_photo(target, update.message.photo[-1].file_id, caption="✅ تم شحن حسابك بنجاح! شكراً لثقتك في 𝐃𝐑𝐀𝐆𝐎𝐍 🐉")
        await context.bot.send_message(target, "اكتب كلمة حلوة للمتجر ❤️")
        waiting_review.add(target)
        await update.message.reply_text("✅ اترسلت للزبون")
        return
    if user.id in orders:
        o=orders[user.id]
        if o.get("step")=="pubg_id" and update.message.text:
            o["pubg_id"]=update.message.text.strip()
            o["step"]="player_name"
            await update.message.reply_text("اكتب اسم اللاعب بتاعك:")
            return
        if o.get("step")=="player_name" and update.message.text:
            o["name"]=update.message.text.strip()
            o["step"]="done"
            uname=f"@{user.username}" if user.username else "بدون يوزر"
            admin_msg=f"📦 طلب شحن جديد\n\nاسم الزبون: {user.first_name}\nالويزر: {uname}\nبده شحن: {o['cat']}\nID: {o['pubg_id']}\nاسم اللاعب: {o['name']}"
            await context.bot.send_message(chat_id=ADMIN_ID, text=admin_msg)
            await update.message.reply_text("✅ تم استلام طلبك، انتظر رسالة السعر من الأدمن...")
            return
    if user.id in waiting_receipt and update.message.photo:
        waiting_receipt.discard(user.id)
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("✅ تم التأكيد",callback_data=f"confirm_order_{user.id}")]])
        await context.bot.send_photo(chat_id=ADMIN_ID, photo=update.message.photo[-1].file_id, caption=f"📸 اشعار شحن من {user.first_name} (@{user.username}) - ID: {user.id}", reply_markup=kb)
        await update.message.reply_text("✅ تم ارسال الاشعار للأدمن، انتظر التأكيد...")
        return
    if user.id in waiting_review and update.message.text:
        waiting_review.discard(user.id)
        waiting_screenshot.add(user.id)
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("🏁 إنهاء الجلسة",callback_data=f"end_session_{user.id}")]])
        await context.bot.send_message(chat_id=ADMIN_ID, text=f"💬 كلمة من الزبون {user.first_name} (@{user.username}):\n{update.message.text}", reply_markup=kb)
        await update.message.reply_text("شكراً ليك ❤️\nاعمل لقطة شاشة لكلامك وارسلها هنا عشان ننشرها في المتجر 📸")
        return
    if user.id in waiting_screenshot and update.message.photo:
        waiting_screenshot.discard(user.id)
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("🏁 إنهاء الجلسة",callback_data=f"end_session_{user.id}")]])
        await context.bot.send_photo(chat_id=ADMIN_ID, photo=update.message.photo[-1].file_id, caption=f"📸 لقطة شاشة من {user.first_name} (@{user.username})", reply_markup=kb)
        await update.message.reply_text("✅ شكراً ليك، تم استلامها ❤️")
        return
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

async def sendprice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await on_message(update, context)

def main():
    app=Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("sendpoints", sendpoints))
    app.add_handler(CommandHandler("price", sendprice))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT | filters.PHOTO, on_message))
    print("Bot is running...", flush=True)
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
