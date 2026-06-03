import telebot
import random
import time
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# التوكن الخاص بك
API_TOKEN = '8663088555:AAF4uz4uzj_q6486Y8COuPJ0Jv8CxrvJtGE'
bot = telebot.TeleBot(API_TOKEN)

# تمت إضافة الآيدي الجديد للقائمة ليصبح المطور الثاني
ADMIN_IDS = [7914249601, 8707748581]

# قواعد البيانات المؤقتة
bot_users = set()       # لحفظ الأعداد الكلية للأعضاء
user_channels = {}     # لحفظ قناة السحب لكل مستخدم
contests = {}          # لحفظ بيانات السحوبات الشغالة
force_channel = None   # لحفظ معرف قناة الاشتراك الإجباري (مثال: @my_channel)

# دالة لفحص الاشتراك الإجباري
def is_subscribed(user_id):
    if not force_channel:
        return True
    try:
        member = bot.get_chat_member(force_channel, user_id)
        if member.status in ['member', 'administrator', 'creator']:
            return True
        return False
    except:
        # إذا حدث خطأ أو لم يجد البوت القناة يعتبره غير مشترك للحماية
        return False

@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    bot_users.add(user_id) # حفظ العضو في القائمة لحساب الإحصائيات
    
    # فحص الاشتراك الإجباري للمستخدمين العاديين
    if user_id not in ADMIN_IDS and not is_subscribed(user_id):
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("📢 اشترك في القناة أولاً", url=f"https://t.me/{force_channel.replace('@','')}"))
        markup.add(InlineKeyboardButton("🔄 تحقق من الاشتراك", callback_data="check_subscription"))
        bot.send_message(message.chat.id, f"⚠️ عذراً عزيزي، يجب عليك الاشتراك في قناة البوت أولاً لتتمكن من استخدامه!\n\nاشترك ثم اضغط على زر التحقق.", reply_markup=markup)
        return

    welcome_text = (
        f"🙋‍♂️ أهلاً بك في روليت الديره\n\n"
        f"استمتع بالسحوبات والمكافآت، وابدأ الآن بالاختيار من القائمة أدناه. 👇"
    )
    markup = InlineKeyboardMarkup(row_width=2)
    
    btn1 = InlineKeyboardButton("🎲 الروليت السريع", callback_data="dev_mode")
    btn2 = InlineKeyboardButton("🔄 انشاء روليت", callback_data="start_contest_creation")
    btn3 = InlineKeyboardButton("سحوباتي", callback_data="dev_mode")
    btn4 = InlineKeyboardButton("📁 سجل القناة", callback_data="dev_mode")
    btn5 = InlineKeyboardButton("📊 الإحصائيات", callback_data="dev_mode")
    btn6 = InlineKeyboardButton("💸 التبرع ❤️‍🔥", callback_data="dev_mode")
    btn7 = InlineKeyboardButton("🔒 الخصوصية 🔐", callback_data="dev_mode")
    btn8 = InlineKeyboardButton("📜 الشروط والأحكام", callback_data="dev_mode")
    btn9 = InlineKeyboardButton("🔔 ذكرني إذا فزت", callback_data="dev_mode")
    btn10 = InlineKeyboardButton("🛠 الدعم الفني 🔧", callback_data="dev_mode")
    
    btn_ads = InlineKeyboardButton("⚡ تمويل أعضاء وخدمات تليجرام بسرعة وأمان ⚡", callback_data="dev_mode")
    btn_open = InlineKeyboardButton("↗️ فتح البوت", callback_data="dev_mode")
    
    markup.add(btn1, btn2)
    markup.add(btn3, btn4)
    markup.add(btn5, btn6)
    markup.add(btn7, btn8)
    markup.add(btn9, btn10)
    markup.add(btn_ads)
    markup.add(btn_open)
    
    bot.send_message(message.chat.id, welcome_text, reply_markup=markup)

# أمر لوحة تحكم المطور والمسؤول
@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.from_user.id not in ADMIN_IDS:
        bot.send_message(message.chat.id, "⚠️ هذا الأمر مخصص للمطورين فقط.")
        return
        
    total_members = len(bot_users)
    current_f_channel = force_channel if force_channel else "غير محددة"
    
    admin_text = (
        f"👑 **لوحة تحكم المطور (روليت الديره)** 👑\n\n"
        f"📊 عدد أعضاء البوت الحاليين: `{total_members}` عضو\n"
        f"📢 قناة الاشتراك الإجباري الحالية: `{current_f_channel}`"
    )
    
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("📢 تعيين / تغيير الاشتراك الإجباري", callback_data="set_force_channel"))
    markup.add(InlineKeyboardButton("❌ إيقاف الاشتراك الإجباري", callback_data="disable_force_channel"))
    
    bot.send_message(message.chat.id, admin_text, reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: True)
def callback_listener(call):
    chat_id = call.message.chat.id
    user_id = call.from_user.id
    first_name = call.from_user.first_name

    if call.data == "dev_mode":
        bot.answer_callback_query(call.id, "⚠️ هذه الميزة قيد التطوير حالياً...", show_alert=True)
        return

    # زر التحقق من الاشتراك الإجباري
    if call.data == "check_subscription":
        if is_subscribed(user_id):
            bot.delete_message(chat_id, call.message.message_id)
            send_welcome(call.message)
        else:
            bot.answer_callback_query(call.id, "❌ ما زلت غير مشترك بالقناة، يرجى الاشتراك أولاً!", show_alert=True)
        return

    # خيارات لوحة المطور
    if call.data == "set_force_channel":
        if user_id not in ADMIN_IDS: return
        msg = bot.send_message(chat_id, "✍️ أرسل الآن معرف القناة التي تريد جعلها اشتراك إجباري مع الـ @\n(مثال: @my_channel):")
        bot.register_next_step_handler(msg, save_force_channel)
        bot.answer_callback_query(call.id)
        return
        
    elif call.data == "disable_force_channel":
        if user_id not in ADMIN_IDS: return
        global force_channel
        force_channel = None
        bot.send_message(chat_id, "✅ تم إلغاء ميزة الاشتراك الإجباري بنجاح.")
        bot.answer_callback_query(call.id)
        return

    # إنشاء الروليت وقنوات السحب
    if call.data == "start_contest_creation":
        setup_text = (
            "🔄 يرجى اختيار القناة أو المجموعة التي تريد إنشاء السحب فيها 🎯\n\n"
            "تأكد أولاً من التالي: 👇\n"
            "1️⃣ أن تكون مشرفاً في القناة أو المجموعة.\n"
            "2️⃣ أن يكون البوت مضافاً كمشرف أيضاً."
        )
        markup = InlineKeyboardMarkup(row_width=2)
        btn_channel = InlineKeyboardButton("🔗 تسجيل القناة 🎤", callback_data="request_channel_username")
        btn_group = InlineKeyboardButton("🔗 تسجيل جروب 👥", callback_data="dev_mode")
        btn_back = InlineKeyboardButton("🔙 رجوع", callback_data="go_to_start")
        markup.add(btn_channel, btn_group)
        markup.add(btn_back)
        bot.edit_message_text(setup_text, chat_id, call.message.message_id, reply_markup=markup)
        bot.answer_callback_query(call.id)

    elif call.data == "request_channel_username":
        msg = bot.send_message(chat_id, "📢 أرسل الآن مُعرف (يوزر) قناتك مع علامة @ (مثال: @my_channel):")
        bot.register_next_step_handler(msg, verify_and_save_channel)
        bot.answer_callback_query(call.id)

    elif call.data.startswith("join_"):
        contest_id = call.data.split("_")[1]
        if contest_id not in contests:
            bot.answer_callback_query(call.id, "⚠️ انتهى السحب أو تم حذفه.", show_alert=True)
            return
            
        if str(user_id) in contests[contest_id]['users']:
            bot.answer_callback_query(call.id, "⚠️ غالي، أنت مشترك بالسحب بالفعل!", show_alert=True)
        else:
            contests[contest_id]['users'][str(user_id)] = first_name
            count = len(contests[contest_id]['users'])
            bot.answer_callback_query(call.id, "✅ تم تسجيلك بنجاح في الروليت! حظاً موفقاً 🎉", show_alert=True)
            
            title = contests[contest_id]['title']
            channel = contests[contest_id]['channel']
            
            updated_text = f"📣 [{channel}](https://t.me/{channel.replace('@','')})\n\n{title}"
            
            markup = InlineKeyboardMarkup()
            markup.add(InlineKeyboardButton(f"المشاركة في السحب [{count}]", callback_data=f"join_{contest_id}"))
            markup.add(InlineKeyboardButton("↗️ مشاركة السحب", callback_data="dev_mode"), InlineKeyboardButton("🔄 إعادة النشر 🆕", callback_data="dev_mode"))
            markup.add(InlineKeyboardButton("ابدأ السحب", callback_data=f"pick_{contest_id}"), InlineKeyboardButton("أوقف المشاركة", callback_data=f"stop_{contest_id}"))
            
            try:
                bot.edit_message_text(updated_text, call.message.chat.id, call.message.message_id, reply_markup=markup, parse_mode="Markdown", disable_web_page_preview=True)
            except:
                pass

    elif call.data.startswith("pick_"):
        contest_id = call.data.split("_")[1]
        if call.from_user.id != contests[contest_id]['creator']:
            bot.answer_callback_query(call.id, "⚠️ هذا الزر مخصص فقط للمسؤول الذي أنشأ السحب!", show_alert=True)
            return
            
        if len(contests[contest_id]['users']) == 0:
            bot.answer_callback_query(call.id, "⚠️ لا يوجد مشتركين في السحب لتبدأ العجلة!", show_alert=True)
            return
            
        all_users = list(contests[contest_id]['users'].items())
        winner_id, winner_name = random.choice(all_users)
        
        winner_text = (
            f"🎉 روليت الديره - إعلان الفائز 🎉\n\n"
            f"📝 السحب على: {contests[contest_id]['title']}\n"
            f"👑 الفائز المحظوظ: [{winner_name}](tg://user?id={winner_id})\n\n"
            f"ألف مبروك للفائز وحظ أوفر للبقية! 🎰"
        )
        bot.send_message(call.message.chat.id, winner_text, parse_mode="Markdown")
        bot.answer_callback_query(call.id)

    elif call.data.startswith("stop_"):
        contest_id = call.data.split("_")[1]
        if call.from_user.id != contests[contest_id]['creator']:
            bot.answer_callback_query(call.id, "⚠️ للمسؤول فقط!", show_alert=True)
            return
        bot.answer_callback_query(call.id, "🛑 تم إيقاف المشاركة في هذا السحب.", show_alert=True)

    elif call.data == "go_to_start":
        bot.delete_message(chat_id, call.message.message_id)
        send_welcome(call.message)
        bot.answer_callback_query(call.id)

# حفظ قناة الاشتراك الإجباري بواسطة الادمن
def save_force_channel(message):
    global force_channel
    text = message.text.strip()
    if text.startswith("@"):
        force_channel = text
        bot.send_message(message.chat.id, f"✅ تم تفعيل الاشتراك الإجباري بنجاح على القناة: {force_channel}\nتأكد أن البوت مشرف فيها ليتمكن من فحص المشتركين.")
    else:
        bot.send_message(message.chat.id, "❌ خطأ بالمعرف، يجب كتابة المعرف مع الـ @.")

def verify_and_save_channel(message):
    chat_id = message.chat.id
    channel_username = message.text.strip()
    
    if not channel_username.startswith("@"):
        bot.send_message(chat_id, "❌ خطأ! يجب أن يبدأ المعرف بـ @. أعد المحاولة من زر انشاء روليت.")
        return

    try:
        member_status = bot.get_chat_member(channel_username, bot.get_me().id)
        if member_status.status in ['administrator', 'creator']:
            user_channels[chat_id] = channel_username
            msg = bot.send_message(chat_id, f"✅ تم التحقق! البوت مشرف في القناة {channel_username}.\n\n✍️ الآن أرسل اسم أو عنوان السحب (الجائزة):")
            bot.register_next_step_handler(msg, ask_for_winners_count)
        else:
            bot.send_message(chat_id, f"⚠️ البوت موجود بالقناة ولكنه ليس مشرفاً. يرجى ترفيعه كمشرف ثم أعد المحاولة.")
    except Exception as e:
        bot.send_message(chat_id, f"❌ لم يتم العثور على القناة أو أن البوت غير مضاف فيها كمسؤول. تأكد من إضافة البوت كمشرف أولاً!")

def ask_for_winners_count(message):
    chat_id = message.chat.id
    title = message.text
    msg = bot.send_message(chat_id, "🔢 كم عدد الأشخاص الذين سيفوزون؟ (أرسل رقم فقط، مثال: 1):")
    bot.register_next_step_handler(msg, lambda m: post_directly_to_channel(m, title))

def post_directly_to_channel(message, title):
    chat_id = message.chat.id
    channel = user_channels.get(chat_id)
    contest_id = str(int(time.time()))
    
    contests[contest_id] = {
        'title': title,
        'creator': message.from_user.id,
        'channel': channel,
        'users': {}
    }
    
    post_text = f"📣 [{channel}](https://t.me/{channel.replace('@','')})\n\n{title}"
    
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("المشاركة في السحب [0]", callback_data=f"join_{contest_id}"))
    markup.add(InlineKeyboardButton("↗️ مشاركة السحب", callback_data="dev_mode"), InlineKeyboardButton("🔄 إعادة النشر 🆕", callback_data="dev_mode"))
    markup.add(InlineKeyboardButton("ابدأ السحب", callback_data=f"pick_{contest_id}"), InlineKeyboardButton("أوقف المشاركة", callback_data=f"stop_{contest_id}"))
    
    try:
        bot.send_message(channel, post_text, reply_markup=markup, parse_mode="Markdown", disable_web_page_preview=True)
        bot.send_message(chat_id, f"🚀 تم نشر السحب بنجاح ومباشرة داخل قناتك {channel}!")
    except Exception as e:
        bot.send_message(chat_id, f"❌ واجهت مشكلة أثناء النشر التلقائي بالقناة. تأكد من صلاحيات البوت.")

bot.infinity_polling()
