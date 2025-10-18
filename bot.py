from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
    CallbackQueryHandler,
)
from dotenv import load_dotenv
import random
import os
import json  # Импортируем модуль json

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

if BOT_TOKEN is None:
    print("Ошибка: BOT_TOKEN не найден в .env файле!")
    exit()
elif not isinstance(BOT_TOKEN, str):
    print("Ошибка: BOT_TOKEN имеет неверный тип данных. Должна быть строка.")
    exit()
elif not BOT_TOKEN:  # Проверка на пустую строку
    print("Ошибка: BOT_TOKEN - пустая строка.  Укажите корректный токен.")
    exit()

questions = [
    {
        "question": "Сколько планет в Солнечной системе?",
        "options": ["4", "5", "2", "8"],
        "answer": "8"
    },
    {
        "question": "Сколько воды на Земле?",
        "options": ["20%", "Много", "70%", "90%"],
        "answer": "70%"
    }
]

keyboard = [
    [InlineKeyboardButton("Солнечная система", callback_data="sun_system"),
     InlineKeyboardButton("Земля", callback_data="our_earth")],
    [InlineKeyboardButton("Викторина", callback_data="quiz"),
     InlineKeyboardButton("Топ игроков", callback_data="top")]
]
menu = InlineKeyboardMarkup(keyboard)

# Файл для хранения рейтинга
LEADERBOARD_FILE = "leaderboard.json"


# Функция для загрузки рейтинга из файла
def load_leaderboard():
    try:
        with open(LEADERBOARD_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


# Функция для сохранения рейтинга в файл
def save_leaderboard(leaderboard):
    with open(LEADERBOARD_FILE, "w") as f:
        json.dump(leaderboard, f)


leaderboard = load_leaderboard()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет, приятно познакомиться! Я твой бот-помощник по космосу!",
                                    reply_markup=menu)


async def help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "Вот что я умею:\n"
        "/start - поздороваться\n"
        "/help - показать это сообщение\n"
        "/menu - открыть главное меню\n"
        "Скоро будет больше команд!"
    )
    await update.message.reply_text(text, reply_markup=menu)


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text.lower()

    if "привет" in user_text:
        await update.message.reply_text("Привет, рад тебя видеть здесь!", reply_markup=menu)
    else:
        await update.message.reply_text(update.message.text, reply_markup=menu)  # Отправляем исходный текст


async def send_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = random.choice(questions)
    context.user_data["correct_answer"] = q["answer"]

    buttons = [
        InlineKeyboardButton(opt, callback_data=f"answer_{opt}")
        for opt in q["options"]
    ]
    markup = InlineKeyboardMarkup.from_column(buttons)

    if update.message:  # Если команда /menu
        await update.message.reply_text(q["question"], reply_markup=markup)
    else:  # Если callback запрос
        query = update.callback_query
        await query.edit_message_text(q["question"], reply_markup=markup)


async def check_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    selected = data.replace("answer_", "")
    correct = context.user_data.get("correct_answer")
    user_id = str(query.from_user.id) # Получаем ID пользователя, который ответил. Важно приводить к строке!
    username = query.from_user.username or query.from_user.first_name # Получаем username или имя

    if selected == correct:
        await query.edit_message_text("Верно!", reply_markup=menu)
        # Увеличиваем счетчик в рейтинге
        if user_id in leaderboard:
            leaderboard[user_id]["score"] += 1
        else:
            leaderboard[user_id] = {"username": username, "score": 1}
        save_leaderboard(leaderboard) # Сохраняем рейтинг
    else:
        await query.edit_message_text(f"Неверно. Правильный ответ: {correct}", reply_markup=menu)


async def show_leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not leaderboard:
        await update.message.reply_text("Рейтинг пока пуст.", reply_markup=menu)
        return

    # Сортируем рейтинг по убыванию очков
    sorted_leaderboard = sorted(leaderboard.items(), key=lambda item: item[1]["score"], reverse=True)

    leaderboard_text = "🏆 **Топ игроков:** 🏆\n"
    for i, (user_id, data) in enumerate(sorted_leaderboard):
        leaderboard_text += f"{i + 1}. {data['username']} - {data['score']} очков\n"

    await update.message.reply_text(leaderboard_text, parse_mode="Markdown", reply_markup=menu)


async def menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Выбери, что хочешь сделать:",
        reply_markup=menu
    )


async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "sun_system":
        text = """Солнечная система: Наш космический дом
Солнечная система – это наша звездная окрестность, огромный космический комплекс, где главную роль играет Солнце, массивная звезда, удерживающая вокруг себя все объекты гравитацией.

Ключевые игроки:
•  Солнце: Центр системы и тепла.
•  Планеты: Восемь крупных небесных тел, вращающихся вокруг Солнца по эллиптическим орбитам:
    •  Внутренние (земной группы): Меркурий, Венера, Земля, Марс – каменистые планеты.
    •  Внешние (газовые гиганты): Юпитер, Сатурн, Уран, Нептун – огромные планеты, состоящие в основном из газов.
•  Карликовые планеты: Плутон, Церера, Эрида и др. – меньшие по размеру, чем планеты.
•  Спутники: Естественные небесные тела, вращающиеся вокруг планет (например, Луна – спутник Земли).
•  Астероиды: Каменистые объекты, в основном находящиеся в поясе астероидов между Марсом и Юпитером.
•  Кометы: Ледяные объекты, которые при приближении к Солнцу образуют "хвост" из газа и пыли.
•  Метеороиды: Небольшие космические объекты, которые, попадая в атмосферу Земли, сгорают, образуя метеоры ("падающие звезды").

Интересные факты:
•  Юпитер – самая большая планета, настолько массивная, что могла бы вместить все остальные планеты Солнечной системы.
•  Сатурн известен своими красивыми кольцами, состоящими из льда, пыли и камней.
•  Земля – единственная известная планета, на которой существует жизнь.

Солнечная система продолжает удивлять ученых своими загадками и разнообразием. Изучение космоса – это захватывающее путешествие, которое помогает нам лучше понять свое место во Вселенной."""
        await query.edit_message_text(text, reply_markup=menu)

    elif data == "our_earth":
        text = """Уникальная планета жизни

Земля – третья планета от Солнца и наш родной дом, единственная известная планета во Вселенной, на которой существует жизнь. Это каменистая планета, обладающая уникальными особенностями, делающими её пригодной для существования и развития живых организмов.

Ключевые характеристики:

•  Атмосфера: Земля окружена атмосферой, состоящей в основном из азота и кислорода. Она защищает нас от вредного солнечного излучения и регулирует температуру поверхности.
•  Вода: Около 71% поверхности Земли покрыто водой. Вода является важным условием для существования жизни и играет ключевую роль в климате.
•  Температура: Умеренная температура на Земле, обусловленная расстоянием от Солнца и наличием атмосферы, позволяет воде существовать в жидком состоянии.
•  Магнитное поле: Земля обладает магнитным полем, которое защищает нас от солнечного ветра – потока заряженных частиц от Солнца.
•  Луна: Единственный естественный спутник Земли, оказывающий влияние на приливы и отливы.

Уникальность Земли:

•  Жизнь: Земля – единственное место, где мы пока обнаружили жизнь. Она поражает своим разнообразием: от микроорганизмов до огромных растений и животных.
•  Тектоника плит: Движение тектонических плит формирует рельеф Земли, создает горы, вулканы и океанические впадины. Этот процесс также влияет на климат и эволюцию жизни.

Земля – наш ценный дом, который нуждается в нашей заботе и защите. Сохранение её уникальных особенностей и природных ресурсов – залог выживания человечества и сохранения жизни на планете."""
        await query.edit_message_text(text, reply_markup=menu)

    elif data == "quiz":
        await send_quiz(update, context)

    elif data == "top":
        if update.message:  # Если команда отправлена через /menu
            await show_leaderboard(update, context)
        else:
            # Если через CallbackQueryHandler (по нажатию кнопки "Топ игроков")
            await show_leaderboard(update, context)

    elif data.startswith("answer_"):
        await check_answer(update, context)


app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help))
app.add_handler(MessageHandler(filters.TEXT, echo))
app.add_handler(CommandHandler("menu", menu_handler))
app.add_handler(CallbackQueryHandler(handle_buttons))

app.run_polling()
