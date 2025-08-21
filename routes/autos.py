from flask import Blueprint, jsonify, current_app
import mysql.connector

autos_bp = Blueprint('autos_bp', __name__)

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
        cursor.execute("SELECT * FROM autos")
        autos = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(autos)
    except Exception as e:
        print("Error interno:", e)
        return jsonify({"error": str(e)}), 500
