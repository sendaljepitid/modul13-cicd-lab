import os
import sqlite3
import pytest
from sync_service import init_db, tambah_transaksi_lokal, sinkronisasi_ke_cloud

TEST_DB = "test_ci_database.db"


@pytest.fixture(autouse=True)
def bersihkan_db_uji():
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)
    init_db(TEST_DB)
    yield
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)


def test_simpan_lokal_status_nol():
    assert tambah_transaksi_lokal("Modul ESP32", 75000, db_path=TEST_DB) is True
    conn = sqlite3.connect(TEST_DB)
    row = conn.execute("SELECT nama_item, harga, synced FROM transaksi").fetchone()
    conn.close()
    assert row == ("Modul ESP32", 75000.0, 1)


def test_tolak_input_tidak_valid():
    with pytest.raises(ValueError):
        tambah_transaksi_lokal("", -1000, db_path=TEST_DB)


def test_sinkronisasi_mengubah_status_satu():
    tambah_transaksi_lokal("Kopi Susu", 18000, db_path=TEST_DB)
    terkirim = sinkronisasi_ke_cloud(db_path=TEST_DB)
    assert terkirim == 1

    conn = sqlite3.connect(TEST_DB)
    status = conn.execute("SELECT synced FROM transaksi WHERE id = 1").fetchone()[0]
    conn.close()
    assert status == 1
