import sqlite3
from typing import TypedDict
from flask import Flask, jsonify, request
from flask_cors import CORS


class InventoryItem(TypedDict):
    ID: int
    number: str
    name: str
    writtenOff: str  # тому що у фронтенді цей тип даних буде відповідати за вибір трьох значень


app = Flask(__name__)  # створює об'єкт вебсервера app
CORS(app)

DB_FILE = "inventory.db"  # дані лежать у файлі, а не в списку в пам'яті


def get_db():  # відкриває з'єднання з базою
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # щоб рядок можна було перетворити на словник
    return conn


def init_db():  # створює таблицю, якщо її ще немає
    with get_db() as conn:
        conn.execute(""" 
            CREATE TABLE IF NOT EXISTS inventory (
                ID INTEGER PRIMARY KEY,        
                number TEXT NOT NULL,
                name TEXT NOT NULL,
                writtenOff TEXT NOT NULL DEFAULT 'working'
            )
        """) # створенна база даних. conn.execute - виконує запит бази даних. опис головного ідентифікатора кожного запису в таблиці inventory. Він об'єднує назву стовпця, тип даних та особливий статус первинного ключа.

# """багаторядковий рядок"""
init_db()  # викликаємо одразу, щоб таблиця існувала за будь-якого способу запуску


@app.route("/inventory", methods=["GET"])
def get_inventory():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM inventory ORDER BY ID").fetchall() #Цей рядок читає всі записи з таблиці inventory у базі inventory.db
    return jsonify([dict(row) for row in rows]) # перетворює список рядків із бази даних на JSON-відповідь і повертає її клієнту (фронтенду) з маршруту GET /inventory


@app.route("/inventory", methods=["POST"])
def add_item():
    data = request.get_json()

    with get_db() as conn:
        cur = conn.execute( #cur = conn.execute(...) — коли потрібен сам курсор і його лічильники
            "INSERT INTO inventory (number, name, writtenOff) VALUES (?, ?, ?)", #? - це плейсхолдери для значень, які будуть передані 
            (data["number"], data["name"], data.get("writtenOff", "working")),
        )
        row = conn.execute(
            "SELECT * FROM inventory WHERE ID = ?", (cur.lastrowid,) #ID останнього доданого рядка
        ).fetchone()
    return jsonify(dict(row)), 201  # повертає створений запис і код 201


@app.route("/inventory/<int:item_id>", methods=["PUT"])
def update_item(item_id: int):
    data = request.get_json()

    with get_db() as conn: 
        row = conn.execute( #коли одразу забирають рядок 
            "SELECT * FROM inventory WHERE ID = ?", (item_id,)
        ).fetchone()

        if row is None:
            return jsonify({"error": "Пристрій не знайдено"}), 404

        conn.execute(
            "UPDATE inventory SET number = ?, name = ?, writtenOff = ? WHERE ID = ?",
            (
                data.get("number", row["number"]),
                data.get("name", row["name"]),
                data.get("writtenOff", row["writtenOff"]),
                item_id,
            ),
        )
        updated = conn.execute(
            "SELECT * FROM inventory WHERE ID = ?", (item_id,)
        ).fetchone()
    return jsonify(dict(updated)), 200


@app.route("/inventory/<int:item_id>", methods=["DELETE"])
def delete_item(item_id: int):
    with get_db() as conn:
        cur = conn.execute("DELETE FROM inventory WHERE ID = ?", (item_id,))

    if cur.rowcount == 0: #скільки рядків зачепив запит
        return jsonify({"error": "Пристрій не знайдено"}), 404
    return "", 204


if __name__ == "__main__":
    app.run(debug=True)