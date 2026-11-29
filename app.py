import sqlite3

conexion = sqlite3.connect("inventario.db")

conexion.execute("""
    CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY,
        nombre TEXT NOT NULL,
        stock INTEGER NOT NULL CHECK(stock >= 0)
    )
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

    with conexion:
        conexion.execute(
            "INSERT INTO productos (nombre, stock) VALUES (?, ?)",
            (nombre, cantidad)
        )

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

    with conexion:
        conexion.execute(
            "UPDATE productos SET stock = ? WHERE id = ?",
            (nuevo_stock, identificador)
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

    with conexion:
        conexion.execute(
            "UPDATE productos SET nombre = ? WHERE id = ?",
            (nuevo_nombre, identificador)
        )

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
        7. Salir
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
                break
            else:
                print("Selecciona una opción del 1 al 7.")
        except ValueError:
            print("Debes ingresar números enteros en los campos numéricos.")


if __name__ == "__main__":
    try:
        main()
    finally:
        conexion.close()