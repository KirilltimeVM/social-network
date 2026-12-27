# Мини-социальная сеть (FastAPI + SQLite + SQLAlchemy)

Учебный проект: лента постов, просмотр с подсчетом просмотров, поиск, страницы авторов, JSON API и формы создания постов/комментариев.

## Запуск проекта

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python init_db.py
uvicorn main:app --reload
```

Открыть в браузере: `http://127.0.0.1:8000`

## Основные маршруты
- `GET /` — лента постов
- `GET /posts/{id}` — страница поста (увеличивает счетчик `views`) и комментарии
- `GET, POST /posts/create` — создание нового поста
- `POST /posts/{id}/comment` — добавление комментария
- `GET /search?s=...` — поиск по заголовку и тексту
- `GET /users/{username}` — посты выбранного автора
- `GET /api/posts`, `GET /api/posts/{id}` — JSON API
