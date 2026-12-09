# Books API

A learning project: a REST API for a book library, built with FastAPI and SQLite.

## Features
- CRUD for books: create, read, replace (PUT), partly update (PATCH), delete
- Filter and limit: `GET /books?author=Tolkien&limit=5`
- Statistics with SQL: books per author (`GROUP BY`, `HAVING`), books of the top author (subquery)
- Data validation with Pydantic: wrong data returns `422`
- Token authentication: deleting a book needs an admin token (`401` without a valid token, `403` for a reader)
- Secrets in environment variables (`.env`, not in Git)
- Automated tests with pytest on a separate test database

## Tech stack
Python · FastAPI · Pydantic · SQLite (`sqlite3`) · pytest · python-dotenv · Git

## How to run
1. Install the dependencies:

       pip install -r requirements.txt

2. Create the file `.env` from the example and put your own tokens there:

       cp .env.example .env

   A token can be generated with `python -c "import secrets; print(secrets.token_hex(16))"`.

3. Start the server:

       fastapi dev main.py

4. Open http://127.0.0.1:8000/docs to see and try the API.

## How to test
    pytest

Tests use their own database `test_books.db` and their own tokens, so they do not change `books.db`.

## Endpoints
| Method | Path                  | Description                                     |
|--------|-----------------------|-------------------------------------------------|
| GET    | /                     | Root                                            |
| GET    | /books                | List books, filter by `author`, `limit`         |
| GET    | /books/{book_id}      | Get one book (`404` if not found)               |
| POST   | /books                | Create a book (`201`)                           |
| PUT    | /books/{book_id}      | Replace a book                                  |
| PATCH  | /books/{book_id}      | Change part of a book                           |
| DELETE | /books/{book_id}      | Delete a book, admin only (header `x-token`)    |
| GET    | /authors              | Authors with the number of books, `min_books`   |
| GET    | /authors/top/books    | Books of the author with the most books         |

## Project structure
- `main.py` — the API: endpoints, database, authentication
- `test_main.py` — tests
- `.env.example` — names of the environment variables
- `*_practice.py` and other small scripts — exercises from learning Python (decorators, generators, OOP, SQL JOIN, transactions)

## Author
Volha Babitskaya — [GitHub](https://github.com/ShevchonokOlya)
