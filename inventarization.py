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

inventory: list[InventoryItem] = [{"ID": 1, "number": "001", "name": "Item 1", "writtenOff": "False"}] #inventory зберігає список елементів; : list[InventoryItem] підказує аналізатору типів, що це список словників InventoryItem, а = [] створює порожній список.
next_id = 1


@app.route("/inventory", methods=["GET"]) #@app.route(...) прив'язує URL "/inventory" і HTTP-метод "GET" (читання даних) до функції def (оголошення функції) get_inventory, яка виконує return jsonify(inventory) (повертає список у форматі JSON)
def get_inventory():
    return jsonify(inventory)


@app.route("/inventory", methods=["POST"]) # обробляє "POST"-запити (створення запису) на "/inventory"
def add_item():
    global next_id
    data = request.get_json()

    item: InventoryItem = { # створює словник item: бере поточний next_id, читає обов'язкові ключі data["number"] і data["name"], а data.get("writtenOff", "False") безпечно бере "writtenOff" або підставляє "False", якщо ключа немає.
        "ID": next_id,
        "number": data["number"],
        "name": data["name"],
        "writtenOff": data.get("writtenOff", "False")
        
    }
    next_id += 1
    inventory.append(item) # додає новий запис item до списку inventory
    return jsonify(item), 201 #повертає створений запис у JSON і HTTP-код 201 (ресурс створено)


if __name__ == "__main__": #запускають сервер app.run(...) у режимі налагодження (debug=True) лише тоді, коли файл запущено напряму.
    app.run(debug=True) 
