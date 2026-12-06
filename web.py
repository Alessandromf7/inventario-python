import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash
import os
from database import obtener_conexion, inicializar_db

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or os.urandom(32)

inicializar_db()


@app.route("/")
def inicio():
    busqueda = request.args.get("busqueda", "").strip()
    filtro = request.args.get("filtro", "todos")

    filtros_validos = ("todos", "disponible", "bajo", "agotado")

    if filtro not in filtros_validos:
        filtro = "todos"

    consulta = """
        SELECT id, nombre, stock
        FROM productos
        WHERE 1 = 1
    """

    parametros = []

    if busqueda:
        consulta += " AND instr(LOWER(nombre), LOWER(?)) > 0"
        parametros.append(busqueda)

    if filtro == "disponible":
        consulta += " AND stock > 10"

    elif filtro == "bajo":
        consulta += " AND stock BETWEEN 1 AND 10"

    elif filtro == "agotado":
        consulta += " AND stock = 0"

    consulta += " ORDER BY id"

    conexion = obtener_conexion()

    try:
        productos = conexion.execute(
            consulta, parametros
        ).fetchall()

        estadisticas = conexion.execute("""
            SELECT
                COUNT(*) AS total_productos,
                COALESCE(SUM(stock), 0) AS total_unidades,
                COUNT(CASE
                    WHEN stock BETWEEN 1 AND 10 THEN 1
                END) AS stock_bajo,
                COUNT(CASE
                    WHEN stock = 0 THEN 1
                END) AS agotados
            FROM productos
        """).fetchone()

    finally:
        conexion.close()

    return render_template(
        "index.html",
        productos=productos,
        estadisticas=estadisticas,
        busqueda=busqueda,
        filtro=filtro
    )

@app.route("/productos/registrar", methods=["POST"])
def registrar_producto():
    nombre = request.form.get("nombre", "").strip()

    try:
        cantidad = int(request.form.get("cantidad", ""))
    except ValueError:
        flash("La cantidad debe ser un número entero.", "error")
        return redirect(url_for("inicio"))

    if not nombre:
        flash("El nombre no puede estar vacío.", "error")
        return redirect(url_for("inicio"))

    if cantidad < 0:
        flash("La cantidad no puede ser negativa.", "error")
        return redirect(url_for("inicio"))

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
            flash("Ya existe un producto con ese nombre.", "error")
            return redirect(url_for("inicio"))
        raise

    finally:
        conexion.close()

    flash("Producto registrado correctamente.", "success")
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
            flash("Producto no encontrado.", "error")
            return redirect(url_for("inicio"))

        if request.method == "POST":
            nombre = request.form.get("nombre", "").strip()

            if not nombre:
                flash("El nombre no puede estar vacío.", "error")
                return redirect(
                    url_for("editar_producto", identificador=identificador)
                )

            with conexion:
                conexion.execute(
                    "UPDATE productos SET nombre = ? WHERE id = ?",
                    (nombre, identificador)
                )

            flash("Producto actualizado correctamente.", "success")
            return redirect(url_for("inicio"))

        return render_template("editar.html", producto=producto)

    except sqlite3.IntegrityError as error:
        if error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            flash("Ya existe un producto con ese nombre.", "error")
            return redirect(
                url_for("editar_producto", identificador=identificador)
            )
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
                flash("Producto no encontrado.", "error")
                return redirect(url_for("inicio"))

    finally:
        conexion.close()

    flash("Producto eliminado correctamente.", "success")
    return redirect(url_for("inicio"))

@app.route("/productos/<int:identificador>/movimiento", methods=["POST"])
def mover_stock(identificador):
    tipo = request.form.get("tipo", "")

    if tipo not in ("entrada", "salida"):
        flash("Tipo de movimiento inválido.", "error")
        return redirect(url_for("inicio"))

    try:
        cantidad = int(request.form.get("cantidad", ""))
    except ValueError:
        flash("La cantidad debe ser un número entero.", "error")
        return redirect(url_for("inicio"))

    if cantidad <= 0:
        flash("La cantidad debe ser mayor que cero.", "error")
        return redirect(url_for("inicio"))

    conexion = obtener_conexion()

    try:
        with conexion:
            conexion.execute("BEGIN IMMEDIATE")

            producto = conexion.execute(
                "SELECT nombre, stock FROM productos WHERE id = ?",
                (identificador,)
            ).fetchone()

            if producto is None:
                flash("Producto no encontrado.", "error")
                return redirect(url_for("inicio"))

            nombre = producto["nombre"]
            stock = producto["stock"]

            if tipo == "salida" and cantidad > stock:
                flash(
                    f"Stock insuficiente. Solo hay {stock} unidades.",
                    "error"
                )
                return redirect(url_for("inicio"))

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

    flash(
        f"{tipo.capitalize()} de {cantidad} unidades de {nombre} registrada correctamente.",
        "success"
    )

    return redirect(url_for("inicio"))

@app.route("/movimientos")
def listar_movimientos():
    busqueda = request.args.get("busqueda", "").strip()
    tipo = request.args.get("tipo", "todos")

    if tipo not in ("todos", "entrada", "salida"):
        tipo = "todos"

    consulta = """
        SELECT id, producto_nombre, tipo, cantidad,
               datetime(fecha, 'localtime') AS fecha
        FROM movimientos
        WHERE 1 = 1
    """

    parametros = []

    if busqueda:
        consulta += """
            AND instr(
                LOWER(producto_nombre), LOWER(?)
            ) > 0
        """
        parametros.append(busqueda)

    if tipo != "todos":
        consulta += " AND tipo = ?"
        parametros.append(tipo)

    consulta += " ORDER BY id DESC"

    conexion = obtener_conexion()

    try:
        movimientos = conexion.execute(
            consulta, parametros
        ).fetchall()

    finally:
        conexion.close()

    return render_template(
        "movimientos.html",
        movimientos=movimientos,
        busqueda=busqueda,
        tipo=tipo
    )
@app.route("/ajustes")
def ajustes():
    return render_template("ajustes.html")
if __name__ == "__main__":
    app.run(debug=True, port=8000)