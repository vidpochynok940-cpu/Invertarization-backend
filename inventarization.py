from typing import TypedDict
from flask import Flask, jsonify, request
from flask_cors import CORS

class InventoryItem(TypedDict):
    ID: int
    number: str
    name: str 
    writtenOff: str #тому що у фронтенді цей тип даних буде відповідати за вибір трьох значень
    
app = Flask(__name__) #створює об'єкт вебсервера app; __name__ — спеціальна змінна Python з ім'ям поточного модуля, потрібна Flask для пошуку шляхів
CORS(app)

inventory: list[InventoryItem] = [] 

def get_free_id() -> int:
    used_ids = {item["ID"] for item in inventory}
    new_id = 1
    while new_id in used_ids:
        new_id += 1
    return new_id


@app.route("/inventory", methods=["GET"]) #@app.route(...) прив'язує URL "/inventory" і HTTP-метод "GET" (читання даних) до функції def (оголошення функції) get_inventory, яка виконує return jsonify(inventory) (повертає список у форматі JSON)
def get_inventory():
    return jsonify(inventory)


@app.route("/inventory", methods=["POST"]) # обробляє "POST"-запити (створення запису) на "/inventory"
def add_item():
    global next_id
    data = request.get_json()

    item: InventoryItem = { # створює словник item: бере поточний next_id, читає обов'язкові ключі data["number"] і data["name"], а data.get("writtenOff", "False") безпечно бере "writtenOff" або підставляє "False", якщо ключа немає.
        "ID": get_free_id(),
        "number": data["number"],
        "name": data["name"],
        "writtenOff": data.get("writtenOff", "working")
        
    }
    inventory.append(item) # додає новий запис item до списку inventory
    return jsonify(item), 201 #повертає створений запис у JSON і HTTP-код 201 (ресурс створено)


@app.route("/inventory/<int:item_id>", methods=["PUT"])
def update_item(item_id: int):
    data = request.get_json()

    for item in inventory:
        if item["ID"] == item_id:
            item["number"] = data.get("number", item["number"])
            item["name"] = data.get("name", item["name"])
            item["writtenOff"] = data.get("writtenOff", item["writtenOff"])
            return jsonify(item), 200

    return jsonify({"error": "Пристрій не знайдено"}), 404
  
  
@app.route("/inventory/<int:item_id>", methods=["DELETE"])
def delete_item(item_id: int):
    for item in inventory:
        if item["ID"] == item_id:
            inventory.remove(item)
            return "", 204

    return jsonify({"error": "Пристрій не знайдено"}), 404


if __name__ == "__main__": #запускають сервер app.run(...) у режимі налагодження (debug=True) лише тоді, коли файл запущено напряму.
    app.run(debug=True) 
