from typing import TypedDict
from flask import Flask, jsonify, request
from flask_cors import CORS


class InventoryItem(TypedDict):
    ID: int
    number: str
    name: str
    writtenOff: bool


app = Flask(__name__)
CORS(app)

inventory: list[InventoryItem] = []
next_id = 1
@app.route("/inventory", methods=["GET"])
def get_inventory():
    global next_id
    data = request.get_json()
    item = {
        "ID": next_id,
        "number": data["number"],
        "name": data["name"],
        "writtenOff": data.get("writtenOff", False),
    }
    next_id += 1
    inventory.append(item)
    return jsonify(item), 201