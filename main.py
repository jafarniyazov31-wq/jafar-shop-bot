
import asyncio
import os
import logging
import sqlite3

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("BOT_TOKEN topilmadi!")

ADMIN_IDS = [8945789723]

logging.basicConfig(level=logging.INFO)

bot = Bot(token=TOKEN)
dp = Dispatcher()

db = sqlite3.connect("vexon.db")

db.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    balance INTEGER DEFAULT 0,
    blocked INTEGER DEFAULT 0,
    first_name TEXT DEFAULT '',
    username TEXT DEFAULT ''
)
""")

# Eski bazaga yangi ustunlarni qo'shish
columns = [
    row[1] for row in db.execute(
        "PRAGMA table_info(users)"
    ).fetchall()
]

if "first_name" not in columns:
    db.execute(
        "ALTER TABLE users ADD COLUMN first_name TEXT DEFAULT ''"
    )

if "username" not in columns:
    db.execute(
        "ALTER TABLE users ADD COLUMN username TEXT DEFAULT ''"
    )

db.commit()

menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="⭐ Stars"),
         KeyboardButton(text="💎 Premium")],
        [KeyboardButton(text="📱 Virtual raqam"),
         KeyboardButton(text="🎮 O‘yin donati")],
        [KeyboardButton(text="👤 Hisobim"),
         KeyboardButton(text="💳 Hisob to‘ldirish")],
        [KeyboardButton(text="👨‍💻 Adminga murojaat")]
    ],
    resize_keyboard=True
)

admin_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📊 Statistika")],
        [KeyboardButton(text="👥 Foydalanuvchilar")],
        [KeyboardButton(text="⬅️ Asosiy menyu")]
    ],
    resize_keyboard=True
)


@dp.message(CommandStart())
async def start(message: Message):
    user = message.from_user
    user_id = user.id

    db.execute("""
        INSERT INTO users (
            user_id, first_name, username
        )
        VALUES (?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            first_name = excluded.first_name,
            username = excluded.username
    """, (
        user_id,
        user.first_name or "",
        user.username or ""
    ))
    db.commit()

    blocked = db.execute(
        "SELECT blocked FROM users WHERE user_id=?",
        (user_id,)
    ).fetchone()[0]

    if blocked:
        return

    await message.answer(
        "⚡ VEXON STORE\n\n"
        "Xush kelibsiz! Kerakli xizmatni tanlang:",
        reply_markup=menu
    )


@dp.message(F.text == "👤 Hisobim")
async def account(message: Message):
    user_id = message.from_user.id

    row = db.execute(
        "SELECT balance FROM users WHERE user_id=?",
        (user_id,)
    ).fetchone()

    balance = row[0] if row else 0

    await message.answer(
        f"👤 Hisobingiz\n\n💰 Balans: {balance:,} so‘m"
    )


@dp.message(F.text == "💳 Hisob to‘ldirish")
async def deposit(message: Message):
    await message.answer(
        "💳 Hisob to‘ldirish\n\n"
        "To‘lovni amalga oshirish uchun adminga murojaat qiling."
    )


@dp.message(F.text == "👨‍💻 Adminga murojaat")
async def support(message: Message):
    await message.answer(
        "👨‍💻 Admin bilan bog‘lanish:\n"
        "👉 https://t.me/niiyazovv"
    )


@dp.message(F.text == "⭐ Stars")
async def stars(message: Message):
    await message.answer("⭐ Telegram Stars — tez orada!")


@dp.message(F.text == "💎 Premium")
async def premium(message: Message):
    await message.answer("💎 Telegram Premium — tez orada!")


@dp.message(F.text == "📱 Virtual raqam")
async def numbers(message: Message):
    await message.answer("📱 Virtual raqamlar — tez orada!")


@dp.message(F.text == "🎮 O‘yin donati")
async def games(message: Message):
    await message.answer("🎮 O‘yin donatlari — tez orada!")


@dp.message(Command("admin"))
async def admin(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    await message.answer(
        "👑 VEXON STORE ADMIN PANEL",
        reply_markup=admin_menu
    )


@dp.message(F.text == "📊 Statistika")
async def statistics(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    users = db.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    await message.answer(
        f"📊 STATISTIKA\n\n"
        f"👥 Jami foydalanuvchilar: {users}"
    )


@dp.message(F.text == "👥 Foydalanuvchilar")
async def users(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    rows = db.execute("""
        SELECT user_id, first_name, username, balance
        FROM users
        ORDER BY user_id DESC
        LIMIT 20
    """).fetchall()

    if not rows:
        await message.answer("Hozircha foydalanuvchilar yo‘q.")
        return

    result = "👥 OXIRGI FOYDALANUVCHILAR\n\n"

    for user_id, first_name, username, balance in rows:
        name = first_name or "Noma'lum"
        user_name = f"@{username}" if username else "Username yo‘q"

        result += (
            f"👤 Ism: {name}\n"
            f"📱 Username: {user_name}\n"
            f"🆔 ID: {user_id}\n"
            f"💰 Balans: {balance:,} so‘m\n"
            f"━━━━━━━━━━━━━━\n"
        )

    await message.answer(result)


@dp.message(F.text == "⬅️ Asosiy menyu")
async def back(message: Message):
    await message.answer(
        "⚡ VEXON STORE",
        reply_markup=menu
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
