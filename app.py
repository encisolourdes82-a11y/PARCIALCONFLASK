from flask import Flask, jsonify, request
from flask_cors import CORS
import mysql.connector

app = Flask(__name__)
CORS(app)

# ========================================================
# CONEXIÓN A LA BASE DE DATOS
# ========================================================
def obtener_conexion():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="sistema_productos"
    )

# ========================================================
# 1. LOGIN DEL MESERO (POST)
# ========================================================
@app.route('/login', methods=['POST'])
def login():
    datos = request.get_json()
    username = datos.get('usuario')
    password = datos.get('clave')

    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    v_sql = "SELECT * FROM usuario WHERE usuario = %s AND clave = %s"
    cursor.execute(v_sql, (username, password))
    usuario_encontrado = cursor.fetchone()

    cursor.close()
    conexion.close()

    if usuario_encontrado:
        return jsonify({
            "mensaje": "Ingreso exitoso",
            "usuario": usuario_encontrado['usuario']
        }), 200
    else:
        return jsonify({"mensaje": "Usuario o contraseña incorrectos"}), 401

# ========================================================
# 2. BUSCAR PRODUCTO POR CÓDIGO (GET)
# ========================================================
@app.route('/producto/<codigo>', methods=['GET'])
def buscar_por_codigo(codigo):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    v_sql = """
        SELECT p.codigo, p.nombre, p.precio, p.stock, t.nombre AS categoria
        FROM producto p
        JOIN tipo_producto t ON p.tipo_producto_id = t.id
        WHERE p.codigo = %s
    """
    cursor.execute(v_sql, (codigo,))
    producto = cursor.fetchone()

    cursor.close()
    conexion.close()

    if producto:
        return jsonify(producto), 200
    else:
        return jsonify({"mensaje": f"No se encontró el producto con código {codigo}"}), 404

# ========================================================
# 3. BUSCAR PRODUCTOS POR CATEGORÍA (GET)
# ========================================================
@app.route('/productos/categoria/<nombre_categoria>', methods=['GET'])
def buscar_por_categoria(nombre_categoria):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    v_sql = """
        SELECT p.codigo, p.nombre, p.precio, p.stock, t.nombre AS categoria
        FROM producto p
        JOIN tipo_producto t ON p.tipo_producto_id = t.id
        WHERE t.nombre = %s
    """
    cursor.execute(v_sql, (nombre_categoria,))
    lista_productos = cursor.fetchall()

    cursor.close()
    conexion.close()

    if lista_productos:
        return jsonify(lista_productos), 200
    else:
        return jsonify({"mensaje": f"No hay productos en la categoría {nombre_categoria}"}), 404

# ========================================================
# 4. OBTENER TODAS LAS CATEGORÍAS (GET)
# ========================================================
@app.route('/categorias', methods=['GET'])
def obtener_categorias():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    cursor.execute("SELECT * FROM tipo_producto")
    categorias = cursor.fetchall()

    cursor.close()
    conexion.close()

    return jsonify(categorias), 200

# ========================================================
# INICIAR SERVIDOR
# ========================================================
if __name__ == '__main__':
    app.run(debug=True, port=5000)