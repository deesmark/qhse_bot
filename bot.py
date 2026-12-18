import asyncio
import logging
from os import getenv
from typing import Dict, List, Any

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = getenv("BOT_TOKEN")
ADMIN_ID = int(getenv("ADMIN_ID", "0"))

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
router = Router()

# ==================== КАТЕГОРИИ И КУРСЫ ====================
# Структура: категория -> список курсов (id, название, часы, цена)
# Данные взяты из прайса. Для удобства — только название, часы и стоимость.

CATEGORIES: Dict[str, Dict[str, Any]] = {
    "fire_mcs": {
        "name": "Пожарная безопасность (МЧС / лицензия)",
        "courses": [
            {"id": "pk_mo", "title": "Монтаж, ТО и ремонт средств обеспечения пожарной безопасности зданий", "hours": 80, "price": 6000},
            {"id": "pk1", "title": "Пожарная безопасность объектов", "hours": 80, "price": 6000},
            {"id": "pk2", "title": "Проектирование средств обеспечения пожарной безопасности", "hours": 80, "price": 6000},
            {"id": "pk3", "title": "Монтаж и ТО систем пожаротушения, сигнализации и оповещения", "hours": 80, "price": 6000},
            {"id": "pk4", "title": "Монтаж и ТО систем противодымной вентиляции", "hours": 78, "price": 6000},
            {"id": "pk5", "title": "Монтаж и ТО систем противопожарного водоснабжения", "hours": 78, "price": 6000},
            {"id": "pk6", "title": "Монтаж и ТО фотолюминесцентных эвакуационных систем", "hours": 72, "price": 6000},
            {"id": "pk7", "title": "Выполнение работ по огнезащите", "hours": 72, "price": 6000},
            {"id": "pk9", "title": "Монтаж и ТО первичных средств пожаротушения", "hours": 72, "price": 6000},
            {"id": "pk10", "title": "Устройство, ремонт и очистка печей, каминов и дымоходов", "hours": 72, "price": 6000},
        ]
    },
    "fire_main": {
        "name": "Пожарная безопасность",
        "courses": [
            {"id": "pb_base", "title": "Пожарная безопасность", "hours": 72, "price": 6500},
            {"id": "pb_leaders", "title": "Пожарная безопасность для руководителей и ответственных лиц", "hours": 72, "price": 6500},
            {"id": "pk11", "title": "Руководители подразделений пожарной охраны", "hours": 80, "price": 6500},
            {"id": "pk12", "title": "Профилактика пожаров", "hours": 80, "price": 6500},
            {"id": "pk14", "title": "Специальная подготовка водителей пожарных автомобилей", "hours": 90, "price": 6500},
            {"id": "pk15", "title": "Подготовка водителей-операторов автолестниц и подъёмников", "hours": 72, "price": 6000},
            {"id": "pk16", "title": "Обучение мерам пожарной безопасности (для преподавателей)", "hours": 72, "price": 6000},
            {"id": "pk17", "title": "Методика определения категории зданий по пожарной опасности", "hours": 20, "price": 3500},
        ]
    },
    "ot": {
        "name": "Охрана труда",
        "courses": [
            {"id": "ot1", "title": "Охрана труда для руководителей и специалистов", "hours": 40, "price": 2500},
            {"id": "ot2", "title": "Повышение квалификации специалистов по охране труда", "hours": 72, "price": 2500},
            {"id": "ot3", "title": "Охрана труда при монтаже и ремонте оборудования", "hours": 40, "price": 3000},
            {"id": "ot4", "title": "Охрана труда для работников рабочих профессий", "hours": 20, "price": 2500},
            {"id": "ot5", "title": "Охрана труда при погрузочно-разгрузочных работах", "hours": 24, "price": 2200},
            {"id": "ot9", "title": "Охрана труда в строительстве", "hours": 40, "price": 1500},
            {"id": "ot12", "title": "Охрана труда для руководителей и членов комиссий", "hours": 40, "price": 2500},
            {"id": "ot24", "title": "Система управления охраной труда", "hours": 72, "price": 6000},
        ]
    },
    "height": {
        "name": "Охрана труда на высоте",
        "courses": [
            {"id": "v0", "title": "Безопасные методы работ на высоте (работники)", "hours": 20, "price": 2800},
            {"id": "v1", "title": "Работы на высоте (1 группа)", "hours": 30, "price": 2800},
            {"id": "v2", "title": "Работы на высоте (2 группа)", "hours": 42, "price": 2800},
            {"id": "v3", "title": "Работы на высоте (3 группа)", "hours": 48, "price": 2800},
            {"id": "vpz", "title": "Ежегодная проверка знаний по работам на высоте", "hours": 8, "price": 2500},
        ]
    },
    "first_aid": {
        "name": "Первая помощь",
        "courses": [
            {"id": "opp", "title": "Оказание первой помощи пострадавшим на производстве", "hours": 16, "price": 2500},
            {"id": "opp1", "title": "Оказание первой доврачебной помощи", "hours": 16, "price": 2500},
            {"id": "opp2", "title": "Оказание первой помощи пострадавшим в ДТП", "hours": 24, "price": 2500},
            {"id": "opp4", "title": "Оказание первой помощи в образовательной организации", "hours": 72, "price": 6000},
            {"id": "pk_ipp", "title": "Инструктор массового обучения навыкам оказания первой помощи", "hours": 72, "price": 8000},
        ]
    },
    "eco": {
        "name": "Экологическая безопасность",
        "courses": [
            {"id": "pk_e1", "title": "Экологическая безопасность для руководителей", "hours": 72, "price": 6900},
            {"id": "pk_e2", "title": "Экологическая безопасность для экологических служб", "hours": 200, "price": 8900},
            {"id": "pk_e3", "title": "Экологическая безопасность при обращении с опасными отходами", "hours": 112, "price": 8900},
            {"id": "pk_e4", "title": "Сбор, транспортирование и утилизация отходов I-IV классов", "hours": 112, "price": 8900},
            {"id": "pk_oav", "title": "Охрана атмосферного воздуха", "hours": 72, "price": 6000},
            {"id": "pk_oos", "title": "Охрана окружающей среды и рациональное природопользование", "hours": 72, "price": 6000},
        ]
    },
    "radiation": {
        "name": "Радиационная безопасность",
        "courses": [
            {"id": "pk_rb1", "title": "Радиационная безопасность и радиационный контроль", "hours": 72, "price": 6500},
            {"id": "pk_rb2", "title": "Радиационная безопасность при работах с источниками ионизирующего излучения", "hours": 72, "price": 6500},
            {"id": "pk_rb5", "title": "Радиационная безопасность. Основы дозиметрии", "hours": 72, "price": 6000},
            {"id": "pk_rb6", "title": "Радиационный контроль металлолома", "hours": 16, "price": 4500},
        ]
    },
    "pb": {
        "name": "Промышленная безопасность",
        "courses": [
            {"id": "pk_pb", "title": "Промышленная безопасность (общие требования)", "hours": 72, "price": 6000},
            {"id": "pk_pb_a1", "title": "Общие требования промышленной безопасности", "hours": 72, "price": 5000},
            {"id": "pk_pb_b1", "title": "Промышленная безопасность в химической и нефтегазовой промышленности", "hours": 72, "price": 5000},
        ]
    },
    "electro": {
        "name": "Электробезопасность",
        "courses": [
            {"id": "eb2", "title": "Электробезопасность II группа (до 1000В)", "hours": 72, "price": 5000},
            {"id": "eb3", "title": "Электробезопасность III группа (до 1000В)", "hours": 72, "price": 5000},
            {"id": "eb4", "title": "Электробезопасность IV группа (до 1000В)", "hours": 72, "price": 5000},
            {"id": "eb5", "title": "Электробезопасность III–V группа (выше 1000В)", "hours": 72, "price": 5000},
            {"id": "pk_eb", "title": "Электробезопасность для электролабораторий", "hours": 128, "price": 5000},
        ]
    },
}

# Хранилище заявок
applications: list = []

class ApplicationForm(StatesGroup):
    name = State()
    phone = State()
    company = State()
    course_data = State()


def main_menu() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📚 Каталог курсов", callback_data="categories")
    builder.button(text="📞 Контакты", callback_data="contacts")
    builder.adjust(1)
    return builder.as_markup()


def categories_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for key, cat in CATEGORIES.items():
        builder.button(text=cat["name"], callback_data=f"cat:{key}")
    builder.button(text="⬅️ Назад", callback_data="back_main")
    builder.adjust(1)
    return builder.as_markup()


def courses_in_category_kb(cat_key: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    cat = CATEGORIES[cat_key]
    for course in cat["courses"]:
        short_title = course["title"][:45] + ("…" if len(course["title"]) > 45 else "")
        builder.button(
            text=f"{short_title} — {course['price']} ₽",
            callback_data=f"course:{cat_key}:{course['id']}"
        )
    builder.button(text="⬅️ К категориям", callback_data="categories")
    builder.adjust(1)
    return builder.as_markup()


def course_detail_kb(cat_key: str, course_id: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Записаться", callback_data=f"apply:{cat_key}:{course_id}")
    builder.button(text="⬅️ Назад", callback_data=f"cat:{cat_key}")
    builder.adjust(1)
    return builder.as_markup()


def cancel_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="❌ Отмена", callback_data="cancel")
    return builder.as_markup()


def find_course(cat_key: str, course_id: str) -> dict | None:
    cat = CATEGORIES.get(cat_key)
    if not cat:
        return None
    for c in cat["courses"]:
        if c["id"] == course_id:
            return c
    return None


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "<b>Добро пожаловать!</b>\n\n"
        "Выберите интересующий курс по охране труда, пожарной и промышленной безопасности, "
        "экологии и другим направлениям.",
        reply_markup=main_menu()
    )


@router.callback_query(F.data == "categories")
async def show_categories(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        "<b>Выберите направление:</b>",
        reply_markup=categories_keyboard()
    )


@router.callback_query(F.data.startswith("cat:"))
async def show_category_courses(callback: CallbackQuery):
    await callback.answer()
    cat_key = callback.data.split(":")[1]
    cat = CATEGORIES.get(cat_key)
    if not cat:
        return
    await callback.message.edit_text(
        f"<b>{cat['name']}</b>\n\nВыберите курс:",
        reply_markup=courses_in_category_kb(cat_key)
    )


@router.callback_query(F.data.startswith("course:"))
async def show_course(callback: CallbackQuery):
    await callback.answer()
    _, cat_key, course_id = callback.data.split(":")
    course = find_course(cat_key, course_id)
    if not course:
        return

    text = (
        f"<b>{course['title']}</b>\n\n"
        f"⏱ <b>Количество часов:</b> {course['hours']}\n"
        f"💰 <b>Стоимость:</b> {course['price']} ₽"
    )
    await callback.message.edit_text(text, reply_markup=course_detail_kb(cat_key, course_id))


@router.callback_query(F.data.startswith("apply:"))
async def start_apply(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    _, cat_key, course_id = callback.data.split(":")
    course = find_course(cat_key, course_id)
    if not course:
        return

    await state.update_data(course=course)
    await state.set_state(ApplicationForm.name)
    await callback.message.edit_text(
        f"Запись на курс:\n<b>{course['title']}</b>\n\nВведите ФИО:",
        reply_markup=cancel_kb()
    )


@router.message(ApplicationForm.name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(ApplicationForm.phone)
    await message.answer("Введите номер телефона:", reply_markup=cancel_kb())


@router.message(ApplicationForm.phone)
async def process_phone(message: Message, state: FSMContext):
    await state.update_data(phone=message.text)
    await state.set_state(ApplicationForm.company)
    await message.answer("Название организации (или «-» если частное лицо):", reply_markup=cancel_kb())


@router.message(ApplicationForm.company)
async def process_company(message: Message, state: FSMContext):
    data = await state.get_data()
    course = data["course"]
    company = message.text if message.text != "-" else "Частное лицо"

    applications.append({
        "user_id": message.from_user.id,
        "name": data["name"],
        "phone": data["phone"],
        "company": company,
        "course": course["title"],
        "price": course["price"],
    })

    await message.answer(
        "✅ Заявка принята!\n\n"
        f"Курс: {course['title']}\n"
        f"Часы: {course['hours']}\n"
        f"Стоимость: {course['price']} ₽\n"
        f"ФИО: {data['name']}\n"
        f"Телефон: {data['phone']}\n"
        f"Организация: {company}\n\n"
        "С вами свяжутся для уточнения деталей.",
        reply_markup=main_menu()
    )

    if ADMIN_ID:
        try:
            await bot.send_message(
                ADMIN_ID,
                f"🆕 Новая заявка\n"
                f"Курс: {course['title']} ({course['price']} ₽)\n"
                f"ФИО: {data['name']}\n"
                f"Тел: {data['phone']}\n"
                f"Орг: {company}\n"
                f"От: @{message.from_user.username or 'нет'} ({message.from_user.id})"
            )
        except Exception:
            pass

    await state.clear()


@router.callback_query(F.data == "cancel")
async def cancel(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.clear()
    await callback.message.edit_text("Запись отменена.", reply_markup=main_menu())


@router.callback_query(F.data == "contacts")
async def contacts(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        "<b>Контакты</b>\n\n"
        "Для записи и уточнения информации по курсам "
        "свяжитесь с нами по телефону или через менеджера.",
        reply_markup=main_menu()
    )


@router.callback_query(F.data == "back_main")
async def back_main(callback: CallbackQuery):
    await callback.answer()
    await cmd_start(callback.message)


@router.message(F.text == "/admin")
async def admin(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    if not applications:
        await message.answer("Заявок нет.")
        return
    text = "<b>Последние заявки:</b>\n\n"
    for i, a in enumerate(applications[-15:], 1):
        text += f"{i}. {a['name']} | {a['phone']}\n   {a['course']}\n\n"
    await message.answer(text)


async def main():
    logging.basicConfig(level=logging.INFO)
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
