"""
Conexión a la base de datos, en un solo lugar.

Antes cada ruta armaba su propia conexión (15 veces el mismo código). Ahora todas llaman a
get_connection(), así un cambio (otro puerto, conexión cifrada) se hace una sola vez.

Variables de entorno:
- MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DB: las de siempre.
- MYSQL_PORT: el puerto (3306 si no se indica). TiDB Cloud usa 4000.
- MYSQL_SSL=1: conexión cifrada, obligatoria en las bases en la nube como TiDB Cloud.
  En tu compu (XAMPP) no hace falta: dejala vacía.
"""
import os

import certifi
import mysql.connector
from flask import current_app


def get_connection():
    config = current_app.config
    params = {
        "host": config["MYSQL_DATABASE_HOST"],
        "user": config["MYSQL_DATABASE_USER"],
        "password": config["MYSQL_DATABASE_PASSWORD"],
        "database": config["MYSQL_DATABASE_DB"],
        "port": int(os.getenv("MYSQL_PORT") or 3306),
    }
    if (os.getenv("MYSQL_SSL") or "").lower() in ("1", "true", "si", "sí"):
        # Verifica el certificado del servidor con la lista de autoridades de certifi.
        params.update(ssl_ca=certifi.where(), ssl_verify_cert=True, ssl_verify_identity=True)
    return mysql.connector.connect(**params)
