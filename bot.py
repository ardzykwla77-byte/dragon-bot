import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 7428298199

BANK_TEXT = """قم بالإيداع لرقم الحساب*
        *7740966*
*باسم*
" *عبدالله شمس الدين* "

──────────────────
2-  *[التعليق : مقابل خدمة إلكترونية من DARK * ]
🛑*لا اقبل اشعار بدون تعليق*🛑"""

users = {}
orders = {}
waiting_success_img = {}
waiting_points_btn = {}
session_msgs = {}

CATS = ["60 UC", "325 UC", "660 UC", "1800 UC"]
def main_kb():
def main_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎁 نقاطي", callback_data="my_points"),
         InlineKeyboardButton("🛒 المتجر", callback_data="order")],
        [InlineKeyboardButton("🏆 صدارة الشهر", callback_data="leaderboard"),
         InlineKeyboardButton("👑 رتبتي", callback_data="my_rank")],
        [InlineKeyboardButton("🎁 استرداد النقاط", callback_data="redeem")],
        [InlineKeyboardButton("💬 الدعم", callback_data="support")],
    ])
       
def cats_kb():
    kb = [[InlineKeyboardButton(c, callback_data=f"cat_{c}")] for c in CATS]
    kb.append([InlineKeyboardButton("🔙 رجوع", callback_data="back")])
    return InlineKeyboardMarkup(kb)

def admin_kb(uid):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ تأكيد الطلب", callback_data=f"confirm_{uid}")],
        [InlineKeyboardButton("❌ رفض الطلب", callback_data=f"reject_{uid}")],
        [InlineKeyboardButton("📤 طلب الاشعار", callback_data=f"ask_receipt_{uid}")],
        [InlineKeyboardButton("🎁 ارسال نقاط", callback_data=f"addpoints_{uid}")],
        [InlineKeyboardButton("❌ انهاء الجلسة", callback_data="end_session")],
    ])
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    users.setdefault(u.id, {"points": 0, "name": u.first_name})
    if u.id == ADMIN_ID:
        m = await update.message.reply_text("👨‍💼 لوحة الأدمن\nانتظر الطلبات...", reply_markup=main_kb())
    else:
        m = await update.message.reply_text(f"أهلاً {u.first_name} 👋\nاختر من القائمة:", reply_markup=main_kb())
    await track(context, u.id, m)

async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    users.setdefault(user.id, {"points": 0, "name": user.first_name})
    text = update.message.text or ""

    # 1 - الأدمن دوس زر النقاط وكتب الرقم
    if user.id == ADMIN_ID and user.id in waiting_points_btn and text.strip().isdigit():
        target = waiting_points_btn.pop(user.id)
        pts = int(text.strip())
        users.setdefault(target, {"points": 0})["points"] = users[target].get("points", 0) + pts
        m = await context.bot.send_message(target, f"🎁 مبروك! تمت إضافة {pts} نقطة لرصيدك\nرصيدك الحالي: {users[target]['points']} نقطة")
        await track(context, target, m)
        await update.message.reply_text(f"✅ اترسلت {pts} نقطة للزبون")
        return

    # 2 - الأدمن يرسل صورة النجاح
    if user.id == ADMIN_ID and user.id in waiting_success_img and update.message.photo:
        target = waiting_success_img.pop(user.id)
        photo = update.message.photo[-1].file_id
        m = await context.bot.send_photo(target, photo, caption="✅ تم الشحن بنجاح 🎉")
        await track(context, target, m)
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🎁 ارسال نقاط للزبون", callback_data=f"addpoints_{target}")]])
        await update.message.reply_text("✅ الصورة اترسلت للزبون\n\nدوس الزر عشان ترسل ليه نقاط:", reply_markup=kb)
        return

    # 3 - الأدمن يكتب أي شي - سعر أو أي كلام - يترسل للزبون + نص الحساب
    if user.id == ADMIN_ID and text and not text.startswith("/"):
        done = [uid for uid, o in orders.items() if o.get("step") == "done"]
        if done:
            target = done[-1]
            m = await context.bot.send_message(target, f"{text}\n\n{BANK_TEXT}")
            await track(context, target, m)
            await update.message.reply_text("✅ اترسلت للزبون")
            return

    # 4 - الزبون يرسل ID ببجي
    if user.id in orders and orders[user.id].get("step") == "wait_id":
        orders[user.id]["pubg_id"] = text
        orders[user.id]["step"] = "done"
        o = orders[user.id]
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("✅ تأكيد الطلب", callback_data=f"confirm_{user.id}")]])
        m = await context.bot.send_message(ADMIN_ID, f"📦 طلب جديد\n👤 {user.first_name}\n🆔 {text}\n📦 {o['cat']}\n\nاكتب أي شي للزبون - سعر أو أي كلام:")
        await track(context, ADMIN_ID, m)
        await update.message.reply_text("✅ تم استلام طلبك، انتظر رد الأدمن")
        return
async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    user = q.from_user
    users.setdefault(user.id, {"points": 0, "name": user.first_name})
    data = q.data

    if data == "back":
        await q.edit_message_text("اختر من القائمة:", reply_markup=main_kb())
        return

    if data == "order":
        await q.edit_message_text("اختر الباقة:", reply_markup=cats_kb())
        return

    if data == "prices":
        txt = "💰 الأسعار:\n\n60 UC - اسأل الأدمن\n325 UC - اسأل الأدمن\n660 UC - اسأل الأدمن\n1800 UC - اسأل الأدمن\n\nالأسعار بتتغير، اكتب للأدمن للتأكيد"
        await q.edit_message_text(txt, reply_markup=main_kb())
        return

    if data == "my_points":
        await q.edit_message_text(f"🎁 نقاطك: {users[user.id].get('points',0)} نقطة", reply_markup=main_kb())
        return

    if data == "my_orders":
        o = orders.get(user.id)
        if not o:
            await q.edit_message_text("📦 ما عندك طلبات لسه", reply_markup=main_kb())
        else:
            await q.edit_message_text(f"📦 طلبك الأخير:\n📦 {o.get('cat')}\n🆔 {o.get('pubg_id','-')}", reply_markup=main_kb())
        return

    if data == "support":
        await q.edit_message_text("📞 اكتب رسالتك، وح توصل للأدمن طوالي", reply_markup=main_kb())
        return

    if data.startswith("cat_"):
        cat = data.replace("cat_", "")
        orders[user.id] = {"cat": cat, "step": "wait_id"}
        await q.edit_message_text(f"اخترت: {cat}\n\nارسل ID ببجي حقك:")
        return

    if data.startswith("addpoints_"):
        target = int(data.replace("addpoints_", ""))
        waiting_points_btn[user.id] = target
        await q.edit_message_text("🎁 اكتب عدد النقاط العايز ترسلها\nمثلاً: 500")
        return

    if data.startswith("confirm_"):
        target = int(data.replace("confirm_", ""))
        waiting_success_img[user.id] = target
        await q.edit_message_text("✅ تم التأكيد\n\nارسل الآن صورة تم الشحن بنجاح:")
        return

    if data.startswith("reject_"):
        target = int(data.replace("reject_", ""))
        m = await context.bot.send_message(target, "❌ للأسف تم رفض طلبك، تواصل مع الأدمن")
        await track(context, target, m)
        await q.edit_message_text("❌ تم رفض الطلب")
        return

    if data.startswith("ask_receipt_"):
        target = int(data.replace("ask_receipt_", ""))
        m = await context.bot.send_message(target, "📤 ارسل صورة اشعار التحويل:")
        await track(context, target, m)
        await q.edit_message_text("✅ طلبت منو الاشعار")
        return

    if data == "end_session":
        uid = user.id
        for mid in session_msgs.get(uid, []):
            try: await context.bot.delete_message(uid, mid)
            except: pass
        session_msgs[uid] = []
        orders.pop(uid, None)
        try:
            await q.edit_message_text("✅ تم مسح رسائل البوت\n\nعشان تمسح رسائلك انت: اضغط مطولاً على الشات -> مسح السجل")
        except:
            await context.bot.send_message(uid, "✅ تم مسح رسائل البوت")
        return
def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT | filters.PHOTO, on_message))
    print("Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
