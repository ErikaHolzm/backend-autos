from flask import Blueprint, jsonify, request, current_app
import mysql.connector
from middlewares.roles import token_required, rol_required  # token_required para usuarios, rol_required para admin
from datetime import datetime, date

reservas_bp = Blueprint('reservas_bp', __name__)

# ---------------- Crear reserva (usuarios) con validación ----------------
@reservas_bp.route('/reservas', methods=['POST'])
@token_required
def crear_reserva(usuario):
    try:
        data = request.get_json()
        id_auto = data.get("auto_id")
        fecha_inicio = data.get("fecha_inicio")
        fecha_fin = data.get("fecha_fin")

        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor()

         # ---------------- Validar fechas pasadas ----------------
        fecha_inicio_dt = datetime.strptime(fecha_inicio, "%Y-%m-%d").date()
        fecha_fin_dt = datetime.strptime(fecha_fin, "%Y-%m-%d").date()
        hoy = date.today()

        if fecha_inicio_dt < hoy or fecha_fin_dt < hoy:
            return jsonify({"error": "No se puede reservar con fechas pasadas"}), 400

        # Validar si el auto ya tiene reserva activa que se solape
        cursor.execute("""
            SELECT COUNT(*) 
            FROM reservas
            WHERE id_auto = %s
              AND activo = 1
              AND (
                    (fecha_inicio <= %s AND fecha_fin >= %s)
                 OR (fecha_inicio <= %s AND fecha_fin >= %s)
                 OR (fecha_inicio >= %s AND fecha_fin <= %s)
              )
        """, (id_auto, fecha_inicio, fecha_inicio, fecha_fin, fecha_fin, fecha_inicio, fecha_fin))

        conflicto = cursor.fetchone()[0]
        if conflicto > 0:
            cursor.close()
            conn.close()
            return jsonify({"error": "El auto ya está reservado en esas fechas"}), 400

        # Insertar la reserva
        cursor.execute("""
            INSERT INTO reservas (id_usuario, id_auto, fecha_inicio, fecha_fin, activo)
            VALUES (%s, %s, %s, %s, 1)
        """, (usuario['id'], id_auto, fecha_inicio, fecha_fin))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"msg": "Reserva creada con éxito"}), 201

    except Exception as e:
        print("Error interno:", e)
        return jsonify({"error": str(e)}), 500


# ---------------- Listar reservas propias (usuarios) ----------------
@reservas_bp.route('/reservas', methods=['GET'])
@token_required
def listar_reservas(usuario):
    try:
        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT reservas.id AS id_reserva, reservas.id_auto, reservas.fecha_inicio, reservas.fecha_fin,
                    autos.marca, autos.modelo, autos.ano, autos.precio
            FROM reservas
            JOIN autos ON reservas.id_auto = autos.id
            WHERE reservas.id_usuario=%s AND reservas.activo=1 AND autos.activo=1

        """, (usuario['id'],))

        reservas = cursor.fetchall()
        cursor.close()
        conn.close()

        return jsonify(reservas)

    except Exception as e:
        print("Error interno:", e)
        return jsonify({"error": str(e)}), 500


# ---------------- Cancelar reserva (usuarios, borrado lógico) ----------------
@reservas_bp.route('/reservas/<int:id>', methods=['PUT'])
@token_required
def cancelar_reserva(usuario, id):
    try:
        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE reservas
            SET activo=0
            WHERE id=%s AND id_usuario=%s
        """, (id, usuario['id']))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"msg": "Reserva cancelada con éxito"})

    except Exception as e:
        print("Error interno:", e)
        return jsonify({"error": str(e)}), 500


# ---------------- Listar todas las reservas (solo admin) ----------------
@reservas_bp.route('/reservas/admin', methods=['GET'])
@rol_required(["admin"])
def listar_todas_reservas():
    try:
        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT 
                r.id AS id_reserva,
                u.nombre AS cliente,
                a.marca,
                a.modelo,
                a.ano,
                r.fecha_inicio,
                r.fecha_fin,
                a.precio AS precio_por_dia
            FROM reservas r
            JOIN usuarios u ON r.id_usuario = u.id
            JOIN autos a ON r.id_auto = a.id
            WHERE r.activo = 1
            ORDER BY r.fecha_inicio DESC
        """)

        reservas = cursor.fetchall()
        cursor.close()
        conn.close()

        return jsonify(reservas)

    except Exception as e:
        print("Error interno:", e)
        return jsonify({"error": str(e)}), 500

# ---------------- Historial de reservas propias (usuarios) ----------------
@reservas_bp.route('/reservas/historial', methods=['GET'])
@token_required
def historial_reservas(usuario):
    try:
        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT reservas.id AS id_reserva, reservas.id_auto, reservas.fecha_inicio, reservas.fecha_fin,
                   reservas.activo, autos.marca, autos.modelo, autos.ano, autos.precio
            FROM reservas
            JOIN autos ON reservas.id_auto = autos.id
            WHERE reservas.id_usuario=%s
            ORDER BY reservas.fecha_inicio DESC
        """, (usuario['id'],))

        reservas = cursor.fetchall()
        cursor.close()
        conn.close()

        return jsonify(reservas)

    except Exception as e:
        print("Error interno:", e)
        return jsonify({"error": str(e)}), 500
# ---------------- Historial de reservas (solo admin, con filtros opcionales) ----------------
@reservas_bp.route('/reservas/admin/historial', methods=['GET'])
@rol_required(["admin"])
def historial_todas_reservas():
    try:
        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor(dictionary=True)

        # Leer filtros opcionales desde query params
        auto_id = request.args.get("auto_id")
        fecha_inicio = request.args.get("fecha_inicio")
        fecha_fin = request.args.get("fecha_fin")

        # Consulta base
        query = """
            SELECT reservas.id AS id_reserva, reservas.id_usuario, usuarios.nombre AS usuario,
                   reservas.id_auto, autos.marca, autos.modelo, autos.ano, autos.precio,
                   reservas.fecha_inicio, reservas.fecha_fin, reservas.activo
            FROM reservas
            JOIN usuarios ON reservas.id_usuario = usuarios.id
            JOIN autos ON reservas.id_auto = autos.id
            WHERE 1=1
        """
        params = []

        # Aplicar filtros opcionales
        if auto_id:
            query += " AND reservas.id_auto = %s"
            params.append(auto_id)
        if fecha_inicio:
            query += " AND reservas.fecha_inicio >= %s"
            params.append(fecha_inicio)
        if fecha_fin:
            query += " AND reservas.fecha_fin <= %s"
            params.append(fecha_fin)

        query += " ORDER BY reservas.fecha_inicio DESC"

        cursor.execute(query, tuple(params))
        reservas = cursor.fetchall()
        cursor.close()
        conn.close()

        return jsonify(reservas)

    except Exception as e:
        print("Error interno:", e)
        return jsonify({"error": str(e)}), 500

# ---------------- Simular pago y crear reserva ----------------
@reservas_bp.route('/checkout', methods=['POST'])
@token_required
def checkout(usuario):
    try:
        data = request.get_json()
        auto_id = data.get("auto_id")
        fecha_inicio = data.get("fecha_inicio")
        fecha_fin = data.get("fecha_fin")
        metodo_pago = data.get("metodo_pago")

        if not all([auto_id, fecha_inicio, fecha_fin, metodo_pago]):
            return jsonify({"error": "Faltan datos necesarios"}), 400

        # Conexión a DB
        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor()

        # Insertar reserva simulando pago exitoso
        cursor.execute("""
            INSERT INTO reservas (id_usuario, id_auto, fecha_inicio, fecha_fin, activo)
            VALUES (%s, %s, %s, %s, 1)
        """, (usuario['id'], auto_id, fecha_inicio, fecha_fin))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"msg": "Pago simulado y reserva creada con éxito"}), 201

    except Exception as e:
        print("Error interno:", e)
        return jsonify({"error": str(e)}), 500

