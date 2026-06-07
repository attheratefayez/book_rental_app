import asyncio
import json
import time
import uuid
import urllib.parse
import urllib.request

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from book_service.models import Book, BookCategory, Category
from book_service import service as book_service_module
from shared.database import BookRentalModelBase

CATEGORY_QUERIES: dict[str, str] = {
    "robotics": "robotics",
    "computer-vision": "computer vision",
    "slam": "SLAM robotics",
    "artificial-intelligence": "artificial intelligence",
    "computer-science": "computer science",
    "linear-algebra": "linear algebra",
    "mathematics": "mathematics",
    "signal-processing": "signal processing",
    "machine-learning": "machine learning",
    "deep-learning": "deep learning",
    "detective": "detective fiction",
    "thriller": "thriller",
    "horror": "horror",
    "sci-fi": "science fiction",
    "fantasy": "fantasy",
    "romance": "romance",
    "philosophy": "philosophy",
    "biography": "biography",
    "adventure": "adventure stories",
    "historical": "historical fiction",
}

BOOKS_PER_CATEGORY = 15
EXPECTED_TOTAL = len(CATEGORY_QUERIES) * BOOKS_PER_CATEGORY


def search_ol(subject: str, limit: int) -> list[dict]:
    query = urllib.parse.quote(subject)
    url = f"https://openlibrary.org/search.json?subject={query}&limit={limit}&fields=key,title,author_name,isbn,cover_i,subject,first_publish_year"

    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "BookRentalApp/1.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read())
            return data.get("docs", [])
        except Exception as e:
            if attempt < 2:
                wait = 2 ** attempt
                print(f"  Retrying in {wait}s ({e})")
                time.sleep(wait)
            else:
                print(f"  Failed: {e}")
                return []


def fetch_cover_url(isbn: str | None, cover_i: int | None) -> str | None:
    if cover_i:
        return f"https://covers.openlibrary.org/b/id/{cover_i}-M.jpg"
    if not isbn:
        return None
    url = f"https://openlibrary.org/api/books?bibkeys=ISBN:{isbn}&format=json&jscmd=data"
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "BookRentalApp/1.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read())
            entry = data.get(f"ISBN:{isbn}", {})
            cover = entry.get("cover", {}) if isinstance(entry, dict) else {}
            return cover.get("large") or cover.get("medium") or cover.get("small")
        except Exception:
            if attempt == 0:
                time.sleep(1)
    return None


async def ensure_category(session: AsyncSession, name: str) -> str:
    result = await session.execute(select(Category).where(Category.name == name))
    cat = result.scalar_one_or_none()
    if not cat:
        cat = Category(name=name)
        session.add(cat)
        await session.flush()
    return cat.id  # type: ignore[return-value]


async def seed() -> None:
    engine = book_service_module.engine
    session_factory = book_service_module.async_session_factory
    async with engine.begin() as conn:
        await conn.run_sync(BookRentalModelBase.metadata.create_all)

    async with session_factory() as session:
        cat_ids: dict[str, str] = {}
        for slug in CATEGORY_QUERIES:
            cat_ids[slug] = await ensure_category(session, slug)

        total = 0
        for slug, query in CATEGORY_QUERIES.items():
            print(f"Searching '{query}' …")
            docs = search_ol(query, BOOKS_PER_CATEGORY)
            if len(docs) < 5:
                alt = search_ol(slug.replace("-", " "), BOOKS_PER_CATEGORY)
                existing = {d.get("key") for d in docs}
                for d in alt:
                    if d.get("key") not in existing:
                        docs.append(d)
                        existing.add(d.get("key"))
                    if len(docs) >= BOOKS_PER_CATEGORY:
                        break
            added = 0
            for doc in docs:
                title = doc.get("title")
                authors = doc.get("author_name")
                if not title or not authors:
                    continue

                author = authors[0]
                dup = await session.execute(
                    select(Book).where(Book.title == title, Book.author == author)
                )
                if dup.scalar_one_or_none():
                    continue

                isbns = doc.get("isbn") or []
                cover_i = doc.get("cover_i")
                real_isbn = isbns[0] if isbns else None
                isbn = real_isbn or str(uuid.uuid4().int)[:13]
                cover_url = fetch_cover_url(real_isbn, cover_i)

                subjects = doc.get("subject") or []
                year = doc.get("first_publish_year")
                parts = [f"Published {year}" if year else ""]
                if subjects:
                    parts.append(", ".join(subjects[:3]))
                desc = f"{title} by {author}. {' — '.join(p for p in parts if p)}."

                book = Book(
                    id=str(uuid.uuid4()),
                    title=title,
                    author=author,
                    isbn=isbn,
                    cover_url=cover_url,
                    description=desc[:500],
                    total_copies=3,
                    available_copies=3,
                )
                session.add(book)
                await session.flush()
                session.add(BookCategory(book_id=book.id, category_id=cat_ids[slug]))
                added += 1
                total += 1
            print(f"  → {added} books")
            await asyncio.sleep(2)

        await session.commit()
        print(f"\nDone. Seeded {total} books across {len(CATEGORY_QUERIES)} categories.")


asyncio.run(seed())
