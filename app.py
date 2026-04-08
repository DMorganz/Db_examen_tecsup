from flask import Flask, render_template, request, redirect, url_for
import psycopg2
import os

app = Flask(__name__, template_folder='templates')

# --- CONFIGURACIÓN PARA RENDER ---
# Esto intentará leer la "Internal Database URL" que configuraremos en Render
# Si no la encuentra, usará los datos manuales (PON TUS DATOS AQUÍ)
DB_HOST = os.environ.get('DB_HOST', 'dpg-d7bcgi14tr6s73aiaa5g-a.oregon-postgres.render.com')
DB_NAME = os.environ.get('DB_NAME', 'db_examen_tecsup_u2g2')
DB_USER = os.environ.get('DB_USER', 'db_examen_tecsup_u2g2_user')
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'SbEv9BWQu0M9kD0awI4vtphoOAtzhlGR') # Pon la clave de TU base de datos

def conectar_db():
    try:
        # Priorizamos el uso de DATABASE_URL si existe en Render
        db_url = os.environ.get('DATABASE_URL')
        if db_url:
            conn = psycopg2.connect(db_url)
        else:
            conn = psycopg2.connect(
                dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST)
        return conn
    except psycopg2.Error as e:
        print("Error al conectar a la base de datos:", e)
        return None

def crear_persona(dni, nombre, apellido, direccion, telefono):
    conn = conectar_db()
    if conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO personas (dni, nombre, apellido, direccion, telefono) VALUES (%s, %s, %s, %s, %s)",
                       (dni, nombre, apellido, direccion, telefono))
        conn.commit()
        conn.close()

def obtener_registros():
    conn = conectar_db()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM personas ORDER BY apellido")
        registros = cursor.fetchall()
        conn.close()
        return registros
    return []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/registrar', methods=['POST'])
def registrar():
    dni = request.form['dni']
    nombre = request.form['nombre']
    apellido = request.form['apellido']
    direccion = request.form['direccion']
    telefono = request.form['telefono']
    crear_persona(dni, nombre, apellido, direccion, telefono)
    return redirect(url_for('index'))

@app.route('/administrar')
def administrar():
    registros = obtener_registros()
    return render_template('administrar.html', registros=registros)

@app.route('/eliminar/<dni>', methods=['POST'])
def eliminar_registro(dni):
    conn = conectar_db()
    if conn:
        cursor = conn.cursor()
        # El profesor usa DNI para eliminar según su código
        cursor.execute("DELETE FROM personas WHERE dni = %s", (dni,))
        conn.commit()
        conn.close()
    return redirect(url_for('administrar'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))    
    app.run(host='0.0.0.0', port=port, debug=True)