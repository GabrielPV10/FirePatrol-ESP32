# 🚒 FirePatrol - Robot Bombero Autónomo (ESP32 + Python)

Este proyecto consiste en un robot autónomo capaz de detectar y extinguir fuego, monitoreado en tiempo real a través de una página web.

## 👥 Equipo
* Gabriel Pérez Velazquez
* Vannesa Pérez Avendaño
* Emanuel Trujillo Escobar
* Angel Mauricio Hernandez Ruiz
* Abril Nucamendi Guizar

## 🛠️ Tecnologías Usadas
* **Hardware:** ESP32, Driver L298N, Sensores de Flama (KY-026), Sensor de Gas (MQ-2), Ultrasonico (HC-SR04), rele-Bomba de agua.
* **Software Robot:** MicroPython.
* **Backend Web:** Flask (Python) alojado en PythonAnywhere.
* **Frontend:** HTML5, CSS3, JavaScript (Fetch API).

## ⚙️ Funcionalidades
1. **Modo Ataque:** Detecta fuego a menos de 30cm y activa la bomba de agua automáticamente.
2. **Evasión Inteligente:** Utiliza lógica aleatoria para esquivar obstáculos sin trabarse.
3. **Monitoreo WiFi:** Envía datos de gas, distancia y alertas de fuego a un servidor web.
4. **Dashboard:** Interfaz web que cambia de color (Verde/Rojo) según el estado de emergencia.