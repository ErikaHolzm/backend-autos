from flask import Blueprint, request, jsonify, current_app
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
from datetime import datetime, timedelta, timezone
from functools import wraps
from middlewares.roles import rol_required

# ✅ Definir el blueprint ANTES de usarlo
usuarios_bp = Blueprint('usuarios_bp', __name__)


# ---------------------
# Middleware para verificar token
# ---------------------
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        # Revisar si viene en Authorization: Bearer <token>
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]

        # Revisar si viene en x-access-token
        if not token:
            token = request.headers.get("x-access-token")

        if not token:
            return jsonify({"error": "Token faltante"}), 401

        try:
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
            kwargs['current_user'] = data
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expirado"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Token inválido"}), 401

        return f(*args, **kwargs)
    return decorated


# ---------------------
# Registrar usuario
# ---------------------
@usuarios_bp.route('/usuarios', methods=['POST'])
def agregar_usuario():
    data = request.get_json()
    nombre = data.get('nombre')
    email = data.get('email')
    contrasena = data.get('contrasena')

    if not contrasena or len(contrasena) < 10:
        return jsonify({"error": "La contraseña debe tener al menos 10 caracteres"}), 400

    contrasena_hash = generate_password_hash(contrasena)

    try:
        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nombre, email, contrasena, rol) VALUES (%s, %s, %s, %s)",
            (nombre, email, contrasena_hash, "cliente")  # por defecto "cliente"
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"mensaje": "Usuario agregado correctamente"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------
# Login con JWT
# ---------------------
@usuarios_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    contrasena = data.get('contrasena')

    try:
        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM usuarios WHERE email = %s", (email,))
        usuario = cursor.fetchone()
        cursor.close()
        conn.close()

        if usuario and check_password_hash(usuario['contrasena'], contrasena):
            payload = {
                "id": usuario['id'],
                "email": usuario['email'],
                "rol": usuario["rol"],
                "exp": datetime.now(timezone.utc) + timedelta(hours=1)
            }
            token = jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm="HS256")

            usuario_sin_contrasena = {
                "id": usuario["id"],
                "nombre": usuario["nombre"],
                "email": usuario["email"],
                "rol": usuario["rol"]
            }

            return jsonify({
                "mensaje": "Login exitoso",
                "usuario": usuario_sin_contrasena,
                "token": token,
                "rol": usuario["rol"]
            })
        else:
            return jsonify({"error": "Email o contraseña incorrectos"}), 401

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------
# Listar usuarios (solo admin)
# ---------------------
@usuarios_bp.route('/usuarios', methods=['GET'])
@rol_required(["admin"])
def listar_usuarios():
    try:
        conn = mysql.connector.connect(
            host=current_app.config['MYSQL_DATABASE_HOST'],
            user=current_app.config['MYSQL_DATABASE_USER'],
            password=current_app.config['MYSQL_DATABASE_PASSWORD'],
            database=current_app.config['MYSQL_DATABASE_DB']
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, nombre, email, rol FROM usuarios")
        usuarios = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(usuarios)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


