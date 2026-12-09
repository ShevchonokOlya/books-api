from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()

USERS = {
    "token-anna": {"name": "Anna", "role": "admin"},
    "token-boris": {"name": "Boris", "role": "reader"},
}


def get_user(token):
    user = USERS.get(token)
    if user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user


@app.get("/books")
def list_books(x_token: str | None = Header(default=None)):
    get_user(x_token)
    return ["Dune", "The Hobbit"]


@app.delete("/books/{book_id}")
def delete_book(book_id: int, x_token: str | None = Header(default=None)):
    user = get_user(x_token)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not allowed")
    return {"deleted": book_id}







client = TestClient(app)

# response = client.get("/books")
# print("No token:", response.status_code, response.json())
#
# response = client.get("/books", headers={"x-token": "wrong"})
# print("Wrong token:", response.status_code, response.json())
#
# response = client.get("/books", headers={"x-token": "token-boris"})
# print("Boris reads:", response.status_code, response.json())

response = client.delete("/books/1", headers={"x-token": "token-boris"})
print("Boris delete:", response.status_code, response.json())


response = client.delete("/books/1", headers={"x-token": "token-anna"})
print("Anna delete:", response.status_code, response.json())