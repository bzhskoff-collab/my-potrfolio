import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

import aiosqlite
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, field_validator

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("DB_PATH", str(BASE_DIR.parent / "messages.db")))

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

PROJECTS = [
    {
        "title": "Orientirovka info bot",
        "description": (
            "Info-бот, который отвечает на вопросы и присылает актуальные "
            "обновления прямо в Telegram. Быстрый доступ к информации — "
            "без сайтов и лишних переходов."
        ),
        "category": "telegram",
        "tech": ["Python", "Aiogram", "Cloud"],
        "status": "В продакшене",
        "status_class": "border-emerald-400/20 bg-emerald-400/10 text-emerald-300",
        "icon": "bot",
        "icon_style": (
            "border-sky-400/20 bg-gradient-to-br from-sky-500/25 to-cyan-400/10 text-sky-300"
        ),
        "demo": "https://t.me/orientir0vkaa_bot",
        "demo_label": "Демо",
        "demo_external": True,
        "github": "https://github.com/bzhskoff-collab",
    },
    {
        "title": "Этот сайт-портфолио",
        "description": (
            "Тёмный сайт-портфолио на FastAPI и Tailwind CSS: серверные шаблоны, "
            "API для формы обратной связи и хранение заявок в SQLite."
        ),
        "category": "web",
        "tech": ["FastAPI", "Tailwind CSS", "SQLite"],
        "status": "Онлайн",
        "status_class": "border-violet-400/20 bg-violet-400/10 text-violet-300",
        "icon": "globe",
        "icon_style": (
            "border-violet-400/20 bg-gradient-to-br from-violet-500/25 to-indigo-500/10 text-violet-300"
        ),
        "demo": "/",
        "demo_label": "Открыть",
        "demo_external": False,
        "github": "https://github.com/bzhskoff-collab",
    },
    {
        "title": "Будущий AI-проект",
        "description": (
            "Веб-приложение с LLM внутри: умный ассистент, который помогает "
            "с рутиной и генерирует контент. Уже в разработке."
        ),
        "category": "web",
        "tech": ["Python", "LLM", "FastAPI"],
        "status": "В разработке",
        "status_class": "border-amber-400/20 bg-amber-400/10 text-amber-300",
        "icon": "sparkles",
        "icon_style": (
            "border-fuchsia-400/20 bg-gradient-to-br from-fuchsia-500/25 to-violet-500/10 text-fuchsia-300"
        ),
        "demo": "#contact",
        "demo_label": "Обсудить",
        "demo_external": False,
        "github": "https://github.com/bzhskoff-collab",
    },
]

STACK = [
    {
        "name": "Python",
        "note": "основной язык",
        "mark": "Py",
        "tile": "bg-gradient-to-br from-yellow-400/15 to-blue-500/15 text-yellow-200",
    },
    {
        "name": "FastAPI",
        "note": "асинхронный бэкенд",
        "mark": "Fa",
        "tile": "bg-gradient-to-br from-teal-400/20 to-emerald-500/10 text-teal-200",
    },
    {
        "name": "Aiogram",
        "note": "Telegram-боты",
        "mark": "Ai",
        "tile": "bg-gradient-to-br from-sky-400/20 to-cyan-500/10 text-sky-200",
    },
    {
        "name": "SQLite",
        "note": "хранение данных",
        "mark": "SQ",
        "tile": "bg-gradient-to-br from-slate-400/20 to-slate-500/10 text-slate-200",
    },
    {
        "name": "HTML / Tailwind",
        "note": "интерфейсы",
        "mark": "TW",
        "tile": "bg-gradient-to-br from-cyan-400/20 to-blue-500/10 text-cyan-200",
    },
    {
        "name": "Git",
        "note": "версионирование",
        "mark": "Git",
        "tile": "bg-gradient-to-br from-orange-400/20 to-rose-500/10 text-orange-200",
    },
    {
        "name": "Вайбкодинг с ИИ",
        "note": "скорость и идеи",
        "mark": "AI",
        "tile": "bg-gradient-to-br from-violet-400/25 to-fuchsia-500/10 text-violet-200",
    },
]

FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#8b5cf6"/><stop offset="1" stop-color="#4f46e5"/>
</linearGradient></defs>
<rect width="64" height="64" rx="16" fill="url(#g)"/>
<path d="M24 22 14 32l10 10M40 22l10 10-10 10M35 18l-6 28" fill="none"
 stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""


@asynccontextmanager
async def lifespan(_: FastAPI):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        await db.commit()
    yield


app = FastAPI(
    title="Orientir — портфолио",
    description="Личный сайт Python-разработчика и AI-креатора",
    version="1.0.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


class ContactMessage(BaseModel):
    name: str
    contact: str
    message: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Имя должно содержать минимум 2 символа")
        if len(value) > 80:
            raise ValueError("Имя слишком длинное — максимум 80 символов")
        return value

    @field_validator("contact")
    @classmethod
    def validate_contact(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 3:
            raise ValueError("Укажите Telegram или email для связи")
        if len(value) > 120:
            raise ValueError("Контакт слишком длинный — максимум 120 символов")
        return value

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 5:
            raise ValueError("Сообщение должно содержать минимум 5 символов")
        if len(value) > 2000:
            raise ValueError("Сообщение слишком длинное — максимум 2000 символов")
        return value


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "projects": PROJECTS,
            "stack": STACK,
            "year": datetime.now().year,
        },
    )


@app.get("/favicon.svg", include_in_schema=False)
async def favicon():
    return Response(content=FAVICON, media_type="image/svg+xml")


@app.post("/api/contact", status_code=201)
async def submit_contact(payload: ContactMessage):
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "INSERT INTO messages (name, contact, message, created_at) VALUES (?, ?, ?, ?)",
            (payload.name, payload.contact, payload.message, created_at),
        )
        await db.commit()
        message_id = cursor.lastrowid
    return {
        "ok": True,
        "id": message_id,
        "detail": "Сообщение сохранено. Спасибо, что написали!",
    }


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8000")),
    )
