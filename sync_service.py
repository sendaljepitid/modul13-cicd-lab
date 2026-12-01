import sqlite3
import requests

API_URL = "https://jsonplaceholder.typicode.com/todos"


def init_db(db_path="transaksi_lokal.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transaksi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_item TEXT NOT NULL,
            harga REAL NOT NULL,
            synced INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


def tambah_transaksi_lokal(nama_item, harga, db_path="transaksi_lokal.db"):
    if not nama_item or harga <= 0:
        raise ValueError("Nama item wajib diisi dan harga harus lebih dari 0")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO transaksi (nama_item, harga, synced) VALUES (?, ?, 0)",
        (nama_item, harga),
    )
    conn.commit()
    conn.close()
    return True


def sinkronisasi_ke_cloud(db_path="transaksi_lokal.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, nama_item, harga FROM transaksi WHERE synced = 0")
    antrean = cursor.fetchall()

    berhasil = 0
    for item_id, nama, harga in antrean:
        payload = {"title": nama, "harga": harga, "completed": True}
        response = requests.post(API_URL, json=payload, timeout=5)
        if response.status_code in [200, 201]:
            cursor.execute("UPDATE transaksi SET synced = 1 WHERE id = ?", (item_id,))
            conn.commit()
            berhasil += 1

    conn.close()
    return berhasil


if __name__ == "__main__":
    init_db()
    tambah_transaksi_lokal("Paket Data Praktikum", 50000)
    total = sinkronisasi_ke_cloud()
    print(f"Sinkronisasi selesai. Total terkirim: {total}")
