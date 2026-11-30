# Alexandria National University — Database Lab 5

**Introduction to Database Systems — Fall 2026**

Team:
- A'laa Sherif Ibrahim — 2304249
- Mariam Mohamed Ali — 2304251

This project extends the supplied Lab 4 project. It keeps the original library-management pages and adds the Lab 5 SQL exercises and six new library query pages.

## Project files

```text
problem1_DDL.sql          Company schema
problem1_DML.sql          Company sample data satisfying Lab 5 cases
problem1_Answers.txt      SQL answers Q1.1–Q1.11
problem2_DDL.sql          Library schema, REVIEW table, book_details view
problem2_DML.sql          Library seed data, including 9 reviews
problem2_Queries.sql      SQL for F2.1–F2.6
website/                  Flask website and templates
README.md                 This guide
```

## Requirements

- MySQL 8.0.31 or later (the lab uses `INTERSECT` and `EXCEPT`).
- Python 3.10 or later.
- MySQL server running locally.

Check the MySQL version:

```sql
SELECT VERSION();
```

## 1. Create the databases

Open Command Prompt or PowerShell in this project folder and run:

```powershell
mysql -u root -p < problem1_DDL.sql
mysql -u root -p < problem1_DML.sql
mysql -u root -p < problem2_DDL.sql
mysql -u root -p < problem2_DML.sql
```

Enter your MySQL root password when prompted. Each DDL script drops and recreates its database, so running it again deletes the existing data in that database and recreates the sample data.

Run the SQL answers when needed:

```powershell
mysql -u root -p company < problem1_Answers.txt
mysql -u root -p library < problem2_Queries.sql
```

`problem1_Answers.txt` includes an UPDATE in Q1.10(c) to demonstrate that the view reflects current table data. Running the file repeatedly will apply the raise repeatedly.

## 2. Configure the website database password

The Flask app uses these defaults:
- Host: `localhost`
- User: `root`
- Password: `my42@sk.28#ehr`
- Database: `library`

The password is set as the default in `website/app.py`. If you want to use another password later, set the `DB_PASS` environment variable; environment variables override the default.

PowerShell example:

```powershell
$env:DB_HOST="localhost"
$env:DB_USER="root"
$env:DB_PASS="my42@sk.28#ehr"
$env:DB_NAME="library"
```

If your MySQL root account does not actually use this password, change the password in MySQL or update `DB_PASS` to match your local MySQL account. Editing the Flask configuration does not change the password stored by the MySQL server.

## 3. Install Python packages

```powershell
cd website
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
```

## 4. Run the website

From the `website` folder:

```powershell
py app.py
```

Open this address in your browser:

```text
http://127.0.0.1:5000/
```

The six new Lab 5 pages are available from the navigation bar:

- `/lab5/f2-1` — Books above the library average
- `/lab5/f2-2` — Books and members who never borrowed
- `/lab5/f2-3` — Most expensive books by category and books above category average
- `/lab5/f2-4` — Active members and authors with borrowed books
- `/lab5/f2-5` — Review summaries and above-average ratings
- `/lab5/f2-6` — Countries and author/member lists

## Notes

- `REVIEW.rating` is constrained to values from 1 to 5.
- A member can review a given book only once (`UNIQUE (book_id, member_id)`).
- Deleting a book cascades to its reviews.
- The bonus `book_details` view is created in `problem2_DDL.sql` and used by F2.1 and F2.3.
- Run the DDL scripts before the DML scripts.
- Use MySQL 8.0.31+ because the assignment explicitly requires `INTERSECT` and `EXCEPT`.
