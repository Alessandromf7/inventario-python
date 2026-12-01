import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)


def obtener_conexion():
    conexion = sqlite3.connect("inventario.db")
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


@app.route("/")
def inicio():
    conexion = obtener_conexion()

    try:
        productos = conexion.execute(
            "SELECT id, nombre, stock FROM productos ORDER BY id"
        ).fetchall()
    finally:
        conexion.close()

    return render_template("index.html", productos=productos)

@app.route("/productos/registrar", methods=["POST"])
def registrar_producto():
    nombre = request.form.get("nombre", "").strip()

    try:
        cantidad = int(request.form.get("cantidad", ""))
    except ValueError:
        return "La cantidad debe ser un número entero.", 400

    if not nombre:
        return "El nombre no puede estar vacío.", 400

    if cantidad < 0:
        return "La cantidad no puede ser negativa.", 400

    conexion = obtener_conexion()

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
            return "Ya existe un producto con ese nombre.", 409
        raise

    finally:
        conexion.close()

    return redirect(url_for("inicio"))

@app.route("/productos/<int:identificador>/editar", methods=["GET", "POST"])
def editar_producto(identificador):
    conexion = obtener_conexion()

    try:
        producto = conexion.execute(
            "SELECT id, nombre, stock FROM productos WHERE id = ?",
            (identificador,)
        ).fetchone()

        if producto is None:
            return "Producto no encontrado.", 404

        if request.method == "POST":
            nombre = request.form.get("nombre", "").strip()

            if not nombre:
                return "El nombre no puede estar vacío.", 400

            with conexion:
                conexion.execute(
                    "UPDATE productos SET nombre = ? WHERE id = ?",
                    (nombre, identificador)
                )

            return redirect(url_for("inicio"))

        return render_template("editar.html", producto=producto)

    except sqlite3.IntegrityError as error:
        if error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            return "Ya existe un producto con ese nombre.", 409
        raise

    finally:
        conexion.close()

@app.route("/productos/<int:identificador>/eliminar", methods=["POST"])
def eliminar_producto(identificador):
    conexion = obtener_conexion()

    try:
        with conexion:
            cursor = conexion.execute(
                "DELETE FROM productos WHERE id = ?",
                (identificador,)
            )

            if cursor.rowcount == 0:
                return "Producto no encontrado.", 404

    finally:
        conexion.close()

    return redirect(url_for("inicio"))

@app.route("/productos/<int:identificador>/movimiento", methods=["POST"])
def mover_stock(identificador):
    tipo = request.form.get("tipo", "")

    if tipo not in ("entrada", "salida"):
        return "Tipo de movimiento inválido.", 400

    try:
        cantidad = int(request.form.get("cantidad", ""))
    except ValueError:
        return "La cantidad debe ser un número entero.", 400

    if cantidad <= 0:
        return "La cantidad debe ser mayor que cero.", 400

    conexion = obtener_conexion()

    try:
        with conexion:
            conexion.execute("BEGIN IMMEDIATE")

            producto = conexion.execute(
                "SELECT nombre, stock FROM productos WHERE id = ?",
                (identificador,)
            ).fetchone()

            if producto is None:
                return "Producto no encontrado.", 404

            nombre = producto["nombre"]
            stock = producto["stock"]

            if tipo == "salida" and cantidad > stock:
                return f"Stock insuficiente. Solo hay {stock} unidades.", 409

            nuevo_stock = (
                stock + cantidad if tipo == "entrada"
                else stock - cantidad
            )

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

    finally:
        conexion.close()

    return redirect(url_for("inicio"))

@app.route("/movimientos")
def listar_movimientos():
    conexion = obtener_conexion()

    try:
        movimientos = conexion.execute("""
            SELECT id, producto_nombre, tipo, cantidad,
                   datetime(fecha, 'localtime') AS fecha
            FROM movimientos
            ORDER BY id DESC
        """).fetchall()

    finally:
        conexion.close()

    return render_template(
        "movimientos.html",
        movimientos=movimientos
    )

if __name__ == "__main__":
    app.run(debug=True, port=8000)