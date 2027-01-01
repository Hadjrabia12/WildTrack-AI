# Edge WP3 – Développement et simulation sur ESP32

Ce dossier regroupe les réalisations et les simulations Wokwi effectuées dans le cadre du WP3 du projet WildTrack AI.

## Tâche E2 – FreeRTOS : tâches, Queue, sémaphore et interruption

Cette tâche porte sur l'utilisation de FreeRTOS avec l'ESP32.

Les expérimentations réalisées comprennent :
- La création et l'exécution de plusieurs tâches indépendantes.
- La communication entre tâches à l'aide d'une Queue.
- La synchronisation avec un sémaphore binaire.
- L'utilisation d'une interruption matérielle déclenchée par le capteur PIR.
- L'intégration des mécanismes FreeRTOS avec les trois capteurs dans un programme global.

**Résultat :** les mécanismes ont été testés séparément puis intégrés dans une simulation Wokwi.

## Tâche E3 – Acquisition des capteurs et prétraitement

Cette tâche concerne l'acquisition et le prétraitement des données provenant des trois capteurs avec une carte ESP32 DevKit V1.

Les composants utilisés sont :
- PIR : détection de mouvement.
- LDR : mesure analogique de luminosité, utilisé comme substitut du BH1750 dans Wokwi.
- HC-SR04 : mesure de distance par ultrasons.

Les opérations réalisées comprennent :
- La lecture périodique des trois capteurs.
- La vérification des valeurs acquises.
- Le calcul et la validation de la distance.
- L'ajout d'un horodatage avec `millis()`.
- L'organisation des données au format JSON.

**Résultat :** les trois capteurs ont été testés et les données ont été acquises, vérifiées et organisées au format JSON.

## Simulations Wokwi

Les liens vers les simulations et les tests réalisés sont dans les fichier : 
Tache_1 
Tache_2
Tests_Wokwi

