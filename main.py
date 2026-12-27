import requests
from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

import crud
from database import engine, get_db
from models import Base

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    detail = getattr(exc, "detail", "Страница не найдена")
    if request.url.path.startswith("/api/"):
        return JSONResponse({"detail": detail}, status_code=404)
    return templates.TemplateResponse(
        request,
        "404.html",
        {"detail": detail},
        status_code=404,
    )


@app.get("/", response_class=HTMLResponse)
async def read_posts(request: Request, db: Session = Depends(get_db)):
    posts = crud.get_posts(db)
    return templates.TemplateResponse(request, "index.html", {"posts": posts})


@app.get("/posts/create", response_class=HTMLResponse)
async def create_post_form(request: Request):
    return templates.TemplateResponse(request, "create_post.html")


@app.post("/posts/create")
async def create_post(
    title: str = Form(...),
    content: str = Form(...),
    author: str = Form(...),
    db: Session = Depends(get_db),
):
    new_post = crud.create_post(db, title=title, content=content, author=author)
    return RedirectResponse(url=f"/posts/{new_post.id}", status_code=303)


@app.get("/posts/{post_id}", response_class=HTMLResponse)
async def read_post(request: Request, post_id: int, db: Session = Depends(get_db)):
    post = crud.get_post(db, post_id)
    post.views += 1
    db.commit()
    db.refresh(post)
    comments = crud.get_comments_by_post(db, post_id)
    return templates.TemplateResponse(
        request,
        "post.html",
        {"post": post, "comments": comments},
    )


@app.post("/posts/{post_id}/comment")
async def add_comment(
    post_id: int,
    author: str = Form(...),
    content: str = Form(...),
    db: Session = Depends(get_db),
):
    crud.add_comment(db, post_id=post_id, author=author, content=content)
    return RedirectResponse(url=f"/posts/{post_id}", status_code=303)


@app.get("/search", response_class=HTMLResponse)
async def search_posts(request: Request, s: str = "", db: Session = Depends(get_db)):
    results = crud.search_posts(db, s) if s else []
    return templates.TemplateResponse(
        request,
        "search.html",
        {"posts": results, "query": s},
    )


@app.get("/users/{username}", response_class=HTMLResponse)
async def read_user_posts(request: Request, username: str, db: Session = Depends(get_db)):
    posts = crud.get_posts_by_user(db, username)
    return templates.TemplateResponse(
        request,
        "user.html",
        {"username": username, "posts": posts},
    )


@app.get("/random_quote", response_class=HTMLResponse)
async def random_quote(request: Request):
    try:
        resp = requests.get("https://api.quotable.io/random", timeout=3)
        resp.raise_for_status()
        data = resp.json()
        quote_text = data.get("content", "Цитата недоступна")
        quote_author = data.get("author", "Неизвестный")
    except requests.RequestException:
        quote_text = "Программы должны писаться для людей, которые будут их читать."
        quote_author = "Харольд Абельсон"

    return templates.TemplateResponse(
        request,
        "quote.html",
        {"quote": quote_text, "author": quote_author},
    )


@app.get("/api/posts")
async def api_get_posts(db: Session = Depends(get_db)):
    posts = crud.get_posts(db)
    return [
        {
            "id": p.id,
            "title": p.title,
            "author": p.author,
            "content": p.content,
            "views": p.views,
            "likes": p.likes,
        }
        for p in posts
    ]


@app.get("/api/posts/{post_id}")
async def api_get_post(post_id: int, db: Session = Depends(get_db)):
    p = crud.get_post(db, post_id)
    return {
        "id": p.id,
        "title": p.title,
        "author": p.author,
        "content": p.content,
        "views": p.views,
        "likes": p.likes,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
