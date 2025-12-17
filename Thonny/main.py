import machine
import network
import time
import urequests
import json 
import random 
from machine import Pin, PWM, time_pulse_us

ssid = "Mega_2.4G_CEAC"
password = "cRSgzaKt"
SERVER_URL = "https://gabilan.pythonanywhere.com"

# --- ACTUADORES ---
buzzer = PWM(Pin(4)); buzzer.duty(0) 
rele_bomba = Pin(13, Pin.OUT); rele_bomba.value(0) 

# --- MOTORES (L298N) ---
IN1 = Pin(26, Pin.OUT); IN2 = Pin(27, Pin.OUT); ENA = PWM(Pin(14), freq=1000)
IN3 = Pin(25, Pin.OUT); IN4 = Pin(12, Pin.OUT); ENB = PWM(Pin(23), freq=1000) 

# Velocidades (Ajusta si va muy rápido)
VEL_AVANCE = 700 
VEL_GIRO = 850 

# --- SENSORES ---
sensor_gas = machine.ADC(machine.Pin(33))
sensor_gas.atten(machine.ADC.ATTN_11DB); sensor_gas.width(machine.ADC.WIDTH_12BIT)

# ¡OJO! Calibra bien los tornillos azules para que detecten rápido
flama_izq = machine.Pin(34, machine.Pin.IN)
flama_der = machine.Pin(32, machine.Pin.IN)

trig = Pin(5, Pin.OUT); echo = Pin(18, Pin.IN)

# ==========================================
# 2. FUNCIONES DE MOVIMIENTO
# ==========================================
def motor_avanzar():
    IN1.value(1); IN2.value(0); ENA.duty(VEL_AVANCE)
    IN3.value(1); IN4.value(0); ENB.duty(VEL_AVANCE)

def motor_parar():
    IN1.value(0); IN2.value(0); ENA.duty(0)
    IN3.value(0); IN4.value(0); ENB.duty(0)

def motor_retroceder():
    IN1.value(0); IN2.value(1); ENA.duty(VEL_AVANCE)
    IN3.value(0); IN4.value(1); ENB.duty(VEL_AVANCE)
    
def motor_girar_derecha(): 
    IN1.value(1); IN2.value(0); ENA.duty(VEL_GIRO)
    IN3.value(0); IN4.value(1); ENB.duty(VEL_GIRO)

def motor_girar_izquierda(): 
    IN1.value(0); IN2.value(0); ENA.duty(VEL_GIRO)
    IN3.value(1); IN4.value(0); ENB.duty(900)

# ==========================================
# 3. FUNCIONES AUXILIARES
# ==========================================
def sonar_sirena_fuego(): buzzer.freq(1000); buzzer.duty(512)
def sonar_alerta_gas(): buzzer.freq(500); buzzer.duty(512)
def silencio(): buzzer.duty(0)

def conectar_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print(f'Conectando a {ssid}...')
        wlan.connect(ssid, password)
        try:
            intentos = 0
            while not wlan.isconnected() and intentos < 5:
                time.sleep(1); intentos += 1
        except: pass
    print('Red:', wlan.ifconfig())

def enviar_datos(fuego, gas, dist, activo):
    url = f"{SERVER_URL}/api/actualizar"
    headers = {'Content-Type': 'application/json'}
    datos = {"gas": round(gas, 1), "fuego": fuego, "distancia": round(dist, 1), "sistema_activo": activo}
    try:
        urequests.post(url, data=json.dumps(datos), headers=headers).close()
    except: pass

# ==========================================
# 4. BUCLE PRINCIPAL
# ==========================================
conectar_wifi()
print("--- FIREBOT V3.0: ROOMBA + ATAQUE ---")
motor_parar()

ultimo_envio = 0
intervalo_wifi = 2 

while True:
    try:
        # --- A. LECTURAS DE SENSORES ---
        # 1. Distancia
        trig.value(0); time.sleep_us(2)
        trig.value(1); time.sleep_us(10); trig.value(0)
        dur = time_pulse_us(echo, 1, 30000) 
        dist_cm = dur / 58.0 if dur > 0 else 100

        # 2. Flama (0 = Fuego, 1 = Nada)
        val_izq = flama_izq.value()
        val_der = flama_der.value()
        hay_fuego = (val_izq == 0) or (val_der == 0)

        # 3. Gas
        gas_raw = sensor_gas.read()
        gas_pct = (gas_raw / 4095) * 100
        hay_gas = gas_pct > 60 

        # --- B. CEREBRO (PRIORIDADES) ---

        # === PRIORIDAD 1: ATAQUE (Fuego detectado y Cerca) ===
        if hay_fuego and dist_cm < 30:
            print(">>> ¡ATAQUE! <<<")
            motor_parar()
            sonar_sirena_fuego()
            
            # ¡DISPARO INMEDIATO!
            rele_bomba.value(1)  
            
            # Reporte WiFi Rápido
            if (time.time() - ultimo_envio) >= intervalo_wifi:
                enviar_datos(True, gas_pct, dist_cm, True)
                ultimo_envio = time.time()

            # APUNTADO (Mientras dispara agua)
            if val_izq == 0 and val_der == 0:
                # Fuego centrado: Bailecito
                motor_girar_derecha(); time.sleep(0.1)
                motor_girar_izquierda(); time.sleep(0.1)
            elif val_izq == 0:
                motor_girar_izquierda(); time.sleep(0.15)
            elif val_der == 0:
                motor_girar_derecha(); time.sleep(0.15)
            
            motor_parar()
            time.sleep(0.1) # Pausa breve para estabilizar

        # === PRIORIDAD 2: EVASIÓN TIPO ROOMBA (Si choca) ===
        elif dist_cm < 25: 
            print(f"Obstáculo a {dist_cm:.1f}cm -> Evasión Aleatoria")
            rele_bomba.value(0)
            silencio()
            
            # 1. Retroceder
            motor_parar()
            motor_retroceder()
            time.sleep(0.4) 
            
            # 2. DECISIÓN: ¿Izquierda o Derecha? (Lanza una moneda)
           # lado = random.choice(['izq', 'der'])
            lado='izq'
            tiempo_giro = random.uniform(0.1, 0.1) # Tiempo entre 0.3 y 0.6 seg
            
            if lado == 'izq':
                motor_girar_izquierda()
            else:
                motor_girar_derecha()
                
            time.sleep(tiempo_giro)
            motor_parar()

        # === PRIORIDAD 3: PERSECUCIÓN (Fuego Lejos) O GAS ===
        elif hay_fuego or hay_gas:
            if hay_gas and not hay_fuego:
                # Solo Gas
                rele_bomba.value(0); sonar_alerta_gas(); motor_parar()
            else:
                # Fuego Lejos -> ACERCARSE
                rele_bomba.value(0)
                sonar_sirena_fuego()
                
                if val_izq == 0 and val_der == 0:
                     motor_avanzar() 
                elif val_izq == 0:
                    motor_girar_izquierda() 
                elif val_der == 0:
                    motor_girar_derecha() 
                time.sleep(0.1)

        # === PRIORIDAD 4: PATRULLAJE NORMAL ===
        else:
            motor_avanzar()
            rele_bomba.value(0)
            silencio()
            
            # WiFi Normal
            if (time.time() - ultimo_envio) >= intervalo_wifi:
                print("Patrullando...")
                enviar_datos(False, gas_pct, dist_cm, False)
                ultimo_envio = time.time()
            
        time.sleep(0.05) 

    except Exception as e:
        print(f"Error crítico: {e}")
        motor_parar()
        rele_bomba.value(0)