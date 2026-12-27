from fastapi import HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from models import Comment, Post


def get_posts(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Post).order_by(Post.id.desc()).offset(skip).limit(limit).all()


def get_post(db: Session, post_id: int):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пост не найден",
        )
    return post


def get_comments_by_post(db: Session, post_id: int):
    return (
        db.query(Comment)
        .filter(Comment.post_id == post_id)
        .order_by(Comment.id.asc())
        .all()
    )


def search_posts(db: Session, query: str):
    q = query.strip()
    if not q:
        return []
    posts = (
        db.query(Post)
        .filter(or_(Post.title.ilike(f"%{q}%"), Post.content.ilike(f"%{q}%")))
        .order_by(Post.id.desc())
        .all()
    )
    if not posts:
        # В SQLite LIKE регистронезависим только для ASCII, поэтому страхуемся для кириллицы
        q_low = q.lower()
        all_posts = db.query(Post).order_by(Post.id.desc()).all()
        posts = [
            p for p in all_posts if q_low in p.title.lower() or q_low in p.content.lower()
        ]
    return posts


def get_posts_by_user(db: Session, username: str):
    return (
        db.query(Post)
        .filter(Post.author == username)
        .order_by(Post.id.desc())
        .all()
    )


def create_post(db: Session, title: str, content: str, author: str):
    title = title.strip()
    content = content.strip()
    author = author.strip()
    if not title or not content or not author:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Заголовок, текст и автор обязательны",
        )
    post = Post(title=title, content=content, author=author)
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


def delete_post(db: Session, post_id: int):
    post = get_post(db, post_id)
    db.delete(post)
    db.commit()
    return True


def add_comment(db: Session, post_id: int, author: str, content: str):
    get_post(db, post_id)
    author = author.strip()
    content = content.strip()
    if not author or not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Имя и текст комментария обязательны",
        )
    comment = Comment(post_id=post_id, author=author, content=content)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment
