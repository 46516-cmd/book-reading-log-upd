import json
from pathlib import Path

DATA_FILE = Path(__file__).parent / "books.json"


def load_books():
    """อ่านข้อมูลหนังสือทั้งหมดจาก books.json"""
    if not DATA_FILE.exists():
        return []
    text = DATA_FILE.read_text(encoding="utf-8").strip()
    return json.loads(text) if text else []


def save_books(books):
    """เขียนข้อมูลหนังสือทั้งหมดลง books.json"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(books, f, ensure_ascii=False, indent=4)


def validate_book(title, genre, rating):
    """ตรวจสอบข้อมูล และคืนค่าชื่อกับประเภทที่ตัดช่องว่างแล้ว"""
    title = title.strip()
    genre = genre.strip()

    if not title:
        raise ValueError("กรุณากรอกชื่อหนังสือ")
    if not genre:
        raise ValueError("กรุณากรอกประเภทหนังสือ")
    if not 1 <= rating <= 5:
        raise ValueError("คะแนนต้องอยู่ระหว่าง 1-5")
    return title, genre


def add_book(title, genre, rating):
    """ตรวจสอบข้อมูล สร้าง ID ใหม่ แล้วบันทึกหนังสือ"""
    title, genre = validate_book(title, genre, rating)

    books = load_books()
    # ใช้ ID สูงสุด + 1 เพื่อไม่ให้ ID ซ้ำ
    new_id = max((book["id"] for book in books), default=0) + 1
    book = {"id": new_id, "title": title, "genre": genre, "rating": rating}
    books.append(book)
    save_books(books)
    return book


def update_book(book_id, title, genre, rating):
    """แก้ไขหนังสือตาม ID โดย ID และรายการอื่นคงเดิม"""
    title, genre = validate_book(title, genre, rating)

    books = load_books()
    for book in books:
        if book["id"] == book_id:
            book.update(title=title, genre=genre, rating=rating)
            save_books(books)
            return book
    raise ValueError(f"ไม่พบหนังสือ ID {book_id}")


def delete_book(book_id):
    """ลบหนังสือตาม ID"""
    books = load_books()
    remaining = [book for book in books if book["id"] != book_id]
    if len(remaining) == len(books):
        raise ValueError(f"ไม่พบหนังสือ ID {book_id}")
    save_books(remaining)
