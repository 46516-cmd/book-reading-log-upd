import streamlit as st

from data_store import add_book, delete_book, load_books, update_book

st.set_page_config(page_title="Book Reading Log", page_icon="📚", layout="wide")


def stars(rating):
    return "★" * rating + "☆" * (5 - rating)


def finish(message):
    """เก็บข้อความไว้ แล้วโหลดหน้าใหม่ให้ข้อมูลเป็นล่าสุด"""
    st.session_state["message"] = message
    st.rerun()


st.title("📚 Book Reading Log")
st.caption("บันทึกหนังสือที่อ่าน และให้คะแนนความพึงพอใจ")

# จองที่ไว้เสมอ เพื่อให้ตำแหน่งของแท็บไม่เลื่อนเมื่อข้อความหายไป
message_slot = st.empty()
if "message" in st.session_state:
    message_slot.success(st.session_state.pop("message"))

books = load_books()
books_by_id = {b["id"]: b for b in books}


def label(book_id):
    return f"ID {book_id} - {books_by_id[book_id]['title']}"


left, right = st.columns([3, 2], gap="large")

# ฝั่งซ้าย: Read
with left:
    total_col, average_col = st.columns(2)
    total_col.metric("Total Books", len(books), border=True)
    average = sum(b["rating"] for b in books) / len(books) if books else 0
    average_col.metric("Average Rating", f"{average:.1f} / 5", border=True)

    if books:
        rows = [
            {
                "ID": b["id"],
                "Book Title": b["title"],
                "Genre": b["genre"],
                "Rating": f"{b['rating']}  {stars(b['rating'])}",
            }
            for b in books
        ]
        st.dataframe(rows, hide_index=True, width="stretch")
    else:
        st.info("ยังไม่มีข้อมูลหนังสือ เพิ่มเล่มแรกได้ที่แท็บ Add")

# ฝั่งขวา: Create, Update, Delete
with right:
    add_tab, edit_tab, delete_tab = st.tabs(["➕ Add", "✏️ Edit", "🗑️ Delete"])

    with add_tab:
        with st.form("add_form"):
            title = st.text_input("Book Title")
            genre = st.text_input("Genre")
            rating = st.number_input("Rating (1-5)", value=3, step=1)
            save_clicked = st.form_submit_button("Save Book", type="primary", width="stretch")

        if save_clicked:
            try:
                book = add_book(title, genre, int(rating))
                finish(f"บันทึก '{book['title']}' เรียบร้อยแล้ว")
            except ValueError as error:
                st.error(str(error))

    with edit_tab:
        if not books:
            st.info("ยังไม่มีหนังสือให้แก้ไข")
        else:
            edit_id = st.selectbox("Book ID", list(books_by_id), format_func=label, key="edit_id")
            current = books_by_id[edit_id]

            with st.form(f"update_form_{edit_id}"):
                new_title = st.text_input("Book Title", current["title"], key=f"title_{edit_id}")
                new_genre = st.text_input("Genre", current["genre"], key=f"genre_{edit_id}")
                new_rating = st.number_input(
                    "Rating (1-5)", value=current["rating"], step=1, key=f"rating_{edit_id}"
                )
                update_clicked = st.form_submit_button("Update Book", type="primary", width="stretch")

            if update_clicked:
                try:
                    update_book(edit_id, new_title, new_genre, int(new_rating))
                    finish(f"แก้ไขหนังสือ ID {edit_id} เรียบร้อยแล้ว")
                except ValueError as error:
                    st.error(str(error))

    with delete_tab:
        if not books:
            st.info("ยังไม่มีหนังสือให้ลบ")
        else:
            delete_id = st.selectbox("Book ID", list(books_by_id), format_func=label, key="delete_id")
            title_to_delete = books_by_id[delete_id]["title"]
            st.warning(f"หนังสือที่จะลบ: {title_to_delete}")
            confirmed = st.checkbox(f"ยืนยันการลบ '{title_to_delete}'", key=f"confirm_{delete_id}")

            if st.button("Delete Book", disabled=not confirmed, type="primary", width="stretch"):
                try:
                    delete_book(delete_id)
                    del st.session_state[f"confirm_{delete_id}"]
                    finish(f"ลบ '{title_to_delete}' เรียบร้อยแล้ว")
                except ValueError as error:
                    st.error(str(error))
