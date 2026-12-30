# WP7.2 – Étude comparative des architectures Edge, Fog et Cloud

## 1. Objectif

Cette étude compare les approches Edge, Fog et Cloud dans le système WildTrack AI selon plusieurs critères : performances des modèles de détection, temps de traitement et de communication, fiabilité des échanges MQTT, stockage et synchronisation des modèles.

L'évaluation s'appuie sur les résultats expérimentaux disponibles dans le projet et sur l'analyse des composants logiciels développés.

## 2. Comparaison des modèles d'intelligence artificielle sur Edge

Les modèles ont été évalués sur la tâche de détection d'animaux. Les indicateurs disponibles sont la taille du modèle, la précision mAP50 et le temps moyen d'inférence CPU.

| Modèle | Taille | mAP50 | Inférence CPU |
|---|---:|---:|---:|
| YOLO11n PyTorch | 5,25 Mo | 0,722 | 130,9 ms |
| YOLO11s PyTorch | 18,3 Mo | 0,757 | 347,5 ms |
| YOLO11n ONNX FP32 | 10,18 Mo | 0,734 | 95,4 ms |
| YOLO11n ONNX INT8 | 3,07 Mo | 0,698 | 187,4 ms |

YOLO11s obtient la meilleure valeur mAP50 (0,757), mais présente la taille et le temps d'inférence les plus élevés parmi les modèles comparés.

YOLO11n ONNX FP32 offre un compromis intéressant : 0,734 de mAP50 et 95,4 ms d'inférence CPU. La version INT8 réduit la taille du modèle d'environ 70 % par rapport à FP32, mais sa mAP50 diminue de 0,036 et son temps d'inférence CPU augmente dans les mesures disponibles (187,4 ms contre 95,4 ms).

La quantification INT8 apporte donc un gain de stockage, mais ne garantit pas ici une accélération de l'inférence CPU.

## 3. Évaluation des communications Edge–Fog

Deux campagnes de mesure ont été réalisées avec 100 échanges MQTT requête-réponse chacune. Les réponses Fog ont été reçues avec le statut « processed ».

| Configuration | Nombre d'échanges traités | RTT moyen |
|---|---:|---:|
| Edge–Fog local | 100/100 | 47,11 ms |
| Edge–Fog distribué via Tailscale | 100/100 | 258,94 ms |

Aucune valeur RTT n'est manquante dans les deux campagnes.

Le temps moyen mesuré en configuration distribuée est supérieur à celui de la configuration locale. Cette différence est cohérente avec l'ajout des délais liés à la communication entre machines et au réseau. Ces RTT correspondent à des échanges applicatifs MQTT incluant le traitement de la requête par Fog ; ils ne représentent ni une mesure ICMP pure ni le seul temps d'inférence du modèle.

## 4. Fiabilité des communications MQTT QoS 1

Une campagne spécifique a évalué la livraison des messages MQTT avec QoS 1.

| Indicateur | Résultat |
|---|---:|
| Messages publiés par Edge | 100 |
| Messages reçus par Fog | 100 |
| PUBACK confirmés | 100 |
| Latence moyenne PUBACK | 216,71 ms |
| Séquences manquantes | 0 |
| Séquences inattendues | 0 |

Les fichiers de résultats Edge et Fog présentent le même identifiant de campagne (Run ID). Les 100 séquences publiées correspondent exactement aux 100 séquences reçues. Aucun message manquant ou inattendu n'a été constaté lors de cette campagne.

La latence PUBACK correspond au délai de confirmation de publication MQTT. Elle doit être distinguée du RTT applicatif Edge–Fog présenté dans la section précédente.

Ces résultats valident le fonctionnement de la transmission QoS 1 dans les conditions de l'essai. Ils ne constituent pas une garantie de livraison dans toutes les conditions réseau possibles.

## 5. Rôle de Fog dans l'architecture

La couche Fog assure l'intermédiaire entre les équipements Edge et les services centralisés.

Les composants disponibles dans le projet permettent notamment :
- la réception des détections YOLO par MQTT ;
- la validation des messages reçus ;
- l'enregistrement des détections dans une base SQLite ;
- la fusion des informations de détection avec les données des capteurs ;
- le calcul d'un niveau de risque LOW, MEDIUM ou HIGH ;
- la génération d'alertes pour les situations classées HIGH.

La fusion des données repose sur une fenêtre temporelle de cinq minutes. Les règles de calcul du risque sont expérimentales et nécessitent une validation complémentaire sur des données réelles représentatives.

Les campagnes RTT et QoS 1 valident les échanges de communication mesurés. Elles ne constituent pas une mesure indépendante des performances de calcul de Fog. Aucun résultat quantifié de consommation CPU, de mémoire ou d'énergie pendant l'inférence Fog n'est disponible dans les mesures présentées ici.

## 6. Rôle de Cloud et synchronisation des modèles

La couche Cloud intervient principalement dans la centralisation et la distribution des ressources du modèle.

Le composant `model_routes.py` définit notamment :
- un endpoint de consultation des métadonnées du modèle ;
- un endpoint de téléchargement du modèle ;
- un endpoint de synchronisation du modèle ;
- un contrôle d'intégrité par empreinte SHA-256 avant le remplacement du fichier local.

Le modèle concerné est `yolo11n_best_cloud.onnx`. Le mécanisme de synchronisation vérifie que le fichier téléchargé correspond à l'empreinte attendue avant de remplacer le modèle local.

L'analyse du code confirme la présence de ce mécanisme logiciel de synchronisation et de contrôle d'intégrité. En revanche, aucune campagne de mesure de latence d'inférence exécutée sur une infrastructure Cloud distante n'est disponible dans les résultats étudiés. Il n'est donc pas possible de comparer quantitativement le temps d'inférence Cloud à celui d'Edge ou de Fog.

## 7. Synthèse comparative

| Critère | Edge | Fog | Cloud |
|---|---|---|---|
| Fonction principale | Acquisition et détection au plus près des données | Réception, stockage, fusion et analyse intermédiaire | Centralisation et distribution des ressources |
| Traitement IA | Détection YOLO et traitement local | Exploitation des détections reçues et fusion avec les capteurs | Stockage et synchronisation des modèles |
| Communication | Publication MQTT vers Fog | Réception et traitement des messages MQTT | Échange avec les services centralisés |
| Mesures disponibles | Taille, mAP50 et inférence CPU des modèles | RTT applicatif et réception QoS 1 ; pas de benchmark d'inférence Fog isolé | Mécanisme logiciel de synchronisation ; pas de benchmark d'inférence distante |
| Atout principal | Réactivité et traitement local | Agrégation des données et réduction de la dépendance au Cloud pour le traitement intermédiaire | Centralisation et gestion des modèles |
| Limite identifiée | Ressources matérielles potentiellement limitées | Dépendance à la connectivité Edge–Fog et règles de risque encore expérimentales | Dépendance au réseau et absence de mesures de performance Cloud dans cette étude |

## 8. Conclusion

Les résultats montrent que l'architecture hybride Edge–Fog–Cloud répond à des rôles complémentaires.

Edge permet l'exécution locale de la détection d'animaux. Parmi les modèles comparés, YOLO11n ONNX FP32 présente le meilleur compromis observé entre mAP50 et temps d'inférence CPU. La version INT8 réduit fortement la taille du fichier, mais présente ici un temps d'inférence supérieur et une mAP50 plus faible.

Fog assure la réception et l'exploitation des données transmises par Edge. Les campagnes réalisées ont obtenu 100 échanges traités sur 100 en local et en configuration distribuée. La campagne QoS 1 a également confirmé la réception des 100 séquences publiées, sans séquence manquante ou inattendue.

Cloud apporte une fonction de centralisation et un mécanisme logiciel de synchronisation des modèles avec vérification SHA-256. Ses performances d'inférence distante n'ont toutefois pas été mesurées dans cette étude.

Ainsi, l'approche hybride permet de combiner traitement local, coordination intermédiaire et gestion centralisée. Les résultats quantitatifs disponibles valident les performances des modèles sur CPU et la fiabilité des échanges MQTT testés. Des mesures complémentaires sur les ressources matérielles, l'énergie et l'inférence Fog et Cloud seraient nécessaires pour établir une comparaison exhaustive des trois niveaux.
