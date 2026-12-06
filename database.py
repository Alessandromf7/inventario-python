import sqlite3
from pathlib import Path

RUTA_DB = Path(__file__).resolve().parent / "inventario.db"


def obtener_conexion():
    conexion = sqlite3.connect(RUTA_DB)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def inicializar_db():
    conexion = obtener_conexion()

    try:
        with conexion:
            conexion.execute("""
                CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY,
                    nombre TEXT NOT NULL,
                    stock INTEGER NOT NULL CHECK(stock >= 0)
                )
            """)

            conexion.execute("""
                CREATE TABLE IF NOT EXISTS movimientos (
                    id INTEGER PRIMARY KEY,
                    producto_id INTEGER,
                    producto_nombre TEXT NOT NULL,
                    tipo TEXT NOT NULL CHECK(tipo IN ('entrada', 'salida')),
                    cantidad INTEGER NOT NULL CHECK(cantidad > 0),
                    fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (producto_id) REFERENCES productos(id)
                        ON DELETE SET NULL
                )
            """)

            conexion.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS idx_productos_nombre
                ON productos (nombre COLLATE NOCASE)
            """)

    finally:
        conexion.close()