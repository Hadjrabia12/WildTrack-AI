


import paho.mqtt.client as mqtt

# =====================================
# CONFIGURATION DU BROKER PUBLIC
# =====================================

PUBLIC_HOST = "test.mosquitto.org"
PUBLIC_PORT = 1883
PUBLIC_TOPIC = "wildtrack/station01/sensors"

# =====================================
# CONFIGURATION DU BROKER PRIVE
# =====================================

PRIVATE_HOST = "100.94.57.99"
PRIVATE_PORT = 1883

PRIVATE_USER = "wildtrack_user"
PRIVATE_PASSWORD = "nouha1234"

PRIVATE_TOPIC = "wildtrack/station01/sensors"

# =====================================
# CLIENT MQTT PRIVE
# =====================================

private_client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="WildTrack_Passerelle"
)

private_client.username_pw_set(
    PRIVATE_USER,
    PRIVATE_PASSWORD
)

def on_private_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connexion au broker prive reussie !")
    else:
        print("Echec connexion broker prive :", reason_code)

private_client.on_connect = on_private_connect

private_client.connect(PRIVATE_HOST, PRIVATE_PORT, 60)

# =====================================
# RECEPTION DES MESSAGES PUBLICS
# =====================================

def on_public_message(client, userdata, msg):

    message = msg.payload.decode("utf-8")

    print("\nMessage recu de Wokwi :", message)

    # Publication vers le broker prive avec QoS 1
    result = private_client.publish(
        PRIVATE_TOPIC,
        message,
        qos=1
    )

    # Attendre la confirmation de publication
    result.wait_for_publish(timeout=10)

    if result.is_published():
        print("Message transmis et confirme par le broker prive (QoS 1) !")
    else:
        print("Publication non confirmee !")

# =====================================
# CLIENT MQTT PUBLIC
# =====================================

public_client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="WildTrack_Relay_PC"
)

public_client.on_message = on_public_message

public_client.connect(PUBLIC_HOST, PUBLIC_PORT, 60)

public_client.subscribe(
    PUBLIC_TOPIC,
    qos=0
)

# =====================================
# DEMARRAGE DE LA PASSERELLE
# =====================================

print("Passerelle WildTrack demarree...")
print("Broker public :", PUBLIC_HOST)
print("Topic ecoute :", PUBLIC_TOPIC)
print("Broker prive :", PRIVATE_HOST)
print("Topic destination :", PRIVATE_TOPIC)
print("QoS publication privee : 1")
print("En attente des messages de Wokwi...")

private_client.loop_start()
public_client.loop_forever()
