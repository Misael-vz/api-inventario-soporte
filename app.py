import sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)

# INICIALIZAR LA BASE DE DATOS 
def crear_tablas():
    conexion = sqlite3.connect('inventario.db')
    cursor = conexion.cursor()


    #TABLAS DE EQUIPOS 

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS equipos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            numero_serie TEXT UNIQUE NOT NULL,
            estado TEXT DEFAULT 'Funcional'
         )
    ''')

    cursor.execute(''' 
         CREATE TABLE IF NOT EXISTS tickets (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              equipo_id INTEGER NOT NULL,
              descripcion TEXT NOT NULL,
              estado_ticket TEXT DEFAULT 'Abierto',
              fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
              FOREIGN KEY (equipo_id) REFERENCES equipos (id)
         )
    ''')

    #GURADANDO CAMBIOS y  CERRAMOS CONEXION

    conexion.commit()
    conexion.close()
    print("Base de datos y tablas creadas exitosamente")


#AUXILIAR PARA CONECTARSE A LA BD
def obtener_conexion():
    conexion = sqlite3.connect('inventario.db')
    #Esto permite acceder a las columnas por su nombre 
    conexion.row_factory = sqlite3.Row
    return conexion

# RUTAS DE LAS API 
@app.route('/', methods=['GET'])
def inicio():
    return jsonify({
        "mensaje": "Bienvenido a la API Gestion de Inventario",
        "estado": "Funcionando correctamente"
    })


#RUTA PARA CREAR EQUIPOS NUEVOS 
@app.route('/equipos',methods=['POST'])
def agregar_equipo():
    #estraer daros que nos encie el cliente 
    datos = request.get_json()
    nombre = datos['nombre']
    numero_serie = datos['numero_serie']
    estado = datos.get('estado', 'Funcional')

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        #se utiliza los signos de interrogacion por seguridad, previen inyecciones sql 
        cursor.execute('INSERT INTO equipos (nombre, numero_serie, estado) VALUES (?,?,?)',
                       (nombre, numero_serie,estado ))
        conexion.commit()
        nuevo_id = cursor.lastrowid
        conexion.close()

        return jsonify({"mensaje":"Equipo registrado exitosamente", "id":nuevo_id}), 201

    except sqlite3.IntegrityError:
        conexion.close()
        return jsonify({"error": "El numero de serie ya existe en el inventario"}), 400

#RUTA PARA VER LOS EQUIPOS 
@app.route('/equipos', methods=['GET'])
def obtener_equipo():
    conexion = obtener_conexion()
    #Traer todo de la tabla 
    equipos = conexion.execute('SELECT * FROM equipos').fetchall()
    conexion.close()

    #Convertimo los dtos de la base de datos a un lista que Flask pueda enviar como JSON
    lista_equipos = []
    for equipo in equipos:
        lista_equipos.append({
            "id": equipo['id'],
            "nombre": equipo['nombre'],
            "numero_serie": equipo['numero_serie'],
            "estado": equipo['estado']
        })
    return jsonify(lista_equipos)

#RUTA PARA CREAR TICKET
@app.route('/tickets', methods=['POST'])
def crear_ticket():
    datos = request.get_json()
    equipo_id = datos['equipo_id']
    descripcion = datos['descripcion']
    estado_ticket = datos.get('estado_ticket', 'Abierto')

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        #Ver si el equipo se encuentra registrado 
        cursor.execute('SELECT id FROM equipos WHERE id = ?', (equipo_id,))
        if cursor.fetchone() is None:
            conexion.close()
            return jsonify({"error": "El equipo especifico no existe"}), 404
        cursor.execute(''' 
         INSERT INTO tickets (equipo_id, descripcion, estado_ticket)
         VALUES (?,?,?)
         ''', (equipo_id,descripcion, estado_ticket))
        
        conexion.commit()
        nuevo_id = cursor.lastrowid
        conexion.close()

        return jsonify({"mensaje":"Ticket de mantenimiento creado", "id": nuevo_id}), 201

    except Exception as e:
        conexion.close()
        return jsonify({"error":str(e)}), 500

#RUTA PARA VER LOS TICKETS 
@app.route('/tickets', methods=['GET'])
def obtener_tickets():
    conexion = obtener_conexion()
    tickets = conexion.execute('SELECT * FROM tickets').fetchall()
    conexion.close()

    lista_tickets = []
    for ticket in tickets:
        lista_tickets.append({
            "id": ticket['id'],
            "equipo_id":ticket['equipo_id'],
            "descripcion": ticket['descripcion'],
            "estado_ticket":ticket['estado_ticket'],
            "fecha_creacion": ticket['fecha_creacion']
        })
    return jsonify(lista_tickets)


if __name__ == '__main__':
    crear_tablas()
    app.run(host='0.0.0.0', port=5000, debug=True)

    