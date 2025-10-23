from flask import Blueprint, jsonify, current_app, request
import mysql.connector
from middlewares.roles import rol_required

autos_bp = Blueprint('autos_bp', __name__)

# ---------------- Listar autos activos (usuarios y admin) ----------------
@autos_bp.route('/autos', methods=['GET'])
def listar_autos():
    try:
        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM autos WHERE activo=1")  # solo activos
        autos = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(autos)
    except Exception as e:
        print("Error interno:", e)
        return jsonify({"error": str(e)}), 500


# ---------------- Obtener auto por id (usuarios y admin) ----------------
@autos_bp.route('/autos/<int:id>', methods=['GET'])
def obtener_auto(id):
    try:
        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM autos WHERE id=%s AND activo=1", (id,))
        auto = cursor.fetchone()
        cursor.close()
        conn.close()

        if not auto:
            return jsonify({"error": "Auto no encontrado"}), 404

        return jsonify(auto)

    except Exception as e:
        print("Error interno:", e)
        return jsonify({"error": str(e)}), 500

# ---------------- Crear auto (solo admin) ----------------
@autos_bp.route('/autos', methods=['POST'])
@rol_required(["admin"])
def crear_auto():
    try:
        data = request.get_json()
        marca = data.get("marca")
        modelo = data.get("modelo")
        ano = data.get("ano")
        precio = data.get("precio")

        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO autos (marca, modelo, ano, precio, activo)
            VALUES (%s, %s, %s, %s, 1)
        """, (marca, modelo, ano, precio))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"msg": "Auto creado con éxito"}), 201

    except Exception as e:
        print("Error interno:", e)
        return jsonify({"error": str(e)}), 500

# ---------------- Editar auto (solo admin) ----------------
@autos_bp.route('/autos/<int:id>', methods=['PUT'])
@rol_required(["admin"])
def editar_auto(id):
    try:
        data = request.get_json()
        marca = data.get("marca")
        modelo = data.get("modelo")
        ano = data.get("ano")
        precio = data.get("precio")

        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE autos
            SET marca=%s, modelo=%s, ano=%s, precio=%s
            WHERE id=%s
        """, (marca, modelo, ano, precio, id))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"msg": "Auto actualizado con éxito"})

    except Exception as e:
        print("Error interno:", e)
        return jsonify({"error": str(e)}), 500

# ---------------- Desactivar auto (solo admin, borrado lógico) ----------------
@autos_bp.route('/autos/<int:id>/desactivar', methods=['PUT'])
@rol_required(["admin"])
def desactivar_auto(id):
    try:
        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor()
        cursor.execute("UPDATE autos SET activo=0 WHERE id=%s", (id,))
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"msg": "Auto desactivado con éxito"})

    except Exception as e:
        print("Error interno:", e)
        return jsonify({"error": str(e)}), 500

