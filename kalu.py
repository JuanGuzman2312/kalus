import os
import time
import paho.mqtt.client as mqtt
from pygame import mixer

# =========================================
# CONFIGURACIÓN DEL BROKER Y PUERTO LOCAL
# =========================================
MQTT_BROKER = "127.0.0.1"  
MQTT_PORT = 1883

# Nombres exactos de tus archivos de audio en la misma carpeta
AUDIO_LLAMA = "llama.mp3"
AUDIO_CONDOR = "condor.mp3"

# Inicializar el motor de audio de pygame
mixer.init()

# =========================================
# FUNCIONES DE EVENTOS MQTT
# =========================================
def on_connect(client, userdata, flags, rc, properties=None):
    """Se ejecuta automáticamente cuando se conecta al Broker."""
    if rc == 0:
        print("\n🟢 Conectado exitosamente al Broker MQTT de Kalu")
        # Suscribirse a los tópicos del Cóndor y la Llama
        client.subscribe("kalu/condor")
        client.subscribe("kalu/llama")
        print("📥 Escuchando eventos de sensores y página web...")
        print("📢 Asegúrate de que Alexa esté conectada por Bluetooth a esta PC.\n")
    else:
        print(f"🔴 Error de conexión al Broker. Código de respuesta: {rc}")

def on_message(client, userdata, msg):
    """Se ejecuta automáticamente cuando llega un mensaje de cualquier tópico suscrito."""
    topic = msg.topic
    payload = msg.payload.decode()
    
    print(f"⏱️ [Evento Detectado] Tópico: {topic} | Mensaje: {payload}")
    
    # --- Lógica para el Cóndor ---
    if topic == "kalu/condor" and payload == "Abrio alas":
        print("🦅 ¡Señal de Cóndor recibida! Reproduciendo audio...")
        if os.path.exists(AUDIO_CONDOR):
            mixer.music.load(AUDIO_CONDOR)
            mixer.music.play()
        else:
            print(f"❌ Error: No se encuentra el archivo '{AUDIO_CONDOR}' en esta carpeta.")
            
    # --- Lógica para la Llama ---
    elif topic == "kalu/llama" and payload == "1":
        print("🦙 ¡Señal de Llama recibida! Reproduciendo audio...")
        if os.path.exists(AUDIO_LLAMA):
            mixer.music.load(AUDIO_LLAMA)
            mixer.music.play()
        else:
            print(f"❌ Error: No se encuentra el archivo '{AUDIO_LLAMA}' en esta carpeta.")

# =========================================
# EJECUCIÓN DEL SCRIPT
# =========================================
if __name__ == "__main__":
    print("====== RECEPTOR DE AUDIO LOCAL MQTT ======")
    print(f"Buscando Broker en: {MQTT_BROKER}:{MQTT_PORT}")
    
    # Configuración del cliente MQTT compatible con versiones paho 1.x y 2.x
    try:
        # Intentar inicialización compatible con la última versión de paho-mqtt (v2.x)
        client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    except AttributeError:
        # Caída en cascada para la versión antigua (v1.x)
        client = mqtt.Client()
        
    client.on_connect = on_connect
    client.on_message = on_message
    
    try:
        # Conexión al servidor local
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        # Bucle infinito para mantener el script escuchando permanentemente
        client.loop_forever()
    except KeyboardInterrupt:
        print("\n🛑 Sistema detenido de manera manual por el usuario.")
    except Exception as e:
        print(f"\n❌ Error crítico de red o Broker no disponible: {e}")