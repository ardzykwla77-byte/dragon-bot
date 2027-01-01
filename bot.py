import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 123456789  # <-- غير الرقم ده برقم الآيدي حقك انت

BANK_TEXT = """🏦 بنكك: 1234567 - اسمك
💳 فودافون: 0912345678"""

users = {}
orders = {}
waiting_success_img = {}
waiting_points = {}
session_msgs = {}

CATS = {
    "60 UC": 5,
    "325 UC": 15,
    "660 UC": 30,
    "1800 UC": 80,
}
def main_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🛒 طلب شحن", callback_data="order")],
        [InlineKeyboardButton("🎁 نقاطي", callback_data="my_points")],
        [InlineKeyboardButton("❌ انهاء الجلسة", callback_data="end_session")],
    ])

def cats_kb():
    kb = [[InlineKeyboardButton(c, callback_data=f"cat_{c}")] for c in CATS]
    kb.append([InlineKeyboardButton("🔙 رجوع", callback_data="back")])
    return InlineKeyboardMarkup(kb)

async def track(context, chat_id, msg):
    session_msgs.setdefault(chat_id, []).append(msg.message_id)
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    users.setdefault(u.id, {"points": 0, "name": u.first_name})
    m = await update.message.reply_text(f"أهلاً {u.first_name} 👋\nاختر من القائمة:", reply_markup=main_kb())
    await track(context, u.id, m)

async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    users.setdefault(user.id, {"points": 0, "name": user.first_name})
    text = update.message.text or ""

    # 1 - الأدمن يكتب عدد النقاط
    if user.id == ADMIN_ID and user.id in waiting_points and text.strip().isdigit():
        info = waiting_points.pop(user.id)
        target = info["target"]
        pts = int(text.strip())
        users.setdefault(target, {"points": 0})["points"] = users[target].get("points", 0) + pts
        m = await context.bot.send_photo(target, info["photo"], caption=f"✅ تم الشحن بنجاح 🎉\n\n🎁 تمت إضافة {pts} نقطة لرصيدك\nرصيدك الحالي: {users[target]['points']} نقطة")
        await track(context, target, m)
        await update.message.reply_text(f"✅ اترسلت للزبون مع {pts} نقطة")
        return

    # 2 - الأدمن يرسل صورة النجاح -> نسأله عن النقاط
    if user.id == ADMIN_ID and user.id in waiting_success_img and update.message.photo:
        target = waiting_success_img.pop(user.id)
        photo = update.message.photo[-1].file_id
        waiting_points[user.id] = {"target": target, "photo": photo}
        await update.message.reply_text("📸 الصورة اتحفظت\n\nكم نقطة عايز تدي الزبون؟\nاكتب الرقم بس، مثلاً: 50")
        return

    # 3 - الأدمن يرسل أي رسالة عادية -> تصل للزبون
    if user.id == ADMIN_ID and text and not text.startswith("/"):
        done = [uid for uid, o in orders.items() if o.get("step") == "done"]
        if done:
            target = done[-1]
            full = f"{text}\n\n{BANK_TEXT}"
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("📤 إرسال الاشعار", callback_data="send_receipt")]])
            m = await context.bot.send_message(target, full, reply_markup=kb)
            await track(context, target, m)
            await update.message.reply_text("✅ اترسلت للزبون")
            return

    # 4 - الزبون يرسل ID اللعبة
    if user.id in orders and orders[user.id].get("step") == "wait_id":
        orders[user.id]["pubg_id"] = text
        orders[user.id]["step"] = "done"
        o = orders[user.id]
        m = await context.bot.send_message(ADMIN_ID, f"📦 طلب جديد\n👤 {user.first_name}\n🆔 {text}\n📦 {o['cat']}\n\nاكتب السعر للزبون:")
        await track(context, ADMIN_ID, m)
        await update.message.reply_text("✅ تم استلام طلبك، انتظر السعر من الأدمن")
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

    if data == "my_points":
        await q.edit_message_text(f"🎁 نقاطك: {users[user.id].get('points',0)} نقطة", reply_markup=main_kb())
        return

    if data.startswith("cat_"):
        cat = data.replace("cat_", "")
        orders[user.id] = {"cat": cat, "step": "wait_id"}
        await q.edit_message_text(f"اخترت: {cat}\n\nارسل ID ببجي حقك:")
        return

    if data == "send_receipt":
        orders[user.id] = orders.get(user.id, {})
        orders[user.id]["step"] = "wait_receipt"
        await q.edit_message_text("📤 ارسل صورة الاشعار:")
        return

    if data == "end_session":
        uid = user.id
        if uid in session_msgs:
            for mid in session_msgs.get(uid, []):
                try: await context.bot.delete_message(uid, mid)
                except: pass
            session_msgs[uid] = []
        orders.pop(uid, None)
        try: await q.edit_message_text("✅ تم مسح جميع رسائل الجلسة حرفياً")
        except: await context.bot.send_message(uid, "✅ تم مسح جميع رسائل الجلسة حرفياً")
        return

    # أزرار الأدمن
    if data.startswith("confirm_"):
        target = int(data.replace("confirm_", ""))
        waiting_success_img[user.id] = target
        await q.edit_message_text("✅ تم التأكيد\n\nارسل الآن صورة تم الشحن بنجاح:")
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
