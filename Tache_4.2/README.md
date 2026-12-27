# Tâche 4.2 – Topics, QoS et interface HTTP/REST (E5)

## 1. Objectif
Mettre en place la communication MQTT entre les composants du système WildTrack AI, organiser les topics, justifier les niveaux QoS et développer une interface HTTP/REST.

## 2. Architecture MQTT
La communication utilise :
- Un ESP32 simulé sur Wokwi.
- Un broker MQTT public : `test.mosquitto.org`.
- Une passerelle Python pour recevoir et transférer les messages.
- Un broker Mosquitto privé hébergé sur le PC d'un membre du groupe.

**Topic MQTT utilisé :**
`wildtrack/station01/sensors`

## 3. Gestion du QoS
- ESP32 vers broker public : QoS 0.
- Broker public vers passerelle Python : QoS 0.
- Passerelle Python vers broker privé : QoS 1.

## 4. Passerelle Python
Le fichier `passerelle.py` permet de recevoir les données MQTT du broker public et de les transmettre au broker privé.

## 5. Interface HTTP/REST
Une API développée avec Flask permet de consulter les dernières données des capteurs.

**Endpoint GET :**
`/api/stations/station01/sensors`

## 6. Sécurité
La connexion au broker privé utilise une authentification par identifiant et mot de passe. Tailscale assure la communication sécurisée entre les machines. Une configuration ACL est également mise en place par un membre du groupe.

## 7. Fichiers du projet
- `passerelle.py` : passerelle MQTT.
- `api.py` : interface HTTP/REST avec Flask.
- `requirements.txt` : dépendances Python.
## 9. Simulation Wokwi

La simulation ESP32 utilisée pour tester l'envoi des données des capteurs par MQTT est disponible ici :

**Lien Wokwi :** 
[https://wokwi.com/projects/482752254615908353]
[https://wokwi.com/projects/482741926127355905]

## 8. Résultat
Les tests réalisés ont permis de vérifier la réception des messages MQTT, leur transfert vers le broker privé et la consultation des données à travers l'API Flask.
