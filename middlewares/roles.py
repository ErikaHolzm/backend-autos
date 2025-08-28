# middlewares/roles.py
from functools import wraps
from flask import request, jsonify, current_app, g
import jwt

def _get_token_from_header():
    auth = request.headers.get("Authorization", "")
    parts = auth.split()
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1]
    return None

def rol_required(roles_permitidos):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            token = _get_token_from_header()
            if not token:
                return jsonify({"error": "Token requerido en Authorization: Bearer <token>"}), 401
            try:
                data = jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])
                rol = data.get("rol")
                if not rol:
                    return jsonify({"error": "El token no contiene rol"}), 401

                if rol not in roles_permitidos:
                    return jsonify({"error": "No tienes permisos", "tu_rol": rol}), 403

                # Opcional: dejar a mano algunos datos del usuario para usar en la ruta
                g.user_id = data.get("id")
                g.user_email = data.get("email")
                g.user_rol = rol

            except jwt.ExpiredSignatureError:
                return jsonify({"error": "Token expirado"}), 401
            except jwt.InvalidTokenError:
                return jsonify({"error": "Token inválido"}), 401

            return f(*args, **kwargs)
        return wrapper
    return decorator
def token_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        token = _get_token_from_header()
        if not token:
            return jsonify({"error": "Token requerido en Authorization: Bearer <token>"}), 401
        try:
            data = jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])
            
            # Guardamos info del usuario en g para usar en la ruta
            g.user_id = data.get("id")
            g.user_email = data.get("email")
            g.user_rol = data.get("rol")

        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expirado"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Token inválido"}), 401

        return f(data, *args, **kwargs)
    return wrapper

