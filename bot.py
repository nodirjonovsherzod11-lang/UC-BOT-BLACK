import asyncio
import logging

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

from config import *
from keyboards import *
from states import BuyUC

logging.basicConfig(level=logging.INFO)

bot = Bot(BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


@dp.message(CommandStart())
async def start(message: types.Message, state: FSMContext):
    await state.clear()

    text = f"""
👋 Assalomu alaykum!

💵 ISHONCHLI VA TEZKOR 🔝

PUBG Mobile UC xizmatiga xush kelibsiz.

💳 Karta:
{CARD_NUMBER}

👤 Karta egasi:
{CARD_HOLDER}

☎️ Bog'lanish:
{PHONE}

👇 Kerakli bo'limni tanlang.
"""

    await message.answer(
        text,
        reply_markup=main_menu()
    )


@dp.callback_query(F.data == "buy")
async def buy(callback: types.CallbackQuery, state: FSMContext):

    await state.set_state(BuyUC.choose_uc)

    await callback.message.edit_text(
        "💎 Kerakli UC paketini tanlang.",
        reply_markup=uc_menu()
    )


@dp.callback_query(F.data == "prices")
async def prices(callback: types.CallbackQuery):

    txt = "💵 UC Narxlari\n\n"

    for uc, price in UC_PACKAGES.items():
        txt += f"• {uc} UC — {price}\n"

    txt += "\n⭕ Cheksiz UC berilmaydi."

    await callback.message.edit_text(
        txt,
        reply_markup=main_menu()
    )


@dp.callback_query(F.data == "admin")
async def admin(callback: types.CallbackQuery):

    await callback.message.answer(
        f"☎️ Admin bilan bog'lanish:\n{PHONE}"
    )




@dp.callback_query(F.data == "back")
async def back(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()

    await callback.message.edit_text(
        "Asosiy menyu",
        reply_markup=main_menu()
    )


@dp.callback_query(F.data.startswith("uc_"))
async def select_uc(callback: types.CallbackQuery, state: FSMContext):

    uc = callback.data.split("_")[1]

    await state.update_data(
        uc=uc,
        price=UC_PACKAGES[uc]
    )

    await state.set_state(BuyUC.enter_pubg_id)

    await callback.message.edit_text(
        f"🎮 Siz tanladingiz: {uc} UC\n"
        f"💰 Narxi: {UC_PACKAGES[uc]}\n\n"
        "📥 PUBG ID raqamingizni yuboring."
    )
    
    


@dp.message(BuyUC.enter_pubg_id)
async def get_pubg_id(message: types.Message, state: FSMContext):

    await state.update_data(pubg_id=message.text)

    data = await state.get_data()

    await state.set_state(BuyUC.send_receipt)

    await message.answer(
        f"""
💳 To'lov ma'lumotlari

Karta:
{CARD_NUMBER}

Egasi:
{CARD_HOLDER}

💎 UC: {data['uc']}
💰 Narxi: {data['price']}

⭕ To'lovni qilgach chekni RASM sifatida yuboring.
"""
    )


@dp.message(BuyUC.send_receipt, F.photo)
async def receipt(message: types.Message, state: FSMContext):

    data = await state.get_data()

    caption = f"""
🆕 Yangi buyurtma

👤 @{message.from_user.username}

🆔 Telegram ID:
{message.from_user.id}

🎮 PUBG ID:
{data['pubg_id']}

💎 UC:
{data['uc']}

💰 Narxi:
{data['price']}
"""

    await bot.send_photo(
        ADMIN_ID,
        photo=message.photo[-1].file_id,
        caption=caption,
        reply_markup=admin_buttons(
            message.from_user.id,
            data["pubg_id"],
            data["uc"]
        )
    )

@dp.callback_query(F.data.startswith("ok:"))
async def admin_ok(callback: types.CallbackQuery):

    _, user_id, pubg_id, uc = callback.data.split(":")


    await callback.message.edit_caption(
        caption=callback.message.caption + "\n\n✅ TASDIQLANDI"
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())