from aiogram import Router, F
from aiogram.types import Message, LabeledPrice, PreCheckoutQuery
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.enums import ParseMode

from config import PAYMENT_TOKEN
from database import db_topup_balance
from keyboards import main_kb, cancel_kb, profile_kb

# Створюємо роутер
pay_router = Router()

class TopUpState(StatesGroup):
    waiting_for_amount = State()

@pay_router.message(Command("topup"))
@pay_router.message(F.text == "💳 Поповнити баланс")
async def topup_cmd(message: Message, state: FSMContext):
    await message.answer(
        "💸 <b>Введіть суму поповнення (ціле число):</b>\nНаприклад: 100, 200.",
        parse_mode=ParseMode.HTML, reply_markup=cancel_kb
    )
    await state.set_state(TopUpState.waiting_for_amount)


@pay_router.message(F.text == "🔙 Скасувати")
async def cancel_topup_global(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ <b>Скасовано.</b> Повертаємось до меню.", reply_markup=main_kb, parse_mode=ParseMode.HTML)


@pay_router.message(TopUpState.waiting_for_amount)
async def process_amount(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await state.clear()
        await message.answer("⚠️ <b>Помилка!</b> Це не число.", reply_markup=main_kb, parse_mode=ParseMode.HTML)
        return

    amount = int(message.text)
    if amount < 10:
        await message.answer("⚠️ Мінімальна сума — <b>10 грн</b>.", reply_markup=cancel_kb, parse_mode=ParseMode.HTML)
        return

    await message.answer_invoice(
        title=f"Поповнення на {amount} UAH",
        description=f"Поповнення балансу",
        payload=f"topup_{amount}",
        provider_token=PAYMENT_TOKEN,
        currency="UAH",
        prices=[LabeledPrice(label="Поповнення", amount=amount * 100)],
        start_parameter="topup"
    )
    await state.clear()
    await message.answer("🧾 <b>Рахунок сформовано!</b>", reply_markup=main_kb, parse_mode=ParseMode.HTML)


@pay_router.pre_checkout_query()
async def checkout(query: PreCheckoutQuery):
    await query.answer(ok=True)


@pay_router.message(F.successful_payment)
async def got_payment(message: Message):
    amount = message.successful_payment.total_amount // 100
    db_topup_balance(message.from_user.id, amount)
    await message.answer(f"🎉 <b>Оплата успішна!</b> Зараховано: {amount} UAH", reply_markup=profile_kb,
                         parse_mode=ParseMode.HTML)