# WP7.2 – Étude comparative Edge, Fog et Cloud

## Contenu du dossier

- rapport_comparatif_wp7_2.md : rapport de l'étude comparative.
- preuves/benchmark_rtt_edge_fog_local.csv : mesures RTT en configuration locale (100 échanges).
- preuves/benchmark_rtt_edge_fog_distributed.csv : mesures RTT en configuration distribuée (100 échanges).
- preuves/benchmark_mqtt_qos1_validation_20261229T234638Z.csv : résultats de publication MQTT QoS 1 côté Edge.
- preuves/qos1_fog_received_20261229_234336.csv : messages reçus et enregistrés côté Fog.
- preuves/synthese_indicateurs_wp7_2.csv : synthèse des indicateurs expérimentaux.

## Résultats principaux

- RTT moyen local : 47,11 ms.
- RTT moyen distribué : 258,94 ms.
- Messages QoS 1 publiés : 100.
- Messages QoS 1 reçus : 100.
- Séquences manquantes : 0.
- Séquences inattendues : 0.

## Périmètre et limites

Les mesures de latence Edge, RTT applicatif Edge-Fog et PUBACK sont présentées séparément.
Les performances d'inférence distante Cloud et les consommations CPU, mémoire et énergie de Fog et Cloud n'ont pas été quantifiées dans cette étude.
