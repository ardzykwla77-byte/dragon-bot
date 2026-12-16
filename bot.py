import os, json, logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
DATA_FILE = "data.json"

# الرتب
RANKS = [
    (0, "🥉 برونزي"),
    (500, "🥈 فضي"),
    (1500, "🥇 ذهبي"),
    (3000, "💎 بلاتيني"),
    (6000, "👑 ماسي"),
    (10000, "🐉 تنين"),
]

def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_rank(points):
    rank = RANKS[0][1]
    for min_p, name in RANKS:
        if points >= min_p:
            rank = name
    return rank

def get_user(data, user_id, username):
    if str(user_id) not in data:
        data[str(user_id)] = {"name": username, "points": 0, "total_spent": 0}
    return data[str(user_id)]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    user = update.effective_user
    u = get_user(data, user.id, user.username or user.first_name)
    save_data(data)
    keyboard = [
        [InlineKeyboardButton("🛒 المتجر", url="https://t.me/dragoon_stoore"),
         InlineKeyboardButton("🎁 نقاطي", callback_data="points")],
        [InlineKeyboardButton("👑 رتبتي", callback_data="rank"),
         InlineKeyboardButton("🏆 صدارة الشهر", callback_data="top")],
        [InlineKeyboardButton("💬 الدعم", url="https://t.me/draagon_store")],
    ]
    text = f"""🐉 👑 𝐃𝐑𝐀𝐆𝐎𝐍 𝐒𝐓𝐎𝐑𝐄 👑 🐉

أهلا بيك يا {user.first_name} 🎮

وجهتك الأولى في السودان للألعاب والتطبيقات

🎁 نقاطك: {u['points']}
👑 رتبتك: {get_rank(u['points'])}

اختار من تحت 👇"""
    if update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    else:
        await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = load_data()
    user = query.from_user
    u = get_user(data, user.id, user.username or user.first_name)

    if query.data == "points":
        text = f"""🎁 نقاطك

نقاطك الحالية: {u['points']}
👑 رتبتك: {get_rank(u['points'])}

💡 كل 1000 نقطة = 60 شدة ببجي
💡 كل عملية شراء بتديك نقاط"""
        kb = [[InlineKeyboardButton("🔙 رجوع", callback_data="back")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(kb))

    elif query.data == "rank":
        text = "👑 الرتب:\n\n"
        for min_p, name in RANKS:
            mark = "✅" if u['points'] >= min_p else "🔒"
            text += f"{mark} {name} - من {min_p} نقطة\n"
        text += f"\nرتبتك الحالية: {get_rank(u['points'])}"
        kb = [[InlineKeyboardButton("🔙 رجوع", callback_data="back")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(kb))

    elif query.data == "top":
        sorted_users = sorted(data.items(), key=lambda x: x[1]['points'], reverse=True)[:10]
        text = "🏆 صدارة الشهر - 𝐃𝐑𝐀𝐆𝐎𝐍 𝐒𝐓𝐎𝐑𝐄\n\n"
        for i, (uid, info) in enumerate(sorted_users, 1):
            medal = ["🥇","🥈","🥉"][i-1] if i <= 3 else f"{i}."
            text += f"{medal} {info['name']} - {info['points']} نقطة\n"
        if not sorted_users:
            text += "لسه مافي زول، كن انت الأول 🐉"
        kb = [[InlineKeyboardButton("🔙 رجوع", callback_data="back")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(kb))

    elif query.data == "shop":
        text = """🛒 المتجر - 𝐃𝐑𝐀𝐆𝐎𝐍 𝐒𝐓𝐎𝐑𝐄

اختر اللعبة:"""
        kb = [
            [InlineKeyboardButton("🔥 ببجي موبايل", callback_data="pubg")],
            [InlineKeyboardButton("🎯 فري فاير", callback_data="freefire")],
            [InlineKeyboardButton("📱 تطبيقات بريميوم", callback_data="apps")],
            [InlineKeyboardButton("🔙 رجوع", callback_data="back")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(kb))

    elif query.data in ["pubg", "freefire", "apps"]:
        names = {"pubg": "ببجي موبايل", "freefire": "فري فاير", "apps": "تطبيقات بريميوم"}
        text = f"""🛒 {names[query.data]}

عشان تطلب، راسل الدعم واكتب:
- نوع الشحن
- الكمية
- ID حسابك

وسيتم الرد عليك بسرعة ⚡"""
        kb = [[InlineKeyboardButton("💬 اطلب من الدعم", url="https://t.me/BotDragonStoreBot")],
              [InlineKeyboardButton("🔙 رجوع", callback_data="back")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(kb))

    elif query.data == "back":
        await start(update, context)

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Bot is running...")
    app.run_polling()
if __name__ == "__main__":
    main()
