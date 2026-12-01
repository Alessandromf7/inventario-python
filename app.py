import sqlite3

conexion = sqlite3.connect("inventario.db")

conexion.execute("PRAGMA foreign_keys = ON")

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

conexion.commit()


def registrar_producto():
    nombre = input("Nombre del producto: ").strip()

    if not nombre:
        print("El nombre no puede estar vacío.")
        return

    cantidad = int(input("Cantidad inicial: "))

    if cantidad < 0:
        print("La cantidad no puede ser negativa.")
        return

    try:
        with conexion:
            cursor = conexion.execute(
                "INSERT INTO productos (nombre, stock) VALUES (?, ?)",
                (nombre, cantidad)
            )

            identificador = cursor.lastrowid

            if cantidad > 0:
                conexion.execute(
                    """
                    INSERT INTO movimientos
                    (producto_id, producto_nombre, tipo, cantidad)
                    VALUES (?, ?, ?, ?)
                    """,
                    (identificador, nombre, "entrada", cantidad)
                )

    except sqlite3.IntegrityError as error:
        if error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            print("Ya existe un producto con ese nombre.")
            return
        raise

    print("Producto registrado correctamente.")

def listar_productos():
    productos = conexion.execute(
        "SELECT id, nombre, stock FROM productos ORDER BY id"
    ).fetchall()

    if not productos:
        print("Todavía no hay productos registrados.")
        return

    print("\nID | PRODUCTO | STOCK")
    for identificador, nombre, stock in productos:
        print(f"{identificador} | {nombre} | {stock}")


def mover_stock(es_entrada):
    identificador = int(input("ID del producto: "))

    producto = conexion.execute(
        "SELECT nombre, stock FROM productos WHERE id = ?",
        (identificador,)
    ).fetchone()

    if producto is None:
        print("No existe un producto con ese ID.")
        return

    nombre, stock = producto
    cantidad = int(input("Cantidad de unidades: "))

    if cantidad <= 0:
        print("La cantidad debe ser mayor que cero.")
        return

    if not es_entrada and cantidad > stock:
        print(f"Stock insuficiente. Solo hay {stock} unidades.")
        return

    nuevo_stock = stock + cantidad if es_entrada else stock - cantidad

    tipo = "entrada" if es_entrada else "salida"

    with conexion:
        conexion.execute(
            "UPDATE productos SET stock = ? WHERE id = ?",
            (nuevo_stock, identificador)
        )

        conexion.execute(
            """
            INSERT INTO movimientos
            (producto_id, producto_nombre, tipo, cantidad)
            VALUES (?, ?, ?, ?)
            """,
            (identificador, nombre, tipo, cantidad)
        )

        print(f"{nombre}: ahora tiene {nuevo_stock} unidades.")

def editar_producto():
    identificador = int(input("ID del producto: "))

    producto = conexion.execute(
        "SELECT nombre FROM productos WHERE id = ?",
        (identificador,)
    ).fetchone()

    if producto is None:
        print("No existe un producto con ese ID.")
        return

    print(f"Nombre actual: {producto[0]}")
    nuevo_nombre = input("Nuevo nombre: ").strip()

    if not nuevo_nombre:
        print("El nombre no puede estar vacío.")
        return

    try:
        with conexion:
            conexion.execute(
                "UPDATE productos SET nombre = ? WHERE id = ?",
                (nuevo_nombre, identificador)
            )

    except sqlite3.IntegrityError as error:
        if error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            print("Ya existe un producto con ese nombre.")
            return
        raise

    print("Producto actualizado correctamente.")
    
def eliminar_producto():
    identificador = int(input("ID del producto: "))

    producto = conexion.execute(
        "SELECT nombre FROM productos WHERE id = ?",
        (identificador,)
    ).fetchone()

    if producto is None:
        print("No existe un producto con ese ID.")
        return

    confirmacion = input(
        f"¿Deseas eliminar {producto[0]}? (s/n): "
    ).strip().lower()

    if confirmacion != "s":
        print("Operación cancelada.")
        return

    with conexion:
        conexion.execute(
            "DELETE FROM productos WHERE id = ?",
            (identificador,)
        )

    print("Producto eliminado correctamente.")
def listar_movimientos():
    movimientos = conexion.execute("""
        SELECT id, producto_nombre, tipo, cantidad,
               datetime(fecha, 'localtime')
        FROM movimientos
        ORDER BY id DESC
    """).fetchall()

    if not movimientos:
        print("Todavía no hay movimientos registrados.")
        return

    print("\nID | PRODUCTO | TIPO | CANTIDAD | FECHA")

    for identificador, nombre, tipo, cantidad, fecha in movimientos:
        print(f"{identificador} | {nombre} | {tipo} | {cantidad} | {fecha}")

def main():
    while True:
        print("""
        --- INVENTARIO ---
        1. Registrar producto
        2. Ver productos
        3. Registrar entrada
        4. Registrar salida
        5. Editar producto
        6. Eliminar producto
        7. Ver historial de movimientos
        8. Salir
        """)

        opcion = input("Elige una opción: ").strip()

        try:
            if opcion == "1":
                registrar_producto()
            elif opcion == "2":
                listar_productos()
            elif opcion == "3":
                mover_stock(True)
            elif opcion == "4":
                mover_stock(False)
            elif opcion == "5":
                editar_producto()
            elif opcion == "6":
                eliminar_producto()
            elif opcion == "7":
                listar_movimientos()
            elif opcion == "8":
                break
            else:
                print("Selecciona una opción del 1 al 8.")
        except ValueError:
            print("Debes ingresar números enteros en los campos numéricos.")


if __name__ == "__main__":
    try:
        main()
    finally:
        conexion.close()