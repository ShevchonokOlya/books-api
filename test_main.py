from fastapi.testclient import TestClient
import os

os.environ["BOOKS_DB"] = "test_books.db"       # тесты пишут в свою базу
if os.path.exists("test_books.db"):             #и  каждый раз начинают с чистой
    os.remove("test_books.db")

os.environ["ADMIN_TOKEN"] = "test-admin-token"
os.environ["READER_TOKEN"] = "test-reader-token"


from main import app  # ваше приложение из main.py

client = TestClient(app)  # «клиент» без сервера

ADMIN = {"x-token": os.environ["ADMIN_TOKEN"]}
READER = {"x-token": os.environ["READER_TOKEN"]}


def test_get_book():
    r = client.get("/books/1")
    assert r.status_code == 200
    assert r.json()["title"] == "Harry Potter"


def test_get_missing_book():
    r = client.get("/books/999")
    assert r.status_code == 404


def test_get_book_wrong_type():
    r = client.get("/books/abc")
    assert r.status_code == 422


def test_create_returns_201():
    r = client.post("/books", json={"title": "Dune", "author": "Herbert"})
    assert r.status_code == 201


def test_get_no_results():
    r = client.get("/books", params={"author": "Pushkin"})
    assert r.status_code == 200
    assert len(r.json()) == 0


def test_create_no_author_returns_422():
    r = client.post("/books", json={"title": "Dune"})
    assert r.status_code == 422


def test_patch_label_only():
    r = client.post("/books", json={"title": "new_book", "author": "new_author"})
    assert r.status_code == 201
    book_id = r.json()["id"]
    r = client.patch("/books/" + f"{book_id}", json={"title": "Title was changed"})
    result_patch = r.json()
    assert result_patch["author"] == "new_author"
    print(result_patch["title"])


def test_delete_without_token_returns_401():
    book_id = client.post("/books", json={"title": "Tmp", "author": "Me"}).json()["id"]
    r = client.delete(f"/books/{book_id}")
    assert r.status_code == 401

def test_delete_as_reader_returns_403():
    book_id = client.post("/books", json={"title": "Tmp", "author": "Me"}).json()["id"]
    r = client.delete(f"/books/{book_id}",   headers=READER)
    assert r.status_code == 403
    r2 = client.get(f"/books/{book_id}")
    assert r2.status_code == 200

def test_double_delete_returns_204_and_404_as_admin():
    book_id = client.post("/books", json={"title": "Tmp", "author": "Me"}).json()["id"]
    r = client.delete(f"/books/{book_id}", headers=ADMIN)
    assert r.status_code == 204
    r2 = client.delete(f"/books/{book_id}", headers=ADMIN)
    assert r2.status_code == 404


def test_put_full_change_returns_200():
    book_id = client.post("/books", json={"title": "Tmp put_full_test", "author": "It is  put_full_test"}).json()["id"]

    r = client.put(f"/books/{book_id}", json={"title": "new_book", "author": "new_author"})
    assert r.status_code == 200
    r2 = client.get(f"/books/{book_id}")
    result_put = r2.json()
    assert result_put["title"] == "new_book"
    assert result_put["author"] == "new_author"


def test_put_no_author_returns_422():
    book_id = client.post("/books", json={"title": "Tmp put_full_test", "author": "It is  put_full_test"}).json()["id"]

    before_changes = client.get(f"/books/{book_id}")
    results_before_changes = before_changes.json()
    before_changes_title = results_before_changes["title"]
    before_changes_author = results_before_changes["author"]

    r = client.put(f"/books/{book_id}", json={"title": "new_book"})
    assert r.status_code == 422
    r2 = client.get(f"/books/{book_id}")
    result_put = r2.json()
    assert result_put["title"] == before_changes_title
    assert result_put["author"] == before_changes_author

##kjgkuh


def test_get_author_rowling_returns_200() -> None:
    r = client.get("/books", params={"author": "Rowling"}, timeout=5)
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_authors_counts_books() -> None:
    r = client.post("/books", json={"title": "Tmp group 1", "author": "Group Test"})
    r2 = client.post("/books", json={"title": "Tmp group 2", "author": "Group Test"})
    r3 = client.get("/authors")
    assert r3.status_code == 200

    counts = {a["author"]: a["books_amount"] for a in r3.json()}
    assert counts["Group Test"] == 2



def test_authors_min_books_filters_groups() -> None:
    r = client.get("/authors", params={"min_books": 2})
    assert r.status_code == 200
    result_put = r.json()
    for author in result_put:
        assert author["books_amount"] >= 2

    assert "Rowling" not in [a["author"] for a in r.json()]


def test_top_author_books() -> None:
    for num in range(1, 6):
        client.post("/books", json={"title": f"Tmp {num}", "author": "Top Test"})

    req = client.get("/authors/top/books")
    result_top = req.json()
    assert req.status_code == 200
    assert len(result_top) == 5
    assert all(b["author"] == "Top Test" for b in result_top)


def test_authors_above_average()-> None:
    for num in range(1, 7):
        client.post("/books", json={"title": f"Tmp {num}", "author": "Above Test"})

    req = client.get("/authors/above-average")
 
    assert req.status_code == 200
    counts = {a["author"]: a["books_amount"] for a in req.json()}
    assert counts["Above Test"] == 6
    assert "Rowling" not in counts.keys()