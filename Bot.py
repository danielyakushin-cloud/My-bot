import telebot
from groq import Groq

TELEGRAM_TOKEN = "9019011235:AAGg4eNqwI9lGTa3C63CZ-Up8_3c-Hx7R3M"
GROQ_API_KEY = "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"

SYSTEM_PROMPT = (
    "Ты — умный, дружелюбный и внимательный собеседник в Telegram. "
    "Общайся естественно, живо и по-человечески, без канцелярита. "
    "Поддерживай разговор, шути к месту и отвечай на русском языке."
)

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = Groq(api_key=GROQ_API_KEY)
user_histories = {}


@bot.message_handler(commands=["start"])
def handle_start(message):
    user_histories[message.chat.id] = [{"role": "system", "content": SYSTEM_PROMPT}]
    bot.send_message(
        message.chat.id,
        "Привет! Я на связи. О чём поболтаем? "
        "Если захочешь начать разговор с чистого листа, отправь /reset.",
    )


@bot.message_handler(commands=["reset"])
def handle_reset(message):
    user_histories[message.chat.id] = [{"role": "system", "content": SYSTEM_PROMPT}]
    bot.send_message(message.chat.id, "Память очищена! Начинаем новую тему.")


@bot.message_handler(content_types=["text"])
def handle_text(message):
    chat_id = message.chat.id
    try:
        bot.send_chat_action(chat_id, "typing")
        if chat_id not in user_histories:
            user_histories[chat_id] = [{"role": "system", "content": SYSTEM_PROMPT}]
        user_histories[chat_id].append({"role": "user", "content": message.text})
        if len(user_histories[chat_id]) > 21:
            user_histories[chat_id] = [user_histories[chat_id][0]] + user_histories[chat_id][-20:]
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=user_histories[chat_id],
            temperature=0.8,
        )
        reply = completion.choices[0].message.content
        user_histories[chat_id].append({"role": "assistant", "content": reply})
        bot.send_message(chat_id, reply)
    except Exception as e:
        print(f"Ошибка: {e}")
        bot.send_message(chat_id, "Что-то пошло не так. Попробуй написать ещё раз через пару секунд.")


if __name__ == "__main__":
    print("Бот запущен и готов к общению...")
    bot.infinity_polling(skip_pending=True)
  
