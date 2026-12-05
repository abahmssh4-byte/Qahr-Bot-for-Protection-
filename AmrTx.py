# Qahr-Bot-for-Protection-
بوت تليجرام حماية قروبات وقنوات وتشغيل بثوث وهمسات وغيرها
import os
import uuid
import asyncio
from pyrogram import Client, filters
from pyrogram.types import (
    InlineKeyboardMarkup, 
    InlineKeyboardButton, 
    ChatPermissions,
    InlineQueryResultArticle,
    InputMessageContent
)
from pytgcalls import PyTgCalls
from pytgcalls.types import MediaStream

# ==================== [ إعدادات الاتصال والتوكن والمعرفات ] ====================
API_ID = 12345                      # ضع الـ API ID الخاص بك هنا (من my.telegram.org)
API_HASH = "your_api_hash"          # ضع الـ API HASH الخاص بك هنا (من my.telegram.org)
BOT_TOKEN = "8539802385:AAFJw8KOo42WUzjnT2Ar-NilLsXqARqQ1GA"  # توكن بوتك المعتمد 🛡️
SESSION_STRING = "assistant_session" # كود جلسة حساب المساعد لتشغيل الصوت والفيديو

# بيانات المطور والاشتراك الإجباري
DEVELOPER_ID = 1788651575           # آيدي حسابك الشخصي (المطور قُأّهّـر)
DEVELOPER_USERNAME = "I711_V"        # يوزر المطور قُأّهّـر
CHANNEL_USERNAME = "MJANEEN100"      # يوزر قروب الاشتراك الإجباري الخاص بك

# تشغيل العميلين (البوت والمساعد)
bot = Client("GuardPlayBot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)
assistant = Client("AssistantClient", api_id=API_ID, api_hash=API_HASH, session_string=SESSION_STRING)
pytgcalls = PyTgCalls(assistant)

# ==================== [ قواعد البيانات المؤقتة ] ====================
if not hasattr(bot, "custom_replies"): bot.custom_replies = {}
if not hasattr(bot, "whisper_db"): bot.whisper_db = {}
playing_state = {}

# الردود التفاعلية والتسلية الجاهزة للأعضاء
local_replies = {
    "السلام عليكم": "وعليكم السلام ورحمة الله وبركاته، يا ميت أهلاً وسهلاً بك بنادينا! ✨",
    "صباح الخير": "صباح النور والسرور والورد والياسمين! 🌸 صباحك سعيد.",
    "منور": "النور نورك ونور الموجودين يا طيب! 🌟",
    "تفعيل": "البوت مفعّل ونشط وتحت خدمتكم يا أكارم! 🛡️",
    "كيف حالك": "الحمد لله بأفضل حال طالما أنتم بخير وصحة! دمت سالماً. ❤️",
    "المطور": f"مطور البوت وصاحب اللمسات الفخمة هو المطور **قُأّهّـر** (@{DEVELOPER_USERNAME}) 👑"
}

# ==================== [ دوال التحقق والإشراف ] ====================
# التحقق من رتبة المشرف أو المطور
async def is_admin(client, chat_id, user_id):
    if user_id == DEVELOPER_ID:
        return True
    try:
        member = await client.get_chat_member(chat_id, user_id)
        return member.status in ["administrator", "creator"]
    except Exception:
        return False

# فحص الاشتراك الإجباري للعضو
async def check_subscription(client, user_id):
    if user_id == DEVELOPER_ID:  # استثناء المطور من الاشتراك الإجباري
        return True
    try:
        member = await client.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in ["member", "administrator", "creator"]
    except Exception:
        return False

# رسالة التنبيه بالاشتراك الإجباري
async def send_sub_notice(message):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("👾 اضغط هنا للانضمام للقروب", url=f"https://t.me/{CHANNEL_USERNAME}")],
        [InlineKeyboardButton("قناة المطور قُأّهّـر 👑", url=f"https://t.me/{DEVELOPER_USERNAME}")]
    ])
    await message.reply_text(
        f"⚠️ **عذراً عزيزي {message.from_user.mention}!**\n\n"
        f"عليك الاشتراك أولاً في قروب الدعم والمطور لتتمكن من استخدام ميزات البوت الفخمة.\n\n"
        f"👈 يرجى الانضمام ثم أعد محاولة كتابة الأمر مجدداً.",
        reply_markup=keyboard
    )

# ==================== [ 1. نظام الهمس عبر الرد (مع فحص الاشتراك) ] ====================
@bot.on_message(filters.group & (filters.command(["whisper", "w"]) | filters.regex(r"^(همس|همسه)\s")))
async def whisper_by_reply(client, message):
    # فحص الاشتراك الإجباري أولاً
    if not await check_subscription(client, message.from_user.id):
        await send_sub_notice(message)
        return

    if not message.reply_to_message:
        await message.reply_text("⚠️ **يجب الرد (Reply) على رسالة العضو الذي تريد الهمس له!**")
        return

    text_parts = message.text.split(maxsplit=1)
    if len(text_parts) < 2:
        await message.reply_text("⚠️ **يرجى كتابة نص الهمسة بعد الأمر!**\nمثال: `همس سر غامض`")
        return
    
    whisper_text = text_parts[1]
    sender = message.from_user
    receiver = message.reply_to_message.from_user
    whisper_id = str(uuid.uuid4())[:8]

    client.whisper_db[whisper_id] = {
        "sender_id": sender.id, "sender_name": sender.first_name,
        "receiver_id": receiver.id, "receiver_name": receiver.first_name,
        "text": whisper_text
    }

    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton(text=f"🔑 افتح الهمسة (خاص بـ {receiver.first_name})", callback_data=f"r_whsp_{whisper_id}")
    ]])

    await message.reply_to_message.reply_text(
        f"📨 **همسة سرية**\n"
        f"👤 **من:** {sender.mention}\n"
        f"👤 **إلى:** {receiver.mention}\n\n"
        f"🔒 _برمجة نظام الهمس بواسطة المطور_ **قُأّهّـر** (@{DEVELOPER_USERNAME}).",
        reply_markup=keyboard
    )
    try: await message.delete()
    except: pass

@bot.on_callback_query(filters.regex(r"^r_whsp_"))
async def open_reply_whisper(client, callback_query):
    whisper_id = callback_query.data.split("_")[2]
    whisper_data = client.whisper_db.get(whisper_id)

    if not whisper_data:
        await callback_query.answer("❌ عذراً، انتهت صلاحية هذه الهمسة!", show_alert=True)
        return

    clicker_id = callback_query.from_user.id
    if clicker_id in [whisper_data["sender_id"], whisper_data["receiver_id"]]:
        await callback_query.answer(
            text=f"💬 همسة من {whisper_data['sender_name']} إلى {whisper_data['receiver_name']}:\n\n{whisper_data['text']}",
            show_alert=True
        )
    else:
        await callback_query.answer(text=f"❌ هذه الهمسة خاصة بـ {whisper_data['receiver_name']} فقط! دع الفضول جانباً 🤫", show_alert=True)

# ==================== [ 2. نظام الردود التلقائية والمميزة للأعضاء (مع فحص الاشتراك) ] ====================
@bot.on_message(filters.group & (filters.command(["add_reply", "اضف_رد"]) | filters.regex(r"^اضف رد\s")))
async def add_custom_reply(client, message):
    # فحص الاشتراك الإجباري أولاً
    if not await check_subscription(client, message.from_user.id):
        await send_sub_notice(message)
        return

    chat_id = message.chat.id
    if not await is_admin(client, chat_id, message.from_user.id):
        await message.reply_text("❌ هذا الأمر خاص بالمشرفين والمطور فقط!")
        return

    if not message.reply_to_message:
        await message.reply_text("⚠️ يرجى الرد على الرسالة (نص، صورة، ملصق، بصمة) التي تريد جعلها ردًا وتحديد الكلمة المفتاحية!")
        return

    keyword = ""
    if message.text.startswith("اضف رد"):
        keyword = message.text.split("اضف رد", 1)[1].strip()
    else:
        text_parts = message.text.split(maxsplit=2)
        if len(text_parts) >= 2: keyword = text_parts[1].strip()

    if not keyword:
        await message.reply_text("⚠️ الرجاء تحديد الكلمة المفتاحية! مثال: `اضف رد القوانين`")
        return

    reply_to = message.reply_to_message
    reply_data = {}

    if reply_to.text: reply_data = {"type": "text", "content": reply_to.text}
    elif reply_to.photo: reply_data = {"type": "photo", "content": reply_to.photo.file_id, "caption": reply_to.caption}
    elif reply_to.sticker: reply_data = {"type": "sticker", "content": reply_to.sticker.file_id}
    elif reply_to.voice: reply_data = {"type": "voice", "content": reply_to.voice.file_id}
    elif reply_to.animation: reply_data = {"type": "animation", "content": reply_to.animation.file_id}
    else:
        await message.reply_text("❌ نوع الوسائط هذا غير مدعوم.")
        return

    if chat_id not in client.custom_replies: client.custom_replies[chat_id] = {}
    client.custom_replies[chat_id][keyword] = reply_data
    await message.reply_text(f"✅ **تم إضافة الرد المميز بكلمة (`{keyword}`) بنجاح!**")

@bot.on_message(filters.group & filters.text & ~filters.bot)
async def handle_replies(client, message):
    chat_id = message.chat.id
    user_text = message.text.strip()

    # الردود الخاصة بالمشرفين المضافة يدوياً
    if chat_id in client.custom_replies and user_text in client.custom_replies[chat_id]:
        # فحص الاشتراك الإجباري عند الرغبة في رؤية الرد المميز
        if not await check_subscription(client, message.from_user.id):
            await send_sub_notice(message)
            return

        reply = client.custom_replies[chat_id][user_text]
        rt, content = reply["type"], reply["content"]

        if rt == "text":
            keyboard = InlineKeyboardMarkup([[InlineKeyboardButton(f"🛡️ نظام الحماية - قُأّهّـر", callback_data="none_click")]])
            await message.reply_text(content, reply_markup=keyboard)
        elif rt == "photo": await message.reply_photo(photo=content, caption=reply.get("caption") or "")
        elif rt == "sticker": await message.reply_sticker(sticker=content)
        elif rt == "voice": await message.reply_voice(voice=content)
        elif rt == "animation": await message.reply_animation(animation=content)
        return

    # الردود العامة التلقائية للتسلية
    for key, response in local_replies.items():
        if key in user_text:
            # فحص الاشتراك الإجباري للتفاعل مع ردود التسلية
            if not await check_subscription(client, message.from_user.id):
                await send_sub_notice(message)
                return
            await message.reply_text(response)
            return

@bot.on_callback_query(filters.regex("none_click"))
async def none_click_callback(client, callback_query):
    await callback_query.answer(f"هذا الرد مبرمج ومعتمد بواسطة المطور قُأّهّـر @{DEVELOPER_USERNAME} 🔥", show_alert=True)

# ==================== [ 3. نظام التشغيل الصوتي والفيديو في المكالمات (مع فحص الاشتراك) ] ====================
@bot.on_message(filters.group & filters.command(["play", "شغل"]))
async def play_audio(client, message):
    # فحص الاشتراك الإجباري أولاً
    if not await check_subscription(client, message.from_user.id):
        await send_sub_notice(message)
        return

    chat_id = message.chat.id
    if not message.reply_to_message or not message.reply_to_message.audio:
        await message.reply_text("⚠️ **يرجى الرد على ملف صوتي وكتابة الأمر `شغل`!**")
        return

    status_msg = await message.reply_text("⏳ جاري سحب ومعالجة الملف الصوتي للبث...")
    audio_file = await message.reply_to_message.download()
    
    try:
        await pytgcalls.play(chat_id, MediaStream(audio_file, video_flags=MediaStream.VideoFlags.NO_VIDEO))
        playing_state[chat_id] = audio_file
        await status_msg.edit(f"🎶 **تم بدء تشغيل الأغنية بنجاح!**\n👤 بطلب من: {message.from_user.mention}\n👑 **إشراف المطور:** **قُأّهّـر** (@{DEVELOPER_USERNAME})")
    except Exception as e:
        await status_msg.edit(f"❌ **فشل البث.** تأكد من فتح المكالمة الصوتية بالقروب أولاً!\n_الخطأ: {e}_")
        if os.path.exists(audio_file): os.remove(audio_file)

@bot.on_message(filters.group & filters.command(["playvideo", "شغل_فيديو"]))
async def play_video(client, message):
    # فحص الاشتراك الإجباري أولاً
    if not await check_subscription(client, message.from_user.id):
        await send_sub_notice(message)
        return

    chat_id = message.chat.id
    if not message.reply_to_message or not message.reply_to_message.video:
        await message.reply_text("⚠️ **يرجى الرد على مقطع فيديو وكتابة الأمر `شغل_فيديو`!**")
        return

    status_msg = await message.reply_text("⏳ جاري تحميل وبث مقطع الفيديو في الكول...")
    video_file = await message.reply_to_message.download()
    
    try:
        await pytgcalls.play(chat_id, MediaStream(video_file))
        playing_state[chat_id] = video_file
        await status_msg.edit(f"🎬 **تم بدء بث الفيديو بنجاح!**\n👤 بطلب من: {message.from_user.mention}\n👑 **إشراف المطور:** **قُأّهّـر** (@{DEVELOPER_USERNAME})")
    except Exception as e:
        await status_msg.edit(f"❌ **فشل بث الفيديو:** {e}")
        if os.path.exists(video_file): os.remove(video_file)

@bot.on_message(filters.group & filters.command(["stop", "ايقاف", "إيقاف"]))
async def stop_stream(client, message):
    # فحص الاشتراك الإجباري أولاً
    if not await check_subscription(client, message.from_user.id):
        await send_sub_notice(message)
        return

    chat_id = message.chat.id
    try:
        await pytgcalls.leave_call(chat_id)
        await message.reply_text(f"⏹️ **تم إيقاف التشغيل ومغادرة المكالمة بنجاح.**\n👤 **المطور:** **قُأّهّـر** (@{DEVELOPER_USERNAME})")
        if chat_id in playing_state:
            fp = playing_state[chat_id]
            if os.path.exists(fp): os.remove(fp)
            del playing_state[chat_id]
    except Exception as e:
        await message.reply_text("❌ لا توجد ميديا قيد التشغيل حالياً.")

# --- [ بدء التشغيل ] ---
async def start_services():
    await bot.start()
    await assistant.start()
    await pytgcalls.start()
    print("⚡ البوت والمساعد ونظام المكالمات يعملون بنجاح تحت إشراف المطور قُأّهّـر!")

loop = asyncio.get_event_loop()
loop.run_until_complete(start_services())
asyncio.ensure_future(pytgcalls.run())
loop.run_forever()
