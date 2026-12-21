import os, json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
DATA_FILE = "data.json"
ADMIN_ID = 7428298199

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
        [InlineKeyboardButton("🎁 استرداد النقاط",callback_data="redeem")],
        [InlineKeyboardButton("💬 الدعم",url="https://t.me/draagon_store")],
    ])

async def send_main(query, user, u):
    text=f"🐉 👑 DRAGON STORE 👑 🐉\n\nأهلا بيك يا {user.first_name}\n\n🎁 نقاطك: {u['points']}\n👑 رتبتك: {get_rank(u['points'])}\n\nاختار من تحت 👇"
    await query.message.reply_text(text, reply_markup=main_kb())

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
        await send_main(q,user,u)
    else:
        await update.message.reply_text(f"🐉 👑 DRAGON STORE 👑 🐉\n\nأهلا بيك يا {user.first_name}\n\n🎁 نقاطك: {u['points']}\n👑 رتبتك: {get_rank(u['points'])}\n\nاختار من تحت 👇\n\n💡 لإرسال إشعار الدفع، ارسل صورة الإشعار هنا", reply_markup=main_kb())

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

    if d=="redeem":
        if u['points'] < 1000:
            await query.message.reply_text(f"❌ نقاطك غير كافية\n\nنقاطك: {u['points']}\nلازم 1000 على الأقل", reply_markup=back)
            return
        # الخطوة 1: نطلب ID اللعبة
        context.user_data['redeem_step'] = 'awaiting_game_id'
        cancel_kb = InlineKeyboardMarkup([[InlineKeyboardButton("❌ إلغاء", callback_data="cancel_redeem")]])
        await query.message.reply_text(
            "🎁 استرداد النقاط\n\n"
            "قبل ما نكمل، محتاجين بيانات الشحن:\n\n"
            "🎮 الخطوة 1 / 2\n"
            "اكتب الـ ID حق اللعبة تبعك:\n"
            "مثال: 5123456789",
            reply_markup=cancel_kb)
        return

    if d=="cancel_redeem":
        context.user_data.pop('redeem_step', None)
        context.user_data.pop('redeem_game_id', None)
        context.user_data.pop('redeem_player_name', None)
        context.user_data.pop('redeem_amount', None)
        await query.message.reply_text("❌ تم إلغاء الاسترداد", reply_markup=back)
        return

    if d=="confirm_redeem_final":
        amount = context.user_data.get('redeem_amount', 0)
        game_id = context.user_data.get('redeem_game_id', '-')
        player_name = context.user_data.get('redeem_player_name', '-')
        # نمسح الحالة المؤقتة
        context.user_data.pop('redeem_step', None)
        context.user_data.pop('redeem_game_id', None)
        context.user_data.pop('redeem_player_name', None)
        context.user_data.pop('redeem_amount', None)

        kb_admin=InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ تم الشحن - ارسل تأكيد",callback_data=f"approve_redeem_{user.id}_{amount}")],
            [InlineKeyboardButton("❌ رفض",callback_data=f"reject_redeem_{user.id}_{amount}")]
        ])
        await context.bot.send_message(ADMIN_ID,
            f"🔥 طلب استرداد جديد 🔥\n\n"
            f"👤 الزبون: @{user.username or user.first_name}\n"
            f"🆔 تيليجرام ID: {user.id}\n\n"
            f"🎮 ID اللعبة: {game_id}\n"
            f"👤 اسم اللاعب: {player_name}\n\n"
            f"💎 يريد استرداد: {amount} نقطة\n"
            f"🎁 نقاطه الحالية:
