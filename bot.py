import os, json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.getenv("9170646987:AAGGicjYxW8xBbfyXj6m4ilh3T_0Kcsn80I")
DATA_FILE = "data.json"

RANKS = [(0,"🥉 برونزي"),(500,"🥈 فضي"),(1500,"🥇 ذهبي"),(3000,"💎 بلاتيني"),(6000,"👑 ماسي"),(10000,"🐉 تنين")]

def load_data():
    try:
        with open(DATA_FILE,"r",encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    with open(DATA_FILE,"w",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)

def get_rank(p):
    r = RANKS[0][1]
    for m,n in RANKS:
        if p>=m:
            r=n
    return r

def get_user(data,uid,name):
    if str(uid) not in data:
        data[str(uid)]={"name":name,"points":0,"total_spent":0}
    return data[str(uid)]

def main_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🛒 المتجر",url="https://t.me/dragoon_stoore"),InlineKeyboardButton("🎁 نقاطي",callback_data="points")],
        [InlineKeyboardButton("👑 رتبتي",callback_data="rank"),InlineKeyboardButton("🏆 صدارة الشهر",callback_data="top")],
        [InlineKeyboardButton("💬 الدعم",url="https://t.me/draagon_store")],
    ])

async def send_main(query, user, u):
    text=f"🐉 👑 𝐃𝐑𝐀𝐆𝐎𝐍 𝐒𝐓𝐎𝐑𝐄 👑 🐉\n\nأهلا بيك يا {user.first_name} 🎮\n\nوجهتك الأولى في السودان للألعاب والتطبيقات\n\n🎁 نقاطك: {u['points']}\n👑 رتبتك: {get_rank(u['points'])}\n\nاختار من تحت 👇"
    await query.message.reply_text(text, reply_markup=main_kb())

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data=load_data()
    user=update.effective_user
    u=get_user(data,user.id,user.username or user.first_name)
    save_data(data)
    if update.callback_query:
        q=update.callback_query
        try:
            await q.edit_message_reply_markup(reply_markup=None)
        except:
            pass
        try:
            await q.message.delete()
        except:
            pass
        await send_main(q,user,u)
    else:
        await update.message.reply_text(f"🐉 👑 𝐃𝐑𝐀𝐆𝐎𝐍 𝐒𝐓𝐎𝐑𝐄 👑 🐉\n\nأهلا بيك يا {user.first_name} 🎮\n\n🎁 نقاطك: {u['points']}\n👑 رتبتك: {get_rank(u['points'])}\n\nاختار من تحت 👇", reply_markup=main_kb())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query=update.callback_query
    await query.answer()
    try:
        await query.edit_message_reply_markup(reply_markup=None)
    except:
        pass
    try:
        await query.message.delete()
    except:
        pass
    data=load_data()
    user=query.from_user
    u=get_user(data,user.id,user.username or user.first_name)
    save_data(data)
    back=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 رجوع",callback_data="back")]])
    if query.data=="points":
        # زرار الاستبدال - بيظهر طوالي حتى لو نقاطك 0
        kb=InlineKeyboardMarkup([
            [InlineKeyboardButton("🎁 استبدال 1000 نقطة = 60 شدة",callback_data="redeem_1000")],
            [InlineKeyboardButton("🔙 رجوع",callback_data="back")]
        ])
        await query.message.reply_text(f"🎁 نقاطك\n\nنقاطك: {u['points']}\n👑 رتبتك: {get_rank(u['points'])}\n\n💡 كل 1000 نقطة = 60 شدة ببجي", reply_markup=kb)
    elif query.data=="redeem_1000":
        if u['points'] < 1000:
            kb=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 رجوع",callback_data="back")]])
            await query.message.reply_text(f"❌ نقاطك ما كافية\n\nعندك: {u['points']} / 1000\nلازم تتم 1000 نقطة عشان تستبدل 60 شدة", reply_markup=kb)
            return
        kb=InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ أيوا، استبدل",callback_data="confirm_redeem")],
            [InlineKeyboardButton("❌ لا، رجوع",callback_data="back")]
        ])
        await query.message.reply_text(f"🎁 تأكيد الاستبدال\n\nح نخصم منك: 1000 نقطة\nح نديك: 60 شدة\nنقاطك المتبقية بعد الاستبدال: {u['points']-1000}\n\nمتأكد؟", reply_markup=kb)
    elif query.data=="confirm_redeem":
        if u['points'] < 1000:
            await query.message.reply_text("❌ نقاطك ما كافية", reply_markup=back)
            return
        u['points'] -= 1000
        u['total_spent'] = u.get('total_spent', 0) + 1
        save_data(data)
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("💬 استلم من الدعم",url="https://t.me/draagon_store")],[InlineKeyboardButton("🔙 رجوع",callback_data="back")]])
        await query.message.reply_text(f"✅ تم الاستبدال بنجاح!\n\n🎁 خصمنا: 1000 نقطة\n💰 ليك: 60 شدة\n🎁 نقاطك المتبقية: {u['points']}\n\n📩 رسل رسالة للدعم واكتب:\nاستبدلت 1000 نقطة = 60 شدة\nاسمك: {user.first_name}", reply_markup=kb)
    elif query.data=="rank":
        t="👑 الرتب:\n\n"
        for m,n in RANKS:
            t+=f"{'✅' if u['points']>=m else '🔒'} {n} - من {m} نقطة\n"
        t+=f"\nرتبتك: {get_rank(u['points'])}"
        await query.message.reply_text(t, reply_markup=back)
    elif query.data=="top":
        s=sorted(data.items(), key=lambda x: x[1]['points'], reverse=True)[:10]
        t="🏆 صدارة الشهر\n\n"
        for i,(uid,info) in enumerate(s,1):
            medal=["🥇","🥈","🥉"][i-1] if i<=3 else f"{i}."
            t+=f"{medal} {info['name']} - {info['points']} نقطة\n"
        if not s:
            t+="لسه مافي زول، كن انت الأول 🐉"
        await query.message.reply_text(t, reply_markup=back)
    elif query.data=="shop":
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("🔥 ببجي موبايل",callback_data="pubg")],[InlineKeyboardButton("🎯 فري فاير",callback_data="freefire")],[InlineKeyboardButton("📱 تطبيقات بريميوم",callback_data="apps")],[InlineKeyboardButton("🔙 رجوع",callback_data="back")]])
        await query.message.reply_text("🛒 المتجر - اختر اللعبة:", reply_markup=kb)
    elif query.data in ["pubg","freefire","apps"]:
        names={"pubg":"ببجي موبايل","freefire":"فري فاير","apps":"تطبيقات بريميوم"}
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("💬 اطلب من الدعم",url="https://t.me/BotDragonStoreBot")],[InlineKeyboardButton("🔙 رجوع",callback_data="back")]])
        await query.message.reply_text(f"🛒 {names[query.data]}\n\nراسل الدعم واكتب:\n- نوع الشحن\n- الكمية\n- ID حسابك", reply_markup=kb)
    elif query.data=="back":
        await send_main(query,user,u)

def main():
    app=Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start",start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Bot is running...")
    app.run_polling()

if __name__=="__main__":
    main()
import os, json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

TOKEN = "9170646987:AAGGicjYxW8xBbfyXj6m4ilh3T_0Kcsn80I"  # <-- انت ضيف التوكن هنا
ADMIN_ID = 7428298199  # <-- ايديك انت
DATA_FILE = "data.json"

RANKS = [(0,"🥉 برونزي"),(500,"🥈 فضي"),(1500,"🥇 ذهبي"),(3000,"💎 بلاتيني"),(6000,"👑 ماسي"),(10000,"🐉 تنين")]

def load_data():
    try:
        with open(DATA_FILE,"r",encoding="utf-8") as f:
            return json.load(f)
    except:
        return {"users":{}, "states":{}}
def save_data(d):
    with open(DATA_FILE,"w",encoding="utf-8") as f:
        json.dump(d,f,ensure_ascii=False,indent=2)
def get_rank(p):
    r=RANKS[0][1]
    for m,n in RANKS:
        if p>=m: r=n
    return r
def get_user(d,uid,name):
    if str(uid) not in d["users"]:
        d["users"][str(uid)]={"name":name,"points":0,"total_spent":0}
    return d["users"][str(uid)]

def main_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🛒 المتجر",url="https://t.me/dragoon_stoore"),InlineKeyboardButton("🎁 نقاطي",callback_data="points")],
        [InlineKeyboardButton("👑 رتبتي",callback_data="rank"),InlineKeyboardButton("🏆 صدارة الشهر",callback_data="top")],
        [InlineKeyboardButton("💬 الدعم",url="https://t.me/draagon_store")],
    ])

async def send_main(query,user,u):
    txt=f"🐉 👑 𝐃𝐑𝐀𝐆𝐎𝐍 𝐒𝐓𝐎𝐑𝐄 👑 🐉\n\nأهلا بيك يا {user.first_name} 🎮\n\nوجهتك الأولى في السودان للألعاب والتطبيقات\n\n🎁 نقاطك: {u['points']}\n👑 رتبتك: {get_rank(u['points'])}\n\nاختار من تحت 👇"
    await query.message.reply_text(txt, reply_markup=main_kb())

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    d=load_data(); user=update.effective_user
    u=get_user(d,user.id,user.username or user.first_name); save_data(d)
    if update.callback_query:
        q=update.callback_query
        try: await q.message.delete()
        except: pass
        await send_main(q,user,u)
    else:
        await update.message.reply_text(f"🐉 👑 𝐃𝐑𝐀𝐆𝐎𝐍 𝐒𝐓𝐎𝐑𝐄 👑 🐉\n\nأهلا بيك يا {user.first_name} 🎮\n\n🎁 نقاطك: {u['points']}\n👑 رتبتك: {get_rank(u['points'])}\n\nاختار من تحت 👇", reply_markup=main_kb())

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    d=load_data(); user=update.effective_user
    if user.id == ADMIN_ID:
        st=d.get("states",{}).get(str(user.id))
        if st and st.get("step")=="wait_redeem_photos":
            uid=st["uid"]; redeem=st["redeem"]
            photos=st.get("photos",[])
            photos.append(update.message.photo[-1].file_id)
            if len(photos) < 2:
                d["states"][str(user.id)]["photos"]=photos; save_data(d)
                await update.message.reply_text("✅ وصلت الصورة الأولى (صورة الشحن)\nهسي ارسل الصورة التانية (تم الشحن بنجاح)")
                return
            u=d["users"].get(str(uid))
            if u:
                u["points"] -= redeem
                save_data(d)
                await context.bot.send_photo(uid, photos[0], caption="📩 صورة الشحن")
                await context.bot.send_photo(uid, photos[1], caption=f"✅ تم إسترداد نقاطك بنجاح!\n\nتم خصم: {redeem} نقطة\nمتبقي ليك: {u['points']} نقطة\nشكراً لثقتكم بنا 🐉")
                await update.message.reply_text(f"✅ تم، خصمنا {redeem} من الزبون وارسلنا ليهو الصورتين\nمتبقي ليهو: {u['points']}")
            d["states"].pop(str(user.id),None); save_data(d)
            return
    if user.id != ADMIN_ID:
        u=get_user(d,user.id,user.username or user.first_name); save_data(d)
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("✅ تم التحقق",callback_data=f"verify_{user.id}")]])
        await context.bot.send_photo(ADMIN_ID, update.message.photo[-1].file_id, caption=f"📩 إشعار جديد\n\nمن: @{user.username or user.first_name} (ID: {user.id})\nنقاطو الحالية: {u['points']}", reply_markup=kb)
        await update.message.reply_text("✅ وصل الإشعار، جاري التحقق... ح نرسل ليك النقاط أول ما نتحقق 🐉")
        return

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    d=load_data(); user=update.effective_user
    if user.id == ADMIN_ID:
        st=d.get("states",{}).get(str(user.id))
        if st and st.get("step")=="wait_points":
            try: pts=int(update.message.text.strip())
            except:
                await update.message.reply_text("اكتب رقم بس، مثلاً: 200"); return
            uid=st["uid"]; u=d["users"].get(str(uid))
            if u:
                u["points"] += pts; save_data(d)
                await context.bot.send_message(uid, f"🎁 تم إستلام مكافأة النقاط {pts} نقطة 🎁\n\nنقاطك هسي: {u['points']}\nرتبتك: {get_rank(u['points'])}")
                await update.message.reply_text(f"✅ تم، ضفنا {pts} نقطة للزبون\nنقاطو هسي: {u['points']}")
            d["states"].pop(str(user.id),None); save_data(d); return

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q
