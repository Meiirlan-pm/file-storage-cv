# File Storage API (FastAPI + Celery + MinIO + Postgres)

Полноценная реализация тестового задания: **файловое хранилище с метаданными и ролями**.

## 🚀 Стек
- FastAPI (async) + SQLAlchemy 2.0 + Alembic
- PostgreSQL
- Celery + Redis
- S3 совместимое хранилище (MinIO)
- Docker Compose

## 🔧 Запуск
1. Скопируйте `.env.example` в `.env` (при необходимости отредактируйте).
2. Выполните:
```bash
docker compose up --build
```
- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- MinIO Console: http://localhost:9001 (логин/пароль см. .env)
- Redis: 6379
- Postgres: 5432

При старте автоматически применяются миграции и создается пользователь-админ из `.env`.

## 🔐 Авторизация (JWT)
- `POST /auth/login`  — вход (email, password)
- `GET  /auth/me`     — текущий пользователь

Токен нужно передавать как `Bearer <token>`.

## 👥 Роли
- USER — только PDF, до 10MB, может создавать только **PRIVATE**, видит публичные и файлов своего отдела, удаляет только свои.
- MANAGER — любые типы (PDF/DOC/DOCX), до 50MB, может создавать **любой** уровень видимости, видит все отделы, удаляет файлы своего отдела, управление пользователями отдела.
- ADMIN — любые типы (PDF/DOC/DOCX), до 100MB, полный доступ, управление всеми пользователями.

## 👁 Видимость файлов
- PRIVATE — владелец и администраторы
- DEPARTMENT — сотрудники своего отдела, **менеджеры всех отделов**, администраторы
- PUBLIC — все пользователи

## 📁 Эндпоинты файлов
- `POST   /files/upload` — загрузка (multipart/form-data: `file`, `visibility`=`private|department|public`)
- `GET    /files/{id}` — информация
- `GET    /files/{id}/download` — скачивание (инкрементирует счетчик)
- `DELETE /files/{id}` — удаление (владелец, менеджер отдела, админ)
- `GET    /files/` — список доступных пользователю файлов

## 👤 Эндпоинты пользователей (MANAGER/ADMIN)
- `POST /users/` — создание пользователя (менеджер — только в свой отдел и не ADMIN)
- `GET  /users/` — список пользователей отдела (менеджер) / всех (админ)
- `GET  /users/{id}` — профиль
- `PUT  /users/{id}/role?new_role=...` — смена роли (менеджер — только в своем отделе, без ADMIN)

## 🧠 Метаданные (Celery)
После загрузки файла запускается задача `extract_metadata`:
- PDF — страницы, автор, заголовок, дата создания, producer
- DOCX — абзацы, таблицы, заголовок, автор, дата создания
- DOC — конвертация через LibreOffice в DOCX, затем как DOCX

Метаданные сохраняются в поле `files.meta` (JSONB).

## 📦 Структура
```
app/
  core/ (config, security, deps)
  db/ (session, base)
  models/ (User, Department, File)
  routers/ (auth, users, files)
  schemas/
  services/ (s3, metadata)
  tasks/ (celery worker, extract task)
  scripts/ (init_data)
alembic/ (migrations)
docker/ (api.Dockerfile, worker.Dockerfile)
scripts/ (prestart.sh)
```

## 🧪 Проверка
1) Логин админом из `.env` и получение токена.  
2) Создание менеджера и обычного пользователя.  
3) Загрузка разных файлов с разной видимостью согласно ролям.  
4) Просмотр/скачивание с проверкой доступа, проверка счетчика скачиваний.  
5) Проверка заполнения метаданных спустя несколько секунд после загрузки (Celery).

## ✨ Примечания
- Для простоты MIME определяется по расширению (`mimetypes`) + значение ContentType в S3.
- Валидация типа/размера строго зависит от роли.
- Видимость отдела наследуется от владельца автоматически.
