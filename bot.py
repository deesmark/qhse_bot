import asyncio
import logging
import os
from os import getenv

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = getenv("BOT_TOKEN")
ADMIN_ID = int(getenv("ADMIN_ID", "0"))
WEBHOOK_PATH = "/webhook"
WEBHOOK_URL = getenv("WEBHOOK_URL", "")  # Например: https://qhse-bot.onrender.com/webhook
PORT = int(getenv("PORT", 8080))

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
router = Router()

# ==================== КАТЕГОРИИ И КУРСЫ ====================
CATEGORIES = {
    "mcs": {
        "name": "Обучение для лицензии МЧС",
        "courses": [
            {"id": "pk_mo", "title": "Монтаж, ТО и ремонт средств обеспечения пожарной безопасности зданий и сооружений", "hours": 80, "price": 6000},
            {"id": "pk1", "title": "Пожарная безопасность объектов", "hours": 80, "price": 6000},
            {"id": "pk2", "title": "Проектирование средств обеспечения пожарной безопасности", "hours": 80, "price": 6000},
            {"id": "pk3", "title": "Монтаж систем пожаротушения, сигнализации и оповещения", "hours": 80, "price": 6000},
            {"id": "pk4", "title": "Монтаж систем противодымной вентиляции", "hours": 78, "price": 6000},
            {"id": "pk5", "title": "Монтаж систем противопожарного водоснабжения", "hours": 78, "price": 6000},
            {"id": "pk7", "title": "Выполнение работ по огнезащите", "hours": 72, "price": 6000},
            {"id": "pk9", "title": "Монтаж первичных средств пожаротушения", "hours": 72, "price": 6000},
            {"id": "pk10", "title": "Устройство и ремонт печей, каминов и дымоходов", "hours": 72, "price": 6000},
        ]
    },
    "fire": {
        "name": "Пожарная безопасность",
        "courses": [
            {"id": "pb_base", "title": "Пожарная безопасность", "hours": 72, "price": 6500},
            {"id": "pb_lead", "title": "Пожарная безопасность для руководителей и ответственных лиц", "hours": 72, "price": 6500},
            {"id": "pk11", "title": "Руководители подразделений пожарной охраны", "hours": 80, "price": 6500},
            {"id": "pk12", "title": "Профилактика пожаров", "hours": 80, "price": 6500},
            {"id": "pk14", "title": "Специальная подготовка водителей пожарных автомобилей", "hours": 90, "price": 6500},
            {"id": "pk15", "title": "Подготовка водителей-операторов автолестниц", "hours": 72, "price": 6000},
            {"id": "pk16", "title": "Обучение мерам пожарной безопасности (для преподавателей)", "hours": 72, "price": 6000},
            {"id": "pk17", "title": "Методика определения категории зданий по пожарной опасности", "hours": 20, "price": 3500},
        ]
    },
    "dpk": {
        "name": "Добровольные пожарные дружины",
        "courses": [
            {"id": "pb1", "title": "Подготовка руководителей добровольных пожарных дружин", "hours": 40, "price": 3000},
            {"id": "pb2", "title": "Члены добровольных пожарных команд", "hours": 40, "price": 3000},
            {"id": "pb3", "title": "Члены добровольных пожарных дружин", "hours": 40, "price": 3000},
            {"id": "pb4", "title": "Подготовка руководителей добровольных пожарных команд", "hours": 80, "price": 6500},
        ]
    },
    "go": {
        "name": "Гражданская оборона и защита от ЧС",
        "courses": [
            {"id": "go1", "title": "ГО и защита от ЧС (руководители организаций)", "hours": 36, "price": 6500},
            {"id": "go2", "title": "ГО и защита от ЧС (уполномоченные)", "hours": 72, "price": 6500},
        ]
    },
    "ot": {
        "name": "Охрана труда",
        "courses": [
            {"id": "ot1", "title": "Охрана труда руководителей и специалистов", "hours": 40, "price": 2500},
            {"id": "ot2", "title": "Повышение квалификации специалистов по охране труда", "hours": 72, "price": 2500},
            {"id": "ot3", "title": "Охрана труда при монтаже и ремонте оборудования", "hours": 40, "price": 3000},
            {"id": "ot4", "title": "Охрана труда работников рабочих профессий", "hours": 20, "price": 2500},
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
            {"id": "v1", "title": "Работы на высоте 1 группа", "hours": 30, "price": 2800},
            {"id": "v2", "title": "Работы на высоте 2 группа", "hours": 42, "price": 2800},
            {"id": "v3", "title": "Работы на высоте 3 группа", "hours": 48, "price": 2800},
            {"id": "vpz", "title": "Ежегодная проверка знаний по высоте", "hours": 8, "price": 2500},
        ]
    },
    "first_aid": {
        "name": "Первая помощь",
        "courses": [
            {"id": "opp", "title": "Оказание первой помощи на производстве", "hours": 16, "price": 2500},
            {"id": "opp1", "title": "Оказание первой доврачебной помощи", "hours": 16, "price": 2500},
            {"id": "opp2", "title": "Первая помощь пострадавшим в ДТП", "hours": 24, "price": 2500},
            {"id": "opp4", "title": "Первая помощь в образовательной организации", "hours": 72, "price": 6000},
            {"id": "ipp", "title": "Инструктор по обучению первой помощи", "hours": 72, "price": 8000},
        ]
    },
    "eco": {
        "name": "Экологическая безопасность",
        "courses": [
            {"id": "e1", "title": "Экологическая безопасность руководителей", "hours": 72, "price": 6900},
            {"id": "e2", "title": "Экологическая безопасность экологических служб", "hours": 200, "price": 8900},
            {"id": "e3", "title": "Обращение с опасными отходами", "hours": 112, "price": 8900},
            {"id": "e4", "title": "Сбор и утилизация отходов I-IV класса", "hours": 112, "price": 8900},
            {"id": "oav", "title": "Охрана атмосферного воздуха", "hours": 72, "price": 6000},
        ]
    },
    "radiation": {
        "name": "Радиационная безопасность",
        "courses": [
            {"id": "rb1", "title": "Радиационная безопасность и радиационный контроль", "hours": 72, "price": 6500},
            {"id": "rb2", "title": "Работа с источниками ионизирующего излучения", "hours": 72, "price": 6500},
            {"id": "rb5", "title": "Основы дозиметрии", "hours": 72, "price": 6000},
            {"id": "rb6", "title": "Радиационный контроль металлолома", "hours": 16, "price": 4500},
        ]
    },
    "transport_sec": {
        "name": "Транспортная безопасность",
        "courses": [
            {"id": "otb1", "title": "Ответственный за транспортную безопасность (1 категория)", "hours": 40, "price": 6000},
            {"id": "otb2", "title": "Ответственный за транспортную безопасность (2 категория)", "hours": 20, "price": 6500},
            {"id": "otb3", "title": "Транспортная безопасность (3 категория)", "hours": 80, "price": 8000},
            {"id": "otb5", "title": "Досмотр в целях транспортной безопасности", "hours": 80, "price": 8000},
        ]
    },
    "lift": {
        "name": "Безопасность подъёмных сооружений",
        "courses": [
            {"id": "el", "title": "Ответственный за безопасную эксплуатацию лифтов", "hours": 48, "price": 3500},
            {"id": "ee", "title": "Ответственный за безопасную эксплуатацию эскалаторов", "hours": 40, "price": 3500},
        ]
    },
    "social": {
        "name": "Социальные проекты и антитеррор",
        "courses": [
            {"id": "az", "title": "Антитеррористическая защищённость", "hours": 16, "price": 2800},
            {"id": "azt", "title": "Антитеррористическая защищённость (расширенный)", "hours": 72, "price": 6800},
            {"id": "oaz", "title": "Ответственный за антитеррористическую защищённость", "hours": 72, "price": 6800},
        ]
    },
    "electro": {
        "name": "Электробезопасность",
        "courses": [
            {"id": "eb2", "title": "Электробезопасность II группа (до 1000В)", "hours": 72, "price": 5000},
            {"id": "eb3", "title": "Электробезопасность III группа (до 1000В)", "hours": 72, "price": 5000},
            {"id": "eb4", "title": "Электробезопасность IV группа (до 1000В)", "hours": 72, "price": 5000},
            {"id": "eb5", "title": "Электробезопасность III–V группа (выше 1000В)", "hours": 72, "price": 5000},
        ]
    },
    "pb": {
        "name": "Промышленная безопасность",
        "courses": [
            {"id": "pb_a1", "title": "Общие требования промышленной безопасности", "hours": 72, "price": 5000},
            {"id": "pb_b1", "title": "ПБ в химической и нефтегазовой промышленности", "hours": 72, "price": 5000},
            {"id": "pb_b2", "title": "ПБ в нефтяной и газовой промышленности", "hours": 72, "price": 5000},
            {"id": "pb_b8", "title": "Оборудование, работающее под давлением", "hours": 72, "price": 5000},
            {"id": "pb_b9", "title": "Подъёмные сооружения", "hours": 72, "price": 5000},
            {"id": "pb_b7", "title": "Газораспределение и газопотребление", "hours": 72, "price": 3850},
        ]
    },
    "retraining": {
        "name": "Профессиональная переподготовка",
        "courses": [
            {"id": "pp_ot", "title": "Охрана труда (профессиональная переподготовка)", "hours": 256, "price": 15000},
            {"id": "pp_pb", "title": "Пожарная безопасность (профессиональная переподготовка)", "hours": 256, "price": 15000},
            {"id": "pp_eco", "title": "Экологическая безопасность (профессиональная переподготовка)", "hours": 280, "price": 15000},
            {"id": "pp_tb", "title": "Техносферная безопасность", "hours": 502, "price": 15000},
            {"id": "pp_any", "title": "Профессиональная переподготовка (любое направление по запросу)", "hours": "от 250", "price": "от 15000"},
        ]
    },
    "qualification": {
        "name": "Повышение квалификации",
        "courses": [
            {"id": "pk_ot", "title": "Охрана труда (повышение квалификации)", "hours": 72, "price": 6000},
            {"id": "pk_pb", "title": "Пожарная безопасность (повышение квалификации)", "hours": 72, "price": 6000},
            {"id": "pk_eco", "title": "Экологическая безопасность (повышение квалификации)", "hours": 72, "price": 6000},
            {"id": "pk_any", "title": "Повышение квалификации (любое направление по запросу)", "hours": "от 16", "price": "от 3500"},
        ]
    },
}

applications = []

class ApplicationForm(StatesGroup):
    name = State()
    phone = State()
    company = State()

class QuestionForm(StatesGroup):
    text = State()


def main_menu():
    kb = InlineKeyboardBuilder()
    kb.button(text="📚 Каталог курсов", callback_data="categories")
    kb.button(text="📞 Контакты", callback_data="contacts")
    kb.adjust(1)
    return kb.as_markup()


def categories_kb():
    kb = InlineKeyboardBuilder()
    for key, cat in CATEGORIES.items():
        kb.button(text=f"{cat['name']} ({len(cat['courses'])})", callback_data=f"cat:{key}:0")
    kb.button(text="⬅️ Назад", callback_data="back_main")
    kb.adjust(1)
    return kb.as_markup()


def courses_kb(cat_key: str, page: int = 0, per_page: int = 8):
    cat = CATEGORIES[cat_key]
    courses = cat["courses"]
    start = page * per_page
    end = start + per_page
    page_courses = courses[start:end]

    kb = InlineKeyboardBuilder()
    for c in page_courses:
        short = c["title"][:42] + ("…" if len(c["title"]) > 42 else "")
        kb.button(text=f"{short} — {c['price']}₽", callback_data=f"course:{cat_key}:{c['id']}")

    nav = []
    if page > 0:
        nav.append(("⬅️ Назад", f"cat:{cat_key}:{page-1}"))
    if end < len(courses):
        nav.append(("Вперёд ➡️", f"cat:{cat_key}:{page+1}"))
    for text, data in nav:
        kb.button(text=text, callback_data=data)

    kb.button(text="⬅️ К категориям", callback_data="categories")
    kb.adjust(1)
    return kb.as_markup()


def course_kb(cat_key: str, course_id: str):
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Записаться", callback_data=f"apply:{cat_key}:{course_id}")
    kb.button(text="❓ Вопрос по курсу", callback_data=f"question:{cat_key}:{course_id}")
    kb.button(text="⬅️ Назад", callback_data=f"cat:{cat_key}:0")
    kb.adjust(1)
    return kb.as_markup()


def cancel_kb():
    kb = InlineKeyboardBuilder()
    kb.button(text="❌ Отмена", callback_data="cancel")
    return kb.as_markup()


def find_course(cat_key: str, course_id: str):
    for c in CATEGORIES.get(cat_key, {}).get("courses", []):
        if c["id"] == course_id:
            return c
    return None


async def safe_edit(message, text, reply_markup=None):
    try:
        await message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest as e:
        if "message is not modified" not in str(e):
            raise


@router.message(CommandStart())
async def start(message: Message):
    text = (
        "<b>Добро пожаловать в обучающий центр!</b>\n\n"
        "Мы проводим обучение и повышение квалификации по направлениям:\n"
        "• Охрана труда и работы на высоте\n"
        "• Пожарная и промышленная безопасность\n"
        "• Экологическая и радиационная безопасность\n"
        "• Электробезопасность\n"
        "• Транспортная безопасность\n"
        "• Первая помощь и ГО/ЧС\n"
        "• Профессиональная переподготовка и повышение квалификации\n"
        "• и другим программам\n\n"
        "Выберите интересующий курс в каталоге, ознакомьтесь с условиями и запишитесь онлайн. "
        "Документы государственного образца, удобный формат обучения."
    )
    await message.answer(text, reply_markup=main_menu())


@router.callback_query(F.data == "categories")
async def show_cats(callback: CallbackQuery):
    await callback.answer()
    await safe_edit(callback.message, "<b>Выберите направление обучения:</b>", categories_kb())


@router.callback_query(F.data.startswith("cat:"))
async def show_cat(callback: CallbackQuery):
    await callback.answer()
    parts = callback.data.split(":")
    cat_key = parts[1]
    page = int(parts[2]) if len(parts) > 2 else 0
    cat = CATEGORIES.get(cat_key)
    if not cat:
        return
    await safe_edit(
        callback.message,
        f"<b>{cat['name']}</b>\nСтраница {page + 1}",
        courses_kb(cat_key, page)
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
        f"⏱ Количество часов: {course['hours']}\n"
        f"💰 Стоимость: {course['price']} ₽"
    )
    await safe_edit(callback.message, text, course_kb(cat_key, course_id))


@router.callback_query(F.data.startswith("apply:"))
async def start_apply(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    _, cat_key, course_id = callback.data.split(":")
    course = find_course(cat_key, course_id)
    if not course:
        return
    await state.update_data(course=course)
    await state.set_state(ApplicationForm.name)
    await safe_edit(
        callback.message,
        f"Запись на курс:\n<b>{course['title']}</b>\n\nВведите ваше ФИО:",
        cancel_kb()
    )


@router.callback_query(F.data.startswith("question:"))
async def start_question(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    _, cat_key, course_id = callback.data.split(":")
    course = find_course(cat_key, course_id)
    if not course:
        return
    await state.update_data(course=course)
    await state.set_state(QuestionForm.text)
    await safe_edit(
        callback.message,
        f"Вопрос по курсу:\n<b>{course['title']}</b>\n\nНапишите ваш вопрос:",
        cancel_kb()
    )


@router.message(QuestionForm.text)
async def process_question(message: Message, state: FSMContext):
    data = await state.get_data()
    course = data["course"]
    question = message.text

    await message.answer(
        "✅ Ваш вопрос отправлен. Мы ответим в ближайшее время.",
        reply_markup=main_menu()
    )

    if ADMIN_ID:
        try:
            await bot.send_message(
                ADMIN_ID,
                f"❓ Вопрос по курсу\n"
                f"Курс: {course['title']}\n"
                f"От: {message.from_user.full_name} (@{message.from_user.username or 'нет'}) ID: {message.from_user.id}\n\n"
                f"{question}"
            )
        except Exception:
            pass

    await state.clear()


@router.message(ApplicationForm.name)
async def proc_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(ApplicationForm.phone)
    await message.answer("Введите номер телефона:", reply_markup=cancel_kb())


@router.message(ApplicationForm.phone)
async def proc_phone(message: Message, state: FSMContext):
    await state.update_data(phone=message.text)
    await state.set_state(ApplicationForm.company)
    await message.answer("Название организации (или «-» если частное лицо):", reply_markup=cancel_kb())


@router.message(ApplicationForm.company)
async def proc_company(message: Message, state: FSMContext):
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
        f"Часов: {course['hours']}\n"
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
    await safe_edit(callback.message, "Действие отменено.", main_menu())


@router.callback_query(F.data == "contacts")
async def contacts(callback: CallbackQuery):
    await callback.answer()
    await safe_edit(
        callback.message,
        "<b>Контакты</b>\n\nДля записи и уточнения информации свяжитесь с нами через бота или по телефону менеджера.",
        main_menu()
    )


@router.callback_query(F.data == "back_main")
async def back(callback: CallbackQuery):
    await callback.answer()
    await start(callback.message)


@router.message(F.text == "/admin")
async def admin(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    if not applications:
        await message.answer("Заявок нет.")
        return
    text = "<b>Последние заявки:</b>\n\n"
    for i, a in enumerate(applications[-20:], 1):
        text += f"{i}. {a['name']} | {a['phone']}\n   {a['course']}\n\n"
    await message.answer(text)


async def on_startup(bot: Bot):
    if WEBHOOK_URL:
        await bot.set_webhook(WEBHOOK_URL)
        logging.info(f"Webhook set to {WEBHOOK_URL}")


async def on_shutdown(bot: Bot):
    await bot.delete_webhook()


def main():
    logging.basicConfig(level=logging.INFO)
    dp.include_router(router)
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    app = web.Application()
    webhook_requests_handler = SimpleRequestHandler(
        dispatcher=dp,
        bot=bot,
    )
    webhook_requests_handler.register(app, path=WEBHOOK_PATH)
    setup_application(app, dp, bot=bot)

    web.run_app(app, host="0.0.0.0", port=PORT)


if __name__ == "__main__":
    main()
