import telebot
from telebot import types
import json
import os
from datetime import datetime

TOKEN = "8568097762:AAGRFtV4nN6FFuJQT2pbMWVRlq-R8k3__sA"
ADMIN_ID = 7721972705

bot = telebot.TeleBot(TOKEN)

# ========== FILE YARATISH ==========
def create_file(name, default):
    if not os.path.exists(name):
        with open(name, "w") as f:
            json.dump(default, f)

create_file("channels.json", [
    "@fgdjjfjfnbfnf",
    "@dhjdjdbsnsd",
    "@djfjmdmfbdndjdjf",
    "+N7gaYcN4hT0xY2I6"  # maxfiy kanal join link
])
create_file("videos.json", {})
create_file("users.json", {})

# ========== FOYDALANUVCHI SAQLASH ==========
def save_user(user_id):
    users = json.load(open("users.json"))
    today = datetime.now().strftime("%Y-%m-%d")
    if str(user_id) not in users:
        users[str(user_id)] = today
        json.dump(users, open("users.json", "w"))

# ========== STATISTIKA ==========
def get_stats():
    users = json.load(open("users.json"))
    today = datetime.now().strftime("%Y-%m-%d")
    month = datetime.now().strftime("%Y-%m")
    year = datetime.now().strftime("%Y")
    today_count = sum(1 for d in users.values() if d == today)
    month_count = sum(1 for d in users.values() if d.startswith(month))
    year_count = sum(1 for d in users.values() if d.startswith(year))
    return today_count, month_count, year_count

# ========== OBUNA TEKSHIRISH ==========
def check_sub(user_id):
    channels = json.load(open("channels.json"))
    for i, channel in enumerate(channels):
        try:
            member = bot.get_chat_member(channel, user_id)
            # Oxirgi kanal maxfiy bo‘lsa, join request yuborsa yetarli
            if i == len(channels) - 1 and not channel.startswith("@"):
                # maxfiy kanal join request yuborgan foydalanuvchi ham o‘tadi
                return True
            if member.status not in ["member", "administrator", "creator"]:
                return False
        except:
            return False
    return True

def sub_buttons():
    markup = types.InlineKeyboardMarkup()
    channels = json.load(open("channels.json"))
    for channel in channels:
        if channel.startswith("@"):
            link = f"https://t.me/{channel.replace('@','')}"
        else:
            link = f"https://t.me/{channel}"
        markup.add(types.InlineKeyboardButton(f"📢 {channel}", url=link))
    markup.add(types.InlineKeyboardButton("✅ Tekshirish", callback_data="check"))
    return markup

# ========== GLOBAL HOLAT ==========
user_state = {}

# ========== START ==========
@bot.message_handler(commands=['start'])
def start(message):
    save_user(message.from_user.id)

    if message.from_user.id == ADMIN_ID:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add("🎬 Video yuklash")
        markup.add("📊 Statistika")
        markup.add("➕ Kanal qo‘shish", "➖ Kanal o‘chirish")
        markup.add("📋 Kanal ro‘yxati")
        bot.send_message(message.chat.id, "👑 Admin panel", reply_markup=markup)
        return

    if check_sub(message.from_user.id):
        bot.send_message(message.chat.id, "🎬 Video kodini yuboring")
    else:
        bot.send_message(message.chat.id, "❗ Avval kanallarga obuna bo‘ling:", reply_markup=sub_buttons())

# ========== CHECK ==========
@bot.callback_query_handler(func=lambda call: call.data == "check")
def check(call):
    if check_sub(call.from_user.id):
        bot.answer_callback_query(call.id, "✅ Tasdiqlandi")
        bot.send_message(call.message.chat.id, "🎬 Endi video kodini yuboring")
    else:
        bot.answer_callback_query(call.id, "❌ Hali obuna bo‘lmagansiz", show_alert=True)

# ========== VIDEO QABUL ==========
@bot.message_handler(content_types=['video'])
def handle_video(message):
    if message.from_user.id == ADMIN_ID:
        if message.from_user.id in user_state and user_state[message.from_user.id]["mode"] == "waiting_video":
            user_state[message.from_user.id]["mode"] = "waiting_caption"
            user_state[message.from_user.id]["file_id"] = message.video.file_id
            bot.send_message(message.chat.id, "✏️ Endi caption yozing:")

# ========== HAMMA XABAR ==========
@bot.message_handler(func=lambda m: True)
def all_messages(message):
    user_id = message.from_user.id

    # ===== ADMIN =====
    if user_id == ADMIN_ID:

        # VIDEO YUKLASH
        if message.text == "🎬 Video yuklash":
            videos = json.load(open("videos.json"))
            new_code = str(len(videos) + 1)
            user_state[user_id] = {"mode": "waiting_video", "code": new_code}
            bot.send_message(message.chat.id, f"📤 Video yuboring\nKod: {new_code}")
            return

        # STATISTIKA
        if message.text == "📊 Statistika":
            today, month, year = get_stats()
            bot.send_message(message.chat.id,
                f"📊 Statistika\n\n"
                f"📅 Bugun: {today}\n"
                f"🗓 Shu oy: {month}\n"
                f"📆 Shu yil: {year}")
            return

        # KANAL QO‘SHISH
        if message.text == "➕ Kanal qo‘shish":
            user_state[user_id] = {"mode": "add_channel"}
            bot.send_message(message.chat.id, "➕ Kanal username yuboring\nMasalan: @kanal_nomi")
            return

        if user_id in user_state and user_state[user_id]["mode"] == "add_channel":
            channels = json.load(open("channels.json"))
            if message.text not in channels:
                channels.append(message.text)
                json.dump(channels, open("channels.json", "w"))
                bot.send_message(message.chat.id, "✅ Kanal qo‘shildi")
            else:
                bot.send_message(message.chat.id, "⚠️ Bu kanal bor")
            del user_state[user_id]
            return

        # KANAL O‘CHIRISH
        if message.text == "➖ Kanal o‘chirish":
            user_state[user_id] = {"mode": "remove_channel"}
            bot.send_message(message.chat.id, "➖ O‘chirish uchun @kanal_nomi yuboring")
            return

        if user_id in user_state and user_state[user_id]["mode"] == "remove_channel":
            channels = json.load(open("channels.json"))
            if message.text in channels:
                channels.remove(message.text)
                json.dump(channels, open("channels.json", "w"))
                bot.send_message(message.chat.id, "✅ Kanal o‘chirildi")
            else:
                bot.send_message(message.chat.id, "❌ Kanal topilmadi")
            del user_state[user_id]
            return

        # KANAL RO‘YXATI
        if message.text == "📋 Kanal ro‘yxati":
            channels = json.load(open("channels.json"))
            if channels:
                bot.send_message(message.chat.id, "📋 Kanallar:\n" + "\n".join(channels))
            else:
                bot.send_message(message.chat.id, "❌ Kanal yo‘q")
            return

        # CAPTION SAQLASH
        if user_id in user_state and user_state[user_id]["mode"] == "waiting_caption":
            videos = json.load(open("videos.json"))
            code = user_state[user_id]["code"]
            file_id = user_state[user_id]["file_id"]

            videos[code] = {
                "file_id": file_id,
                "caption": message.text
            }

            json.dump(videos, open("videos.json", "w"))
            bot.send_message(message.chat.id, f"✅ Video saqlandi\nKod: {code}")
            del user_state[user_id]
            return

    # ===== USER VIDEO OLISH =====
    if message.text and message.text.isdigit():
        if not check_sub(user_id):
            bot.send_message(message.chat.id, "❗ Avval obuna bo‘ling", reply_markup=sub_buttons())
            return

        videos = json.load(open("videos.json"))

        if message.text in videos:
            bot.send_video(
                message.chat.id,
                videos[message.text]["file_id"],
                caption=videos[message.text]["caption"]
            )
        else:
            bot.send_message(message.chat.id, "❌ Bunday video topilmadi")

bot.infinity_polling()