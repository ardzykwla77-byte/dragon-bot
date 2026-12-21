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
        context.user_data['redeem_step']='awaiting_game_id'
        cancel_kb=InlineKeyboardMarkup([[InlineKeyboardButton("❌ إلغاء",callback_data="cancel_redeem")]])
        await query.message.reply_text("🎁 استرداد النقاط\n\nقبل ما نكمل، محتاجين بيانات الشحن:\n\n🎮 الخطوة 1 / 2\nاكتب الـ ID حق اللعبة تبعك:\nمثال: 5123456789", reply_markup=cancel_kb)
        return

    if d=="cancel_redeem":
        context.user_data.pop('redeem_step',None)
        context.user_data.pop('redeem_game_id',None)
        context.user_data.pop('redeem_player_name',None)
        context.user_data.pop('redeem_amount',None)
        await query.message.reply_text("❌ تم إلغاء الاسترداد", reply_markup=back)
        return

    if d=="confirm_redeem_final":
        amount=context.user_data.get('redeem_amount',0)
        game_id=context.user_data.get('redeem_game_id','-')
        player_name=context.user_data.get('redeem_player_name','-')
        context.user_data.pop('redeem_step',None)
        context.user_data.pop('redeem_game_id',None)
        context.user_data.pop('redeem_player_name',None)
        context.user_data.pop('redeem_amount',None)
        kb_admin=InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ تم الشحن - ارسل تأكيد",callback_data=f"approve_redeem_{user.id}_{amount}")],
            [InlineKeyboardButton("❌ رفض",callback_data=f"reject_redeem_{user.id}_{amount}")]
        ])
        await context.bot.send_message(ADMIN_ID, f"🔥 طلب استرداد جديد 🔥\n\n👤 الزبون: @{user.username or user.first_name}\n🆔 تيليجرام ID: {user.id}\n\n🎮 ID اللعبة: {game_id}\n👤 اسم اللاعب: {player_name}\n\n💎 يريد استرداد: {amount} نقطة\n🎁 نقاطه الحالية: {u['points']}", reply_markup=kb_admin)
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
    if d=="points":
        await query.message.reply_text(f"🎁 نقاطك\n\nنقاطك: {u['points']}\n👑 رتبتك: {get_rank(u['points'])}\n\n💡 كل 1000 نقطة = 60 شدة ببجي", reply_markup=back)
    elif d=="rank":
        t="👑 الرتب:\n\n"
        for m,n in RANKS:
            t+=f"{'✅' if u['points']>=m else '🔒'} {n} - من {m} نقطة\n"
        t+=f"\nرتبتك: {get_rank(u['points'])}"
        await query.message.reply_text(t, reply_markup=back)
    elif d=="top":
        s=sorted(data.items(), key=lambda x: x[1]['points'], reverse=True)[:10]
        t="🏆 صدارة الشهر\n\n"
        for i,(uid2,info) in enumerate(s,1):
            medal=["🥇","🥈","🥉"][i-1] if i<=3 else f"{i}."
            t+=f"{medal} {info['name']} - {info['points']} نقطة\n"
        if not s: t+="لسه مافي زول، كن انت الأول 🐉"
        await query.message.reply_text(t, reply_markup=back)
    elif d=="shop":
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("🔥 ببجي موبايل",callback_data="pubg")],[InlineKeyboardButton("🎯 فري فاير",callback_data="freefire")],[InlineKeyboardButton("📱 تطبيقات بريميوم",callback_data="apps")],[InlineKeyboardButton("🔙 رجوع",callback_data="back")]])
        await query.message.reply_text("🛒 المتجر - اختر اللعبة:", reply_markup=kb)
    elif d in ["pubg","freefire","apps"]:
        names={"pubg":"ببجي موبايل","freefire":"فري فاير","apps":"تطبيقات بريميوم"}
        kb=InlineKeyboardMarkup([[InlineKeyboardButton("💬 اطلب من الدعم",url="https://t.me/BotDragonStoreBot")],[InlineKeyboardButton("🔙 رجوع",callback_data="back")]])
        await query.message.reply_text(f"🛒 {names[d]}\n\nراسل الدعم واكتب:\n- نوع الشحن\n- الكمية\n- ID حسابك", reply_markup=kb)
    elif d=="back":
        await send_main(query,user,u)

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user=update.effective_user
    if user.id==ADMIN_ID and 'awaiting_confirm_photos' in context.user_data:
        uid=context.user_data['awaiting_confirm_photos']
        amount=context.user_data.get('redeem_amount',0)
        context.user_data['confirm_count']=context.user_data.get('confirm_count',0)+1
        await context.bot.send_photo(uid, update.message.photo[-1].file_id, caption=f"✅ تم الشحن بنجاح\n\nتم استرداد {amount} نقطة وشحنها ليك 🎁")
        if context.user_data['confirm_count']>=2:
            del context.user_data['awaiting_confirm_photos']
            del context.user_data['confirm_count']
            await update.message.reply_text("✅ تم ارسال الصورتين للزبون")
        else:
            await update.message.reply_text("✅ تم ارسال الصورة الأولى، ارسل التانية")
        return
    if user.id==ADMIN_ID:
        return
    data=load_data()
    u=get_user(data,user.id,user.username or user.first_name)
    save_data(data)
    kb=InlineKeyboardMarkup([[InlineKeyboardButton("✅ تم التحقق",callback_data=f"verify_{user.id}")]])
    await context.bot.send_photo(ADMIN_ID, update.message.photo[-1].file_id, caption=f"🔔 إشعار دفع جديد\n\nالزبون: @{user.username or user.first_name}\nID: {user.id}\nنقاطه الحالية: {u['points']}", reply_markup=kb)
    await update.message.reply_text("✅ تم ارسال الإشعار للادمن، انتظر التحقق ⏳")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user=update.effective_user
    txt=update.message.text.strip()
    if user.id!=ADMIN_ID and context.user_data.get('redeem_step')=='awaiting_game_id':
        if len(txt)<4:
            await update.message.reply_text("⚠️ الـ ID دا شكلو قصير، اكتبو كامل 🎮")
            return
        context.user_data['redeem_game_id']=txt
        context.user_data['redeem_step']='awaiting_player_name'
        cancel_kb=InlineKeyboardMarkup([[InlineKeyboardButton("❌ إلغاء",callback_data="cancel_redeem")]])
        await update.message.reply_text(f"✅ تمام، ID حقك: {txt}\n\n👤 الخطوة 2 / 2\nهسي اكتب اسم اللاعب حقك:\nمثال: DRAGON", reply_markup=cancel_kb)
        return
    if user.id!=ADMIN_ID and context.user_data.get('redeem_step')=='awaiting_player_name':
        if len(txt)<2:
            await update.message.reply_text("⚠️ الاسم قصير، اكتب اسم اللاعب كامل 👤")
            return
        context.user_data['redeem_player_name']=txt
        context.user_data['redeem_step']='awaiting_confirm'
        data=load_data()
        u=get_user(data,user.id,user.username or user.first_name)
        redeem_amount=(u['points']//1000)*1000
        remain=u['points']-redeem_amount
        context.user_data['redeem_amount']=redeem_amount
        game_id=context.user_data.get('redeem_game_id')
        kb=InlineKeyboardMarkup([
            [InlineKeyboardButton(f"✅ نعم، استرد {redeem_amount} نقطة",callback_data="confirm_redeem_final")],
            [InlineKeyboardButton("❌ إلغاء",callback_data="cancel_redeem")]
        ])
        await update.message.reply_text(f"🐉🎁 تأكيد الاسترداد 🎁🐉\n\n🎮 ID اللعبة: {game_id}\n👤 اسم اللاعب: {txt}\n━━━━━━━━━━━━━━━\n🎁 نقاطك: {u['points']}\n💎 ح تسترد: {redeem_amount} نقطة\n💰 ح يفضل ليك: {remain} نقطة\n\nمتأكد؟", reply_markup=kb)
        return
    if user.id==ADMIN_ID and 'awaiting_points_for' in context.user_data:
        if not txt.isdigit():
            await update.message.reply_text("اكتب رقم بس، مثال: 500")
            return
        amount=int(txt)
        uid=context.user_data.pop('awaiting_points_for')
        kb=InlineKeyboardMarkup([[InlineKeyboardButton(f"📤 إرسال {amount} نقطة",callback_data=f"send_points_{uid}_{amount}")]])
        await update.message.reply_text(f"ح ترسل {amount} نقطة للزبون {uid}؟\nدوس ارسال للتأكيد", reply_markup=kb)
        return

def main():
    app=Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start",start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    print("Bot is running...")
    app.run_polling()

if __name__=="__main__":
    main()
