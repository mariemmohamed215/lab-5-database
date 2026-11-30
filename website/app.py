import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename
import mysql.connector

app = Flask(__name__)
app.secret_key = "anu_lab4_secret_key"

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASS", "my42@sk.28#ehr"),
    "database": os.environ.get("DB_NAME", "library")
}

UPLOAD_COVERS = os.path.join(app.root_path, "static", "uploads", "covers")
UPLOAD_AUTHORS = os.path.join(app.root_path, "static", "uploads", "authors")
os.makedirs(UPLOAD_COVERS, exist_ok=True)
os.makedirs(UPLOAD_AUTHORS, exist_ok=True)


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


def save_uploaded_image(file_storage, subfolder):
    if file_storage and file_storage.filename:
        ext = os.path.splitext(secure_filename(file_storage.filename))[1].lower()
        filename = f"{uuid.uuid4().hex}{ext}"
        rel_path = f"/static/uploads/{subfolder}/{filename}"
        abs_path = os.path.join(app.root_path, "static", "uploads", subfolder, filename)
        file_storage.save(abs_path)
        return rel_path
    return None


# ============================================================================
# LAB 3 ROUTES (Manage Books & Authors CRUD)
# ============================================================================
@app.route("/")
@app.route("/lab3")
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT author_id, name, country, photo_path FROM author ORDER BY author_id ASC")
    authors = cursor.fetchall()
    cursor.execute("SELECT book_id, title, price, publish_year, author_id, publisher_id, category_id, cover_path FROM book ORDER BY book_id ASC")
    books = cursor.fetchall()
    cursor.execute("SELECT publisher_id, name FROM publisher ORDER BY publisher_id ASC")
    publishers = cursor.fetchall()
    cursor.execute("SELECT category_id, name FROM category ORDER BY category_id ASC")
    categories = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("index.html", authors=authors, books=books, publishers=publishers, categories=categories)


@app.route("/authors/add", methods=["POST"])
def add_author():
    author_id = request.form.get("author_id")
    name = request.form["name"]
    country = request.form["country"]
    photo_path = save_uploaded_image(request.files.get("photo_file"), "authors")

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        if author_id:
            cursor.execute(
                "INSERT INTO author (author_id, name, country, photo_path) VALUES (%s, %s, %s, %s)",
                (author_id, name, country, photo_path)
            )
        else:
            cursor.execute(
                "INSERT INTO author (name, country, photo_path) VALUES (%s, %s, %s)",
                (name, country, photo_path)
            )
        conn.commit()
        flash("Author added successfully.", "success")
    except mysql.connector.Error as err:
        flash(f"MySQL Error: {err}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("index"))


@app.route("/authors/edit", methods=["POST"])
def edit_author():
    author_id = request.form["author_id"]
    name = request.form["name"]
    country = request.form["country"]
    photo_path = save_uploaded_image(request.files.get("photo_file"), "authors")

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        if photo_path:
            cursor.execute(
                "UPDATE author SET name = %s, country = %s, photo_path = %s WHERE author_id = %s",
                (name, country, photo_path, author_id)
            )
        else:
            cursor.execute(
                "UPDATE author SET name = %s, country = %s WHERE author_id = %s",
                (name, country, author_id)
            )
        conn.commit()
        flash(f"Author #{author_id} updated successfully.", "success")
    except mysql.connector.Error as err:
        flash(f"MySQL Error: {err}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("index"))


@app.route("/authors/delete/<int:author_id>", methods=["POST"])
def delete_author(author_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM author WHERE author_id = %s", (author_id,))
        conn.commit()
        flash(f"Author #{author_id} and all their books were removed (ON DELETE CASCADE).", "warning")
    except mysql.connector.Error as err:
        flash(f"MySQL Error: {err}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("index"))


@app.route("/books/add", methods=["POST"])
def add_book():
    book_id = request.form.get("book_id")
    title = request.form["title"]
    price = request.form["price"]
    publish_year = request.form.get("publish_year") or 2020
    author_id = request.form["author_id"]
    publisher_id = request.form.get("publisher_id") or 1
    category_id = request.form.get("category_id") or 1
    cover_path = save_uploaded_image(request.files.get("cover_file"), "covers")

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        if book_id:
            cursor.execute(
                "INSERT INTO book (book_id, title, price, publish_year, author_id, publisher_id, category_id, cover_path) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (book_id, title, price, publish_year, author_id, publisher_id, category_id, cover_path)
            )
        else:
            cursor.execute(
                "INSERT INTO book (title, price, publish_year, author_id, publisher_id, category_id, cover_path) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (title, price, publish_year, author_id, publisher_id, category_id, cover_path)
            )
        conn.commit()
        flash("Book added successfully.", "success")
    except mysql.connector.Error as err:
        flash(f"MySQL Error: {err}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("index"))


@app.route("/books/edit", methods=["POST"])
def edit_book():
    book_id = request.form["book_id"]
    title = request.form["title"]
    price = request.form["price"]
    author_id = request.form["author_id"]
    cover_path = save_uploaded_image(request.files.get("cover_file"), "covers")

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        if cover_path:
            cursor.execute(
                "UPDATE book SET title = %s, price = %s, author_id = %s, cover_path = %s WHERE book_id = %s",
                (title, price, author_id, cover_path, book_id)
            )
        else:
            cursor.execute(
                "UPDATE book SET title = %s, price = %s, author_id = %s WHERE book_id = %s",
                (title, price, author_id, book_id)
            )
        conn.commit()
        flash(f"Book #{book_id} updated successfully.", "success")
    except mysql.connector.Error as err:
        flash(f"MySQL Error: {err}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("index"))


@app.route("/books/delete/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM book WHERE book_id = %s", (book_id,))
        conn.commit()
        flash(f"Book #{book_id} removed successfully.", "info")
    except mysql.connector.Error as err:
        flash(f"MySQL Error: {err}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("index"))


# ============================================================================
# LAB 4 ROUTES (F2.1 to F2.6 Search & Analytics Pages)
# ============================================================================

# F2.1 Search books (WHERE + Bonus Prepared Statements)
@app.route("/search", methods=["GET", "POST"])
def search_books():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True, prepared=True)
    cursor.execute("SELECT category_id, name FROM category ORDER BY name")
    categories = cursor.fetchall()

    results = None
    filters = {"title": "", "min_price": "0", "max_price": "100", "category_id": ""}

    if request.method == "POST":
        title_raw = request.form.get("title", "").strip()
        min_price = float(request.form.get("min_price") or 0)
        max_price = float(request.form.get("max_price") or 999999)
        category_id = int(request.form.get("category_id"))

        filters = {
            "title": title_raw,
            "min_price": request.form.get("min_price", "0"),
            "max_price": request.form.get("max_price", "100"),
            "category_id": str(category_id)
        }

        sql = """
            SELECT b.book_id, b.title, b.price, c.name AS category
            FROM book b JOIN category c ON b.category_id = c.category_id
            WHERE b.title LIKE %s AND b.price BETWEEN %s AND %s AND b.category_id = %s
            ORDER BY b.price ASC
        """
        cursor.execute(sql, (f"%{title_raw}%", min_price, max_price, category_id))
        results = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template("search.html", categories=categories, results=results, filters=filters)


# F2.2 Catalogue (JOIN)
@app.route("/catalogue")
def catalogue():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT b.book_id, b.title, b.price, b.publish_year,
               a.name AS author, p.name AS publisher, c.name AS category
        FROM book b
        JOIN author a ON b.author_id = a.author_id
        JOIN publisher p ON b.publisher_id = p.publisher_id
        JOIN category c ON b.category_id = c.category_id
        ORDER BY b.title
    """)
    books = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("catalogue.html", books=books)


# F2.3 Reports (GROUP BY, HAVING)
@app.route("/reports")
def reports():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT c.name AS category, COUNT(b.book_id) AS books, AVG(b.price) AS average_price
        FROM category c LEFT JOIN book b ON b.category_id = c.category_id
        GROUP BY c.category_id, c.name
    """)
    cat_stats = cursor.fetchall()

    cursor.execute("""
        SELECT a.name AS author, COUNT(b.book_id) AS books
        FROM author a JOIN book b ON b.author_id = a.author_id
        GROUP BY a.author_id, a.name
        HAVING COUNT(b.book_id) >= 2
    """)
    author_stats = cursor.fetchall()

    cursor.execute("""
        SELECT SUM(price) AS total_price, MIN(price) AS smallest_price, MAX(price) AS largest_price
        FROM book
    """)
    lib_stats = cursor.fetchone()

    cursor.close()
    conn.close()
    return render_template("reports.html", cat_stats=cat_stats, author_stats=author_stats, lib_stats=lib_stats)


# F2.4 Loans (JOIN, LEFT JOIN)
@app.route("/loans")
def loans():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT l.loan_id, b.title, m.name AS member, l.loan_date
        FROM loan l
        JOIN book b ON l.book_id = b.book_id
        JOIN member m ON l.member_id = m.member_id
        WHERE l.return_date IS NULL
    """)
    unreturned = cursor.fetchall()

    cursor.execute("""
        SELECT m.member_id, m.name
        FROM member m LEFT JOIN loan l ON l.member_id = m.member_id
        WHERE l.loan_id IS NULL
    """)
    no_loans = cursor.fetchall()

    cursor.execute("""
        SELECT b.book_id, b.title
        FROM book b LEFT JOIN loan l ON l.book_id = b.book_id
        WHERE l.loan_id IS NULL
    """)
    never_borrowed = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template("loans.html", unreturned=unreturned, no_loans=no_loans, never_borrowed=never_borrowed)


# F2.5 Most borrowed (GROUP BY, ORDER BY, LIMIT)
@app.route("/most-borrowed")
def most_borrowed():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT b.title, COUNT(*) AS loans
        FROM book b JOIN loan l ON l.book_id = b.book_id
        GROUP BY b.book_id, b.title
        ORDER BY loans DESC
        LIMIT 3
    """)
    top_books = cursor.fetchall()

    cursor.execute("""
        SELECT m.name, COUNT(*) AS loans
        FROM member m JOIN loan l ON l.member_id = m.member_id
        GROUP BY m.member_id, m.name
        ORDER BY loans DESC
        LIMIT 1
    """)
    top_member = cursor.fetchone()

    cursor.close()
    conn.close()
    return render_template("most_borrowed.html", top_books=top_books, top_member=top_member)


# F2.6 Authors and books (LEFT JOIN, JOIN)
@app.route("/authors")
def authors():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT a.name AS author, COUNT(b.book_id) AS books
        FROM author a LEFT JOIN book b ON b.author_id = a.author_id
        GROUP BY a.author_id, a.name
    """)
    all_authors = cursor.fetchall()

    cursor.execute("""
        SELECT b.title, a.name AS author, p.name AS publisher, a.country
        FROM book b
        JOIN author a ON b.author_id = a.author_id
        JOIN publisher p ON b.publisher_id = p.publisher_id
        WHERE a.country = p.country
    """)
    same_country = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template("authors.html", all_authors=all_authors, same_country=same_country)



# ============================================================================
# LAB 5 ROUTES (six new complex-query pages)
# ============================================================================
def fetch_rows(sql, params=None):
    """Run a read-only query and return rows as dictionaries."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(sql, params or ())
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


@app.errorhandler(mysql.connector.errors.ProgrammingError)
def handle_missing_schema(err):
    """Missing table/view (errno 1146 / 1356): the library DB was built before Lab 5."""
    if getattr(err, "errno", None) in (1146, 1356):
        return render_template("schema_help.html", error=str(err)), 500
    raise err


def render_lab5_page(page_title, sections):
    return render_template("lab5_results.html", page_title=page_title, sections=sections)


@app.route("/lab5/book-details/<int:book_id>")
def lab5_book_details(book_id):
    """Details of one book, read from the book_details view (used by the Details button)."""
    rows = fetch_rows("SELECT * FROM book_details WHERE book_id = %s", (book_id,))
    if not rows:
        return jsonify({"error": "Book not found"}), 404
    row = rows[0]
    row["price"] = float(row["price"]) if row["price"] is not None else None
    return jsonify(row)


@app.route("/lab5/f2-1")
def lab5_above_average():
    rows = fetch_rows("""
        SELECT book_id, title, price,
               (SELECT AVG(x.price) FROM book x) AS library_average
        FROM book_details
        WHERE price > (SELECT AVG(x.price) FROM book x)
        ORDER BY price DESC
    """)
    return render_lab5_page("F2.1 — Books Above the Library Average", [
        {"heading": "Books costing more than the average price", "rows": rows,
         "details": True,
         "note": "Bonus: this query reads from the book_details view. Click Details on a book to see its full details from the same view."}
    ])


@app.route("/lab5/f2-2")
def lab5_never_borrowed():
    never_books = fetch_rows("""
        SELECT b.book_id, b.title FROM book b
        WHERE NOT EXISTS (SELECT * FROM loan l WHERE l.book_id = b.book_id)
    """)
    never_members = fetch_rows("""
        SELECT m.member_id, m.name FROM member m
        WHERE NOT EXISTS (SELECT * FROM loan l WHERE l.member_id = m.member_id)
    """)
    return render_lab5_page("F2.2 — Never Borrowed", [
        {"heading": "Books never borrowed", "rows": never_books},
        {"heading": "Members who never borrowed", "rows": never_members}
    ])


@app.route("/lab5/f2-3")
def lab5_best_category():
    most_expensive = fetch_rows("""
        SELECT book_id, category, title, price
        FROM book_details bd
        WHERE price = (
            SELECT MAX(x.price)
            FROM book x
            WHERE x.category_id = bd.category_id
        )
        ORDER BY category, title
    """)
    above_category = fetch_rows("""
        SELECT book_id, title, category, price,
               (SELECT AVG(x.price) FROM book x WHERE x.category_id = bd.category_id) AS category_average
        FROM book_details bd
        WHERE price > (SELECT AVG(x.price) FROM book x WHERE x.category_id = bd.category_id)
        ORDER BY category, price DESC
    """)
    return render_lab5_page("F2.3 — Best of Each Category", [
        {"heading": "Most expensive book in each category", "rows": most_expensive,
         "details": True,
         "note": "Bonus: this query reads from the book_details view. Click Details on a book to see its full details from the same view."},
        {"heading": "Books above their category average", "rows": above_category,
         "details": True,
         "note": "Bonus: this query reads from the book_details view. Click Details on a book to see its full details from the same view."}
    ])


@app.route("/lab5/f2-4")
def lab5_active_members():
    active_members = fetch_rows("""
        SELECT member_name, loan_count, average_loans
        FROM (
            SELECT m.member_id, m.name AS member_name, COUNT(l.loan_id) AS loan_count
            FROM member m LEFT JOIN loan l ON l.member_id = m.member_id
            GROUP BY m.member_id, m.name
        ) AS member_loan_counts
        CROSS JOIN (
            SELECT AVG(loan_count) AS average_loans
            FROM (
                SELECT m.member_id, COUNT(l.loan_id) AS loan_count
                FROM member m LEFT JOIN loan l ON l.member_id = m.member_id
                GROUP BY m.member_id
            ) AS all_member_counts
        ) AS average_count
        WHERE loan_count > average_loans
        ORDER BY loan_count DESC
    """)
    authors = fetch_rows("""
        SELECT a.author_id, a.name FROM author a
        WHERE EXISTS (
            SELECT * FROM book b JOIN loan l ON l.book_id = b.book_id
            WHERE b.author_id = a.author_id
        )
    """)
    return render_lab5_page("F2.4 — Active Members", [
        {"heading": "Members with more loans than the average member", "rows": active_members},
        {"heading": "Authors with at least one borrowed book", "rows": authors}
    ])


@app.route("/lab5/f2-5")
def lab5_reviews():
    book_reviews = fetch_rows("""
        SELECT b.book_id, b.title, COUNT(r.review_id) AS review_count,
               COALESCE(AVG(r.rating), 0) AS average_rating,
               CASE WHEN COUNT(r.review_id) = 0 THEN 'No review'
                    WHEN AVG(r.rating) >= 4.5 THEN 'Excellent'
                    WHEN AVG(r.rating) >= 3.5 THEN 'Good'
                    ELSE 'Fair' END AS review_label
        FROM book b LEFT JOIN review r ON r.book_id = b.book_id
        GROUP BY b.book_id, b.title
        ORDER BY average_rating DESC, b.title
    """)
    above_overall = fetch_rows("""
        SELECT b.book_id, b.title, AVG(r.rating) AS average_rating
        FROM book b JOIN review r ON r.book_id = b.book_id
        GROUP BY b.book_id, b.title
        HAVING AVG(r.rating) > (SELECT AVG(r2.rating) FROM review r2)
        ORDER BY average_rating DESC
    """)
    return render_lab5_page("F2.5 — Book Reviews", [
        {"heading": "Review summary for every book", "rows": book_reviews},
        {"heading": "Books rated above the overall review average", "rows": above_overall}
    ])


@app.route("/lab5/f2-6")
def lab5_countries_people():
    countries = fetch_rows("""
        SELECT country FROM author WHERE country IS NOT NULL
        UNION SELECT country FROM publisher WHERE country IS NOT NULL
        ORDER BY country
    """)
    both = fetch_rows("""
        SELECT country FROM author WHERE country IS NOT NULL
        INTERSECT SELECT country FROM publisher WHERE country IS NOT NULL
        ORDER BY country
    """)
    author_only = fetch_rows("""
        SELECT country FROM author WHERE country IS NOT NULL
        EXCEPT SELECT country FROM publisher WHERE country IS NOT NULL
        ORDER BY country
    """)
    people = fetch_rows("""
        SELECT name, 'Author' AS type FROM author
        UNION ALL SELECT name, 'Member' AS type FROM member
        ORDER BY name, type
    """)
    return render_lab5_page("F2.6 — Countries and People", [
        {"heading": "Countries with authors or publishers", "rows": countries},
        {"heading": "Countries with both authors and publishers", "rows": both},
        {"heading": "Countries with an author but no publisher", "rows": author_only},
        {"heading": "Authors and members", "rows": people}
    ])


# ============================================================================
# AUTOMATIC DATABASE SETUP (so that `py app.py` works right away)
# ============================================================================
PROJECT_DIR = os.path.abspath(os.path.join(app.root_path, ".."))


def split_sql(text):
    """Split a .sql script into statements. Skips -- comments and respects quotes."""
    statements, buf = [], []
    quote = None
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if quote:
            buf.append(ch)
            if ch == "\\" and i + 1 < n:
                buf.append(text[i + 1])
                i += 1
            elif ch == quote:
                if i + 1 < n and text[i + 1] == quote:   # doubled quote ('')
                    buf.append(text[i + 1])
                    i += 1
                else:
                    quote = None
        elif ch == "-" and text[i:i + 2] == "--":
            while i < n and text[i] != "\n":
                i += 1
            continue
        elif ch in ("'", '"', "`"):
            quote = ch
            buf.append(ch)
        elif ch == ";":
            stmt = "".join(buf).strip()
            if stmt:
                statements.append(stmt)
            buf = []
        else:
            buf.append(ch)
        i += 1
    stmt = "".join(buf).strip()
    if stmt:
        statements.append(stmt)
    return statements


def run_sql_file(cursor, filename):
    path = os.path.join(PROJECT_DIR, filename)
    with open(path, encoding="utf-8") as f:
        for stmt in split_sql(f.read()):
            cursor.execute(stmt)


def library_schema_ok():
    """True when the library DB has the review table and the book_details view."""
    try:
        conn = get_db_connection()
    except mysql.connector.errors.Error:
        return False
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT COUNT(*) FROM information_schema.tables "
            "WHERE table_schema = DATABASE() AND table_name IN ('review', 'book_details')"
        )
        return cur.fetchone()[0] == 2
    finally:
        conn.close()


def ensure_database():
    """Build the library database from problem2_DDL.sql + problem2_DML.sql if needed."""
    if library_schema_ok():
        return
    print("Library database is missing or outdated - building it from the SQL files...")
    cfg = {k: v for k, v in DB_CONFIG.items() if k != "database"}
    conn = mysql.connector.connect(**cfg)
    try:
        cur = conn.cursor()
        run_sql_file(cur, "problem2_DDL.sql")
        run_sql_file(cur, "problem2_DML.sql")
        conn.commit()
    finally:
        conn.close()
    print("Library database is ready.")


if __name__ == "__main__":
    try:
        ensure_database()
    except mysql.connector.errors.Error as e:
        print("\nCould not set up the database:", e)
        print("Check that MySQL is running and that the password is correct.")
        print('PowerShell:  $env:DB_PASS="your_mysql_password"   then   py app.py\n')
        raise SystemExit(1)

    import threading
    import webbrowser
    if os.environ.get("WERKZEUG_RUN_MAIN") != "true":   # open the browser once only
        threading.Timer(1.2, lambda: webbrowser.open("http://127.0.0.1:5000/")).start()
    app.run(debug=True, port=5000)
