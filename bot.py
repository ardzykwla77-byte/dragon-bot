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
        redeem_amount=(u['points']//1000)*1000
        remain=u['points']-redeem_amount
        kb=InlineKeyboardMarkup([
            [InlineKeyboardButton(f"✅ تأكيد استرداد {redeem_amount} نقطة",callback_data=f"confirm_redeem_{redeem_amount}")],
            [InlineKeyboardButton("🔙 رجوع",callback_data="back")]
        ])
        await query.message.reply_text(f"🎁 استرداد النقاط\n\nنقاطك: {u['points']}\nح يتم استرداد: {redeem_amount}\nح يفضل عندك: {remain}\n\nمتأكد؟", reply_markup=kb)
        return

    if d.startswith("confirm_redeem_"):
        amount=int(d.split("_")[-1])
        kb_admin=InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ تم الشحن - ارسل تأكيد",callback_data=f"approve_redeem_{user.id}_{amount}")],
            [InlineKeyboardButton("❌ رفض",callback_data=f"reject_redeem_{user.id}_{amount}")]
        ])
        await context.bot.send_message(ADMIN_ID, f"🔔 طلب استرداد جديد\n\nالزبون: @{user.username or user.first_name}\nID: {user.id}\nيريد استرداد: {amount} نقطة\nنقاطه: {u['points']}", reply_markup=kb_admin)
        await query.message.reply_text("✅ تم ارسال طلب الاسترداد للادمن، انتظر التأكيد ⏳", reply_markup=back)
        return

    if d.startswith("approve_redeem_"):
        _,_,uid,amount=d.split("_")
        uid=int(uid); amount=int(amount)
        data=load_data()
        target=data.get(str(uid))
        if not target:
            await query.message.reply_text("الزبون غير موجود")
            return
        target['points']-=amount
        save_data(data)
        context.user_data['awaiting_confirm_photos']=uid
        context.user_data['confirm_count']=0
        context.user_data['redeem_amount']=amount
        await query.message.reply_text(f"✅ تم خصم {amount} نقطة\n\nهسي ارسل صورتين التأكيد:\n1- صورة الشحن\n2- صورة تم الشحن بنجاح", reply_markup=back)
        return

    if d.startswith("reject_redeem_"):
        _,_,uid,amount=d.split("_")
        await context.bot.send_message(int(uid), f"❌ تم رفض طلب استرداد {amount} نقطة، راسل الدعم")
        await query.message.reply_text("تم الرفض ✅")
        return

    if d.startswith("verify_"):
        uid=int(d.split("_")[-1])
        context.user_data['awaiting_points_for']=uid
        await query.message.reply_text(f"✅ تم التحقق من إشعار الزبون {uid}\n\nاكتب عدد النقاط، مثال:\n500")
        return

    if d.startswith("send_points_"):
        _,_,uid,amount=d.split("_")
        uid=int(uid); amount=int(amount)
        data=load_data()
        target=data.get(str(uid))
        if not target:
            await query.message.reply_text("الزبون غير موجود")
            return
        target['points']+=amount
        save_data(data)
        await context.bot.send_message(uid, f"🎁 تم استلام مكافأة النقاط {amount} نقطة\n\nنقاطك الحالية: {target['points']} نقطة\n👑 رتبتك: {get_rank(target['points'])}")
        await query.message.reply_text(f"✅ تم ارسال {amount} نقطة للزبون {uid}")
        return
