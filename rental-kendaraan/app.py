from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from models import Rental

app = Flask(__name__)
rental = Rental()
rental.tambah("motor", "Honda Beat", 75000)
rental.tambah("mobil", "Toyota Avanza", 350000)


def baca_json():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise TypeError("Body harus berupa objek JSON")
    return data


def wajib_teks(data, field):
    nilai = data.get(field)
    if not isinstance(nilai, str) or not nilai.strip():
        raise TypeError(f"Field '{field}' wajib diisi dengan teks")
    return nilai.strip()


def wajib_angka(data, field):
    nilai = data.get(field)
    # type() dipakai agar true/false tidak dianggap angka
    if type(nilai) is not int or nilai <= 0:
        raise TypeError(f"Field '{field}' harus bilangan bulat lebih dari 0")
    return nilai


def error(pesan, status):
    return jsonify({"error": pesan, "status": status}), status


@app.get("/kendaraan")
def daftar():
    hanya_tersedia = request.args.get("tersedia") == "true"
    return jsonify([k.to_dict() for k in rental.semua(hanya_tersedia)])


@app.get("/kendaraan/<int:id_kendaraan>")
def detail(id_kendaraan):
    return jsonify(rental.cari(id_kendaraan).to_dict())


@app.post("/kendaraan")
def tambah():
    data = baca_json()
    jenis = wajib_teks(data, "jenis").lower()
    if jenis not in Rental.JENIS:
        raise TypeError("Field 'jenis' harus 'motor' atau 'mobil'")
    nama = wajib_teks(data, "nama")
    tarif = wajib_angka(data, "tarif")
    return jsonify(rental.tambah(jenis, nama, tarif).to_dict()), 201


@app.put("/kendaraan/<int:id_kendaraan>/sewa")
def sewa(id_kendaraan):
    kendaraan = rental.cari(id_kendaraan)
    kendaraan.sewa(wajib_teks(baca_json(), "penyewa"))
    return jsonify(kendaraan.to_dict())


@app.put("/kendaraan/<int:id_kendaraan>/kembali")
def kembali(id_kendaraan):
    kendaraan = rental.cari(id_kendaraan)
    hari = wajib_angka(baca_json(), "hari")
    total = kendaraan.kembalikan(hari)
    return jsonify({"nama": kendaraan.nama, "hari": hari, "total_biaya": total})


@app.delete("/kendaraan/<int:id_kendaraan>")
def hapus(id_kendaraan):
    rental.hapus(id_kendaraan)
    return jsonify({"pesan": "Kendaraan dihapus"})


# Error handling terpusat (mekanisme sejenis try-catch)
@app.errorhandler(TypeError)
def input_salah(e):
    return error(str(e), 400)


@app.errorhandler(KeyError)
def tidak_ditemukan(e):
    return error(e.args[0], 404)


@app.errorhandler(ValueError)
def status_bentrok(e):
    return error(str(e), 409)


@app.errorhandler(HTTPException)
def error_http(e):
    return error(e.description, e.code)


@app.errorhandler(Exception)
def error_server(e):
    app.logger.exception(e)
    return error("Terjadi kesalahan pada server", 500)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
