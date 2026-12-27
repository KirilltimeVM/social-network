from database import SessionLocal, engine
from models import Base, Comment, Post


def init_db():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        if not db.query(Post).first():
            post1 = Post(
                title="Привет, мир!",
                content=(
                    "Это первый пост в нашей социальной сети. Здесь немного текста, "
                    "чтобы можно было увидеть превью."
                ),
                author="admin",
                views=10,
                likes=3,
            )
            post2 = Post(
                title="Второй пост",
                content=(
                    "Это второй пост с более интересным содержанием. "
                    "Добавим немного текста для проверки обрезки превью."
                ),
                author="user123",
                views=5,
                likes=1,
            )
            db.add_all([post1, post2])
            db.commit()
            db.refresh(post1)

            comment1 = Comment(
                post_id=post1.id,
                content="Отличный пост!",
                author="user456",
            )
            comment2 = Comment(
                post_id=post1.id,
                content="Согласен с автором",
                author="user789",
            )
            db.add_all([comment1, comment2])
            db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    print("База данных инициализирована!")
