"""
Simple Library Book Manager (Console + MySQL)
Features:
- Add book
- View all books
- Search by ID or title
- Update book details
- Delete book
- Issue book (decrease available copies)
- Return book (increase available copies)
"""

import mysql.connector
from mysql.connector import Error

# --- EDIT THESE to match your local MySQL setup ---
DB_CONFIG = {
    "host": "localhost",
    "user": "library_user",
    "password": "1234root",
    "database": "library_db"
}
# --------------------------------------------------

def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print("Error connecting to the database:", e)
        return None

def create_table():
    sql = """
    CREATE TABLE IF NOT EXISTS book (
        id INT AUTO_INCREMENT PRIMARY KEY,
        title VARCHAR(255) NOT NULL,
        author VARCHAR(200) NOT NULL,
        year INT,
        total_copies INT NOT NULL DEFAULT 1,
        available_copies INT NOT NULL DEFAULT 1
    )
    """
    conn = get_connection()
    if not conn:
        return
    try:
        cur = conn.cursor()
        cur.execute(sql)
        conn.commit()
    except Error as e:
        print("Error creating table:", e)
    finally:
        cur.close()
        conn.close()

def add_book():
    title = input("Title: ").strip()
    author = input("Author: ").strip()
    try:
        year = int(input("Year (press Enter to skip): ") or 0)
    except ValueError:
        print("Invalid year. Storing as 0.")
        year = 0
    try:
        copies = int(input("Total copies: "))
        if copies < 1:
            raise ValueError
    except ValueError:
        print("Invalid copies number. Setting to 1.")
        copies = 1

    sql = "INSERT INTO book (title, author, year, total_copies, available_copies) VALUES (%s, %s, %s, %s, %s)"
    params = (title, author, year, copies, copies)

    conn = get_connection()
    if not conn:
        return
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        print("Book added with id:", cur.lastrowid)
    except Error as e:
        print("Error adding book:", e)
    finally:
        cur.close()
        conn.close()

def view_all():
    sql = "SELECT id, title, author, year, total_copies, available_copies FROM book ORDER BY id"
    conn = get_connection()
    if not conn:
        return
    try:
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        if not rows:
            print("No books found.")
            return
        print("\n--- All Books ---")
        for r in rows:
            print(f"ID: {r[0]} | {r[1]} — {r[2]} ({r[3]}) | total:{r[4]} available:{r[5]}")
        print("-----------------\n")
    except Error as e:
        print("Error reading books:", e)
    finally:
        cur.close()
        conn.close()

def search_books():
    term = input("Enter book ID or part of title: ").strip()
    conn = get_connection()
    if not conn:
        return
    try:
        cur = conn.cursor()
        if term.isdigit():
            cur.execute("SELECT id, title, author, year, total_copies, available_copies FROM book WHERE id = %s", (int(term),))
        else:
            like = f"%{term}%"
            cur.execute("SELECT id, title, author, year, total_copies, available_copies FROM book WHERE title LIKE %s", (like,))
        rows = cur.fetchall()
        if not rows:
            print("No matching books found.")
            return
        for r in rows:
            print(f"ID: {r[0]} | {r[1]} — {r[2]} ({r[3]}) | total:{r[4]} available:{r[5]}")
    except Error as e:
        print("Error searching books:", e)
    finally:
        cur.close()
        conn.close()

def update_book():
    try:
        book_id = int(input("Enter book ID to update: "))
    except ValueError:
        print("Invalid ID.")
        return

    conn = get_connection()
    if not conn:
        return
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, title, author, year, total_copies, available_copies FROM book WHERE id = %s", (book_id,))
        row = cur.fetchone()
        if not row:
            print("Book not found.")
            return

        print("Press Enter to keep current value.")
        new_title = input(f"Title [{row[1]}]: ").strip() or row[1]
        new_author = input(f"Author [{row[2]}]: ").strip() or row[2]
        try:
            new_year = input(f"Year [{row[3]}]: ").strip()
            new_year = int(new_year) if new_year else row[3]
        except ValueError:
            print("Invalid year, keeping old value.")
            new_year = row[3]

        try:
            new_total = input(f"Total copies [{row[4]}]: ").strip()
            new_total = int(new_total) if new_total else row[4]
            if new_total < 1:
                raise ValueError
        except ValueError:
            print("Invalid total copies, keeping old value.")
            new_total = row[4]

        # Adjust available copies if total reduced below current available
        available = row[5]
        if new_total < row[4] and available > new_total:
            available = new_total

        sql = "UPDATE book SET title=%s, author=%s, year=%s, total_copies=%s, available_copies=%s WHERE id=%s"
        params = (new_title, new_author, new_year, new_total, available, book_id)
        cur.execute(sql, params)
        conn.commit()
        print("Book updated.")
    except Error as e:
        print("Error updating book:", e)
    finally:
        cur.close()
        conn.close()

def delete_book():
    try:
        book_id = int(input("Enter book ID to delete: "))
    except ValueError:
        print("Invalid ID.")
        return
    confirm = input("Type 'yes' to confirm deletion: ").strip().lower()
    if confirm != "yes":
        print("Deletion cancelled.")
        return

    conn = get_connection()
    if not conn:
        return
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM book WHERE id = %s", (book_id,))
        conn.commit()
        if cur.rowcount:
            print("Book deleted.")
        else:
            print("Book not found.")
    except Error as e:
        print("Error deleting book:", e)
    finally:
        cur.close()
        conn.close()

def issue_book():
    try:
        book_id = int(input("Enter book ID to issue: "))
    except ValueError:
        print("Invalid ID.")
        return

    conn = get_connection()
    if not conn:
        return
    try:
        cur = conn.cursor()
        # check availability
        cur.execute("SELECT available_copies FROM book WHERE id = %s", (book_id,))
        row = cur.fetchone()
        if not row:
            print("Book not found.")
            return
        available = row[0]
        if available <= 0:
            print("No copies available to issue.")
            return
        cur.execute("UPDATE book SET available_copies = available_copies - 1 WHERE id = %s", (book_id,))
        conn.commit()
        print("Book issued.")
    except Error as e:
        print("Error issuing book:", e)
    finally:
        cur.close()
        conn.close()

def return_book():
    try:
        book_id = int(input("Enter book ID to return: "))
    except ValueError:
        print("Invalid ID.")
        return

    conn = get_connection()
    if not conn:
        return
    try:
        cur = conn.cursor()
        cur.execute("SELECT available_copies, total_copies FROM book WHERE id = %s", (book_id,))
        row = cur.fetchone()
        if not row:
            print("Book not found.")
            return
        available, total = row
        if available >= total:
            print("All copies already in library (nothing to return).")
            return
        cur.execute("UPDATE book SET available_copies = available_copies + 1 WHERE id = %s", (book_id,))
        conn.commit()
        print("Book returned. Thank you!")
    except Error as e:
        print("Error returning book:", e)
    finally:
        cur.close()
        conn.close()

def main_menu():
    create_table()  # ensure table exists
    menu = """
=== Library Book Manager ===
1. Add book
2. View all
3. Search (ID or title)
4. Update book
5. Delete book
6. Issue book
7. Return book
8. Exit
Choose an option (1-8): """
    while True:
        choice = input(menu).strip()
        if choice == "1":
            add_book()
        elif choice == "2":
            view_all()
        elif choice == "3":
            search_books()
        elif choice == "4":
            update_book()
        elif choice == "5":
            delete_book()
        elif choice == "6":
            issue_book()
        elif choice == "7":
            return_book()
        elif choice == "8":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")

if __name__ == "__main__":
    main_menu()
