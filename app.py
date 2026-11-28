from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from models import Rental

app = Flask(__name__)
rental = Rental()
rental.add("motor", "Honda Beat", "BG 1234 AB", 75000)
rental.add("mobil", "Toyota Avanza", "BG 5678 CD", 350000)


def read_json():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise TypeError("Body harus berupa objek JSON")
    return data


def require_text(data, field):
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise TypeError(f"Field '{field}' wajib diisi dengan teks")
    return value.strip()


def require_positive_int(data, field):
    value = data.get(field)
    # type() dipakai agar true/false tidak dianggap angka
    if type(value) is not int or value <= 0:
        raise TypeError(f"Field '{field}' harus bilangan bulat lebih dari 0")
    return value


def error(message, status):
    return jsonify({"error": message, "status": status}), status


@app.get("/vehicles")
def list_vehicles():
    only_available = request.args.get("available") == "true"
    return jsonify([v.to_dict() for v in rental.all(only_available)])


@app.get("/vehicles/<int:vehicle_id>")
def get_vehicle(vehicle_id):
    return jsonify(rental.get(vehicle_id).to_dict())


@app.post("/vehicles")
def add_vehicle():
    data = read_json()
    kind = require_text(data, "type").lower()
    if kind not in Rental.TYPES:
        raise TypeError("Field 'type' harus 'motor' atau 'mobil'")
    vehicle = rental.add(
        kind,
        require_text(data, "name"),
        require_text(data, "plate"),
        require_positive_int(data, "daily_rate"),
    )
    return jsonify(vehicle.to_dict()), 201


@app.put("/vehicles/<int:vehicle_id>/rent")
def rent_vehicle(vehicle_id):
    vehicle = rental.get(vehicle_id)
    data = read_json()
    renter = require_text(data, "renter")
    days = require_positive_int(data, "days")
    vehicle.rent(renter, days)
    result = vehicle.to_dict()
    result["total_cost"] = vehicle.total_cost(days)
    return jsonify(result)


@app.put("/vehicles/<int:vehicle_id>/return")
def return_vehicle(vehicle_id):
    vehicle = rental.get(vehicle_id)
    cost = vehicle.give_back()
    return jsonify({"message": "Kendaraan dikembalikan", "total_cost": cost})


@app.delete("/vehicles/<int:vehicle_id>")
def delete_vehicle(vehicle_id):
    rental.delete(vehicle_id)
    return jsonify({"message": "Kendaraan dihapus"})


# Error handling terpusat (mekanisme sejenis try-catch)
@app.errorhandler(TypeError)
def bad_request(e):
    return error(str(e), 400)


@app.errorhandler(KeyError)
def not_found(e):
    return error(e.args[0], 404)


@app.errorhandler(ValueError)
def conflict(e):
    return error(str(e), 409)


@app.errorhandler(HTTPException)
def http_error(e):
    return error(e.description, e.code)


@app.errorhandler(Exception)
def server_error(e):
    app.logger.exception(e)
    return error("Terjadi kesalahan pada server", 500)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
