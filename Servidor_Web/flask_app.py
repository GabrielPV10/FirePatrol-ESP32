from flask import Flask, render_template, request, jsonify
from datetime import datetime
import pytz 

app = Flask(__name__)

# --- VARIABLES GLOBALES (Esto arregla el error 'historial not defined') ---
historial = [] 
estado_actual = {
    "gas": 0, 
    "fuego": False, 
    "distancia": 0
}

# --- FUNCIÓN PARA HORA DE MÉXICO ---
def obtener_hora_mexico():
    try:
        # Esto requiere que hayas hecho el paso 1 (pip install pytz)
        zona_mx = pytz.timezone('America/Mexico_City')
        hora_mx = datetime.now(zona_mx)
        return hora_mx.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# --- RUTA 1: LA PUERTA PRINCIPAL (Esto arregla el error 'Not Found') ---
@app.route('/')
def index():
    # Muestra la página web
    return render_template('index.html', historial=historial)

# --- RUTA 2: RECIBIR DATOS DEL ROBOT ---
@app.route('/api/actualizar', methods=['POST'])
def recibir_datos():
    global estado_actual
    datos = request.json
    
    estado_actual = datos
    
    # Solo guardamos en historial si hay fuego
    if datos.get('fuego') == True:
        nuevo_evento = {
            "hora": obtener_hora_mexico(),
            "tipo": "INCENDIO DETECTADO",
            "gas": f"{datos.get('gas')}%"
        }
        historial.insert(0, nuevo_evento) 
        
        # Limite de 20 eventos
        if len(historial) > 20:
            historial.pop()
            
    return jsonify({"status": "ok"})

# --- RUTA 3: ENVIAR DATOS A LA WEB (Para el color automático) ---
@app.route('/api/estado', methods=['GET'])
def obtener_estado():
    return jsonify(estado_actual)