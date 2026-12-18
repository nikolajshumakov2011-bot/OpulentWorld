import telebot
import random
import json
import time
from telebot import types
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)
MY_USER_ID = 8677093556

FULL_ADMINS = [MY_USER_ID]   # полный доступ: вы; для друга добавите его айди через запятую

MY_CHAT_ID = 8677093556


GAME_ADMINS = []  # сюда айди тех, кому разрешена "админ игра"

STATS_FILE = 'stats.json'

def load_stats():
    try:
        with open(STATS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

STATS = load_stats()

STREAKS = {}

def save_stats():
    with open(STATS_FILE, 'w', encoding='utf-8') as f:
        json.dump(STATS, f, ensure_ascii=False)

def on_correct(user_id):
    key = str(user_id)
    s = STATS.setdefault(key, {'money': 0, 'xp': 0})
    streak = STREAKS.get(key, 0) + 1
    STREAKS[key] = streak
    s['money'] += 1
    if streak == 1:
        text = '✅ Верно! 💲 +1 деньга'
    else:
        s['xp'] += 1
        text = f'✅ Верно! 💲 +1 деньга и 💎 +1 опыт (серия: {streak})'
    STATS[key] = s
    save_stats()
    return text

def on_wrong(user_id):
    STREAKS[str(user_id)] = 0
 
def add_reward(user_id, money=1, xp=1):
    s = STATS.get(str(user_id), {'money': 0, 'xp': 0})
    s['money'] += money
    s['xp'] += xp
    STATS[str(user_id)] = s
    save_stats()
    return s

SESSIONS = {}

def start_session(user_id):
    SESSIONS[user_id] = {'start': time.time(), 'money': 0, 'xp': 0,
                         'correct': 0, 'wrong': 0}

def end_session(user_id):
    sess = SESSIONS.pop(user_id, None)
    if not sess:
        return None
    seconds = int(time.time() - sess['start'])
    return {
        'money': sess['money'],
        'xp': sess['xp'],
        'time': seconds,
        'correct': sess['correct'],
        'wrong': sess['wrong'],
    }

def main_menu(user_id: int):
    s = STATS.get(str(user_id), {'money': 0, 'xp': 0})
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton(
        'OpulentWorld',
        web_app=types.WebAppInfo(url='https://адрес-твоего-приложения.ru')
    ))
    if user_id in GAME_ADMINS or user_id in FULL_ADMINS:
        markup.add(types.KeyboardButton('админ игра ✅'))
    if user_id in FULL_ADMINS:
        markup.add(types.KeyboardButton('⚙️ Админ'))
    return markup
        

def game2_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton('🔴 Хард'), types.KeyboardButton('🟠 Сложно'))
    markup.add(types.KeyboardButton('🟡 Средне'), types.KeyboardButton('🟢 Легко'))
    markup.add(types.KeyboardButton('⬅️ Назад'))
    return markup

def reply(message, text, markup=None, parse_mode=None):
    if markup is None:
        markup = main_menu(message.from_user.id)
    try:
        bot.send_message(message.chat.id, text, reply_markup=markup, parse_mode=parse_mode)
    except Exception as e:
        print(f"Ошибка отправки сообщения: {e}")

@bot.message_handler(commands=['start'])
def send_welcome(message):
    reply(message, "<b>Добро пожаловать в OpulentWorld!</b> 🌍", parse_mode='HTML')


import json, os

import re


PUZZLE_FILE = 'puzzles.json'

def load_puzzles():
    if os.path.exists(PUZZLE_FILE):
        with open(PUZZLE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {'🔴 Хард': [], '🟠 Сложно': [], '🟡 Средне': [], '🟢 Легко': []}


PUZZLES = load_puzzles()
current_puzzle = {}
puzzle_order = {}

add_state = {}
@bot.message_handler(func=lambda m: m.text == '⚙️ Админ')
def admin_panel(message):
    if message.from_user.id != MY_USER_ID:
        reply(message, "⛔ Команда только для админа.")
        return
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton('⚙️ Настройка админ игры'))
    markup.add(types.KeyboardButton('⬅ Назад'))
    reply(message, "Панель админа 👑", markup=markup)

@bot.message_handler(func=lambda m: m.text == '⚙️ Настройка админ игры')
def admin_game_settings(message):
    if message.from_user.id != MY_USER_ID:
        reply(message, "🚫 Команда только для админа.")
        return
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton('➕ Добавить загадку'), types.KeyboardButton('🗑 Удалить загадку'))
    markup.add(types.KeyboardButton('⬅ Назад'))
    reply(message, "Настройки админ игры:", markup=markup)

@bot.message_handler(func=lambda m: m.text == '⬅ Назад')
def back_to_main(message):
    reply(message, "Главное меню:", markup=None)

def start_add_flow(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add(types.KeyboardButton('🔴 Хард'), types.KeyboardButton('🟠 Сложно'))
    markup.add(types.KeyboardButton('🟡 Средне'), types.KeyboardButton('🟢 Легко'))
    add_state[message.from_user.id] = 'level'
    bot.send_message(message.chat.id, "Для какого уровня загадка?", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == '➕ Добавить загадку')
def add_start_button(message):
    if message.from_user.id != MY_USER_ID:
        reply(message, "🚫 Команда только для админа.")
        return
    start_add_flow(message)

@bot.message_handler(commands=['add'])
def add_start(message):
    if message.from_user.id != MY_USER_ID:
        reply(message, "🚫 Команда только для админа.")
        return
    start_add_flow(message)

def add_next(message):
    stage = add_state.get(message.from_user.id)
    print("STAGE:", stage)
    if isinstance(stage, str):
        stage = (stage,)
    if not stage:
        return False
    if stage[0] == 'level':
        add_state[message.from_user.id] = ('photo', message.text)
        bot.send_message(message.chat.id, "Теперь отправь картинку 📷 или видео 🎬")
    elif stage[0] == 'cipher':
        level, media = add_state[message.from_user.id][1], add_state[message.from_user.id][2]
        add_state[message.from_user.id] = ('answer', level, media, message.text)
        bot.send_message(message.chat.id, "А теперь напиши ОТВЕТ (слово, которое должен разгадать игрок):")
    elif stage[0] == 'answer':
            level, media, cipher = add_state[message.from_user.id][1], add_state[message.from_user.id][2], add_state[message.from_user.id][3]
            PUZZLES[level].append({
                'media': media,
                'cipher': cipher,
                'answer': message.text.strip().upper()
            })
            save_puzzles(PUZZLES)
            del add_state[message.from_user.id]
            reply(message, f"📦 Сохранено! В «{level}» теперь {len(PUZZLES[level])} загадок.")
            return True

def send_puzzle(chat_id, user_id):
    level, pos = current_puzzle[user_id]
    
    # Проверяем: есть ли порядок для этого юзера И совпадает ли уровень с тем, для которого он создан
    if user_id not in puzzle_order or puzzle_order[user_id].get('level') != level or len(puzzle_order[user_id].get('order', [])) != len(PUZZLES[level]):
        order = list(range(len(PUZZLES[level])))
        random.shuffle(order)
        # Сохраняем и сам порядок, и номер уровня, чтобы знать, актуален ли он
        puzzle_order[user_id] = {'level': level, 'order': order}
    
    # Берем порядок из словаря
    order = puzzle_order[user_id]['order']
    
    # Защита от выхода за границы (на случай если pos вдруг больше длины списка)
    if pos >= len(order):
        pos = 0  # Или можно сделать полный рестарт уровня, но сброс на 0 безопаснее
        
    idx = order[pos]
    p = PUZZLES[level][idx]
    caption = f"Загадка {pos + 1} из {len(PUZZLES[level])}. Напиши отгадку!"
    
    if p.get('cipher'):
        # 1. Тут теперь жирный курсив
        caption = f"<b><i><blockquote>{p['cipher']}</blockquote></i></b>\n\n{caption}"
    
    if 'media' in p:
        media_type, file_id = p['media']
    else:
        media_type, file_id = 'photo', p['file_id']
    
    if media_type == 'video':
        # 2. Тут добавлен parse_mode
        bot.send_video(chat_id, file_id, caption=caption, parse_mode='HTML')
    else:
        # 3. И тут тоже
        bot.send_photo(chat_id, file_id, caption=caption, parse_mode='HTML')

def check_answer(message):
    level, pos = current_puzzle[message.from_user.id]
    order = puzzle_order[message.from_user.id]['order']
    idx = order[pos]
    p = PUZZLES[level][idx]

    if message.text.strip().upper() == p['answer']:
        bot.send_message(message.chat.id, on_correct(message.from_user.id))
        if message.from_user.id in SESSIONS:
            SESSIONS[message.from_user.id]['money'] += 1
            if STREAKS.get(str(message.from_user.id), 0) > 1:
                SESSIONS[message.from_user.id]['xp'] += 1
            SESSIONS[message.from_user.id]['correct'] += 1
    else:
        on_wrong(message.from_user.id)
        bot.send_message(message.chat.id, "❌ Не то.")
        if message.from_user.id in SESSIONS:
            SESSIONS[message.from_user.id]['wrong'] += 1

    pos += 1
    if pos >= len(order):
        del current_puzzle[message.from_user.id]
        puzzle_order.pop(message.from_user.id, None)
        r = end_session(message.from_user.id)
        if r:
            reply(message,
                  "🎉 Ты прошёл игру!\n\n"
                  f"💰 Деньги: {r['money']}\n"
                  f"💎 Опыт: {r['xp']}\n"
                  f"✅ Правильных: {r['correct']}\n"
                  f"❌ Неправильных: {r['wrong']}\n"
                  f"⏱ Время: {r['time']} сек",
                  markup=game2_menu())
        else:
                reply(message, "🎉 Ты прошёл игру!", markup=game2_menu())
    else:
        current_puzzle[message.from_user.id] = (level, pos)
        send_puzzle(message.chat.id, message.from_user.id)

@bot.message_handler(func=lambda m: m.text == 'OpulentWorld')
def game_menu(message):
    reply(message, "Выберите уровень сложности (меню будет позже):")


@bot.message_handler(func=lambda m: m.text == 'админ игра ✅')
def game2(message):
    if message.from_user.id not in GAME_ADMINS and message.from_user.id not in FULL_ADMINS:
        bot.send_message(message.chat.id, "🔒 Доступ закрыт.")
        return
    reply(message, "админ игра ✅ — выберите уровень:", markup=game2_menu())

@bot.message_handler(func=lambda m: m.text == '🗑 Удалить загадку')
def delete_puzzle_start(message):
    if message.from_user.id not in FULL_ADMINS:
        bot.send_message(message.chat.id, "🔒 Доступ закрыт.")
        return
    add_state[message.from_user.id] = ('delete_level', None)
    bot.send_message(message.chat.id, "Выбери уровень, из которого удалим загадку:", reply_markup=game2_menu())

def in_delete_flow(m):
    s = add_state.get(m.from_user.id)
    return bool(s) and str(s[0]).startswith('delete')

@bot.message_handler(func=in_delete_flow)
def handle_delete_flow(message):
    user_id = message.from_user.id
    stage, data = add_state[user_id]

    if stage == 'delete_level':
        level = message.text
        if level not in PUZZLES or not PUZZLES[level]:
            bot.send_message(message.chat.id, "На этом уровне нет загадок. Выбери другой:")
            return
        text = "Загадки уровня:\n\n"
        for i, puz in enumerate(PUZZLES[level], 1):
            text += f"{i}. {puz.get('cipher', '(без текста)')}\n"
        text += "\nНапиши номер загадки, которую хочешь удалить:"
        bot.send_message(message.chat.id, text)
        add_state[user_id] = ('delete_index', level)

    elif stage == 'delete_index':
        try:
            num = int(message.text.strip())
        except ValueError:
            bot.send_message(message.chat.id, "Пиши только цифрой, например: 1")
            return
        idx = num - 1
        if not (0 <= idx < len(PUZZLES[data])):
            bot.send_message(message.chat.id, "Такого номера нет. Напиши номер из списка.")
            return
        puz = PUZZLES[data][idx]
        bot.send_message(message.chat.id,
            f"Ты выбрал:\n{puz.get('cipher', '(без текста)')}\n\nТочно удалить? Напиши «да» или «нет».")
        add_state[user_id] = ('delete_confirm', (data, idx))

    elif stage == 'delete_confirm':
        if message.text.strip().lower() == 'да':
            PUZZLES[data[0]].pop(data[1])
            save_puzzles()
            bot.send_message(message.chat.id, "✅ Загадка удалена!", reply_markup=game2_menu())
        else:
            bot.send_message(message.chat.id, "❌ Отменено.", reply_markup=game2_menu())
        add_state.pop(user_id, None)


def save_puzzles(data=None):
    if data is None:
        data = PUZZLES
    with open('puzzles.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

@bot.message_handler(func=lambda m: m.text in ('🔴 Хард', '🟠 Сложно', '🟡 Средне', '🟢 Легко'))
def game2_levels(message):
    if add_next(message):
        return
    if add_state.get(message.from_user.id):
        return
    if message.from_user.id not in GAME_ADMINS and message.from_user.id not in FULL_ADMINS:
        bot.send_message(message.chat.id, "🔒 Доступ закрыт.")
        return
    if not PUZZLES.get(message.text):
        bot.send_message(message.chat.id, "Для этого уровня пока нет загадок.")
        return
    current_puzzle[message.from_user.id] = (message.text, 0)
    start_session(message.from_user.id)
    send_puzzle(message.chat.id, message.from_user.id)

@bot.message_handler(func=lambda m: m.text == '⬅️ Назад')
def go_back(message):
    reply(message, "⬅️ Возвращаемся в главное меню:")
    current_puzzle.pop(message.from_user.id, None)
@bot.message_handler(content_types=['photo', 'video'])
def handle_photo(message):
    stage = add_state.get(message.from_user.id)
    if stage and stage[0] == 'photo':
        level = stage[1]
        if message.photo:
            media = ['photo', message.photo[-1].file_id]
        else:
            media = ['video', message.video.file_id]
        add_state[message.from_user.id] = ('cipher', level, media)
        bot.send_message(message.chat.id, "Принято! Теперь напиши зашифрованный текст")
    elif stage:
        add_next(message)
    else:
        bot.send_message(message.chat.id, "Картинки и видео принимаю только при добавлении загадок.")
@bot.message_handler(func=lambda m: True)
def catch_all(message):
    if message.from_user.id not in add_state and message.from_user.id in current_puzzle:
        check_answer(message)
        return
    route_button(message)

def route_button(message):
    if add_next(message):
        return
    if not message.text:
        bot.send_message(message.chat.id, "Пиши текстом 🙂")
        return
    text = message.text
    if text == 'OpulentWorld':
        game_menu(message)
    elif text.startswith('админ игра'):
        if message.from_user.id not in GAME_ADMINS and message.from_user.id not in FULL_ADMINS:
            reply(message, "❌ Доступ закрыт.")
            return
        game2(message)
    elif text in ('🔴 Хард', '🟠 Сложно', '🟡 Средне', '🟢 Легко'):
        game2_levels(message)
    elif 'баланс' in text.lower():
        s = STATS.get(str(message.from_user.id), {'money': 0, 'xp': 0})
        reply(message, f"<b>Твой баланс:</b>\n💰 Деньги: {s['money']}\n💎 Опыт: {s['xp']}", parse_mode='HTML')
    elif text == '⬅ Назад':
        go_back(message)
    else:
        reply(message, "...")


if __name__ == '__main__':
    try:
        print("Проверка настроек...")
        if TOKEN == 'ТВОЙ_ТОКЕН_ЗДЕСЬ':
            print("❌ ОШИБКА: Ты не вставил токен в переменную TOKEN!")
            exit(1)
        if MY_USER_ID == 123456789 or MY_CHAT_ID == 123456789:
            print("❌ ОШИБКА: Ты не заменил ID (MY_USER_ID и MY_CHAT_ID) на свои цифры!")
            exit(1)
        
        print("Бот запускается...")
        bot.polling(none_stop=True)
    except Exception as e:
        print(f"Критическая ошибка при запуске: {e}")

