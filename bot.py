import os, json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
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
        await query.message.reply_text(f"🎁 نقاطك\n\nنقاطك: {u['points']}\n👑 رتبتك: {get_rank(u['points'])}\n\n💡 كل 1000 نقطة = 60 شدة ببجي", reply_markup=back)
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
