import os, json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

TOKEN = os.getenv("9170646987:AAGGicjYxW8xBbfyXj6m4ilh3T_0Kcsn80I")
ADMIN_ID = 7428298199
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

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(text="تمام، اخترت: " + query.data)

def main():
    token = os.getenv("BOT_TOKEN")
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
