#!/usr/bin/env python3
import xmpp
import paho.mqtt.client as mqtt
import time
import sys

#MQTT and XMPP configs
IP_SERVER = "192.168.1.88"

XMPP_JID = f"bot@{IP_SERVER}"
XMPP_PASS = "bot123"
XMPP_SERVER = IP_SERVER
MQTT_BROKER = IP_SERVER
MQTT_PORT = 8883
MQTT_TOPIC = "xmpp/checkbox"
DEBUG = False

#MQTT connection
mqtt_client = mqtt.Client(
    client_id="xmpp_bridge_bot"
)

try:
    mqtt_client.tls_set(ca_certs="/etc/mosquitto/certs/mosquitto.crt")
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
    mqtt_client.loop_start()
    print(f"Conectado ao broker {MQTT_BROKER}:{MQTT_PORT}")
except Exception as e:
    print(f"Falha ao conectar: {e}")
    sys.exit(1)

#Callback XMPP
def on_message(conn, msg):
    body = msg.getBody()
    sender = str(msg.getFrom())
    if not body:
        return

    body = body.strip().lower()
    print(f"Mensagem de {sender}: {body}")

    payload = "ON" if "on" in body else "OFF" if "off" in body else body
    mqtt_client.publish(MQTT_TOPIC, payload)
    print(f"Publicado: {payload}")

    reply = xmpp.Message(to=sender, body=f"Bot publicou '{payload}' no MQTT")
    conn.send(reply)

#XMPP connection
jid = xmpp.protocol.JID(XMPP_JID)
client = xmpp.Client(jid.getDomain(), debug=[] if not DEBUG else ['always'])


client.connect(server=(XMPP_SERVER, 5222))
client.auth(jid.getNode(), XMPP_PASS, resource=jid.getResource())
print("Conectado e autenticado com sucesso!")
client.RegisterHandler('message', on_message)
client.sendInitPresence()
print("Presença enviada. Aguardando mensagens...")

try:
    while True:
        client.Process(1)
        time.sleep(0.1)
except KeyboardInterrupt:
    print("\nEncerrando...")
finally:
    mqtt_client.loop_stop()
    mqtt_client.disconnect()
    client.disconnect()
    print("Conexões encerradas.")
