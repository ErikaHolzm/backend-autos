from flask import Flask
from flask_cors import CORS
import mysql.connector
from routes.usuarios import usuarios_bp  # tu blueprint
from routes.autos import autos_bp
from routes.reservas import reservas_bp
from dotenv import load_dotenv
import os

# Cargar las variables del .env
load_dotenv()
app = Flask(__name__)  # <-- primero creamos la app
CORS(app) 

# Configuración de MySQL sin contraseña
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['MYSQL_DATABASE_HOST'] = os.getenv('MYSQL_HOST')
app.config['MYSQL_DATABASE_USER'] = os.getenv('MYSQL_USER')
app.config['MYSQL_DATABASE_PASSWORD'] = os.getenv('MYSQL_PASSWORD')
app.config['MYSQL_DATABASE_DB'] = os.getenv('MYSQL_DB')


@app.route('/')
def home():
    return "Bienvenido a la API de Autos 🚗. Usa /usuarios o /autos para probar los endpoints."

# Registrar blueprints
app.register_blueprint(usuarios_bp)
app.register_blueprint(autos_bp)
app.register_blueprint(reservas_bp)

if __name__ == '__main__':
    app.run(debug=True)


