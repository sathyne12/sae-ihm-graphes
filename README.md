# SAÉ Graphes & IHM — Néonaure

## Membres de l'équipe
  * **Sathyne Caux**
  * **Robin Facqueur**
  * **Hugo Fournier**

## Contexte

Ce projet s'inscrit dans le cadre d'une Situation d'Apprentissage et d'Évaluation (SAÉ) réalisée en équipe de 3 personnes durant le deuxième semestre de mon BUT Informatique à l'IUT du Littoral Côte d'Opale.

L'objectif était de concevoir une application de bureau interactive en Python reposant sur un algorithme de coloraiton des graphes et la conception d'Interfaces Homme-Machine (IHM). 

Nous avons réalisé Néonaure, un Sudoku revisité et structuré selon une architecture Modèle-Vue-Contrôleur (MVC).

## Livrables attendus
* Une application interactive complète en Python (avec une architecture MVC)
* Un lot de grilles de jeu de difficultés progressives avec aperçus
* Une vidéo publicitaire

## Fonctionnalités principales
* Menu de sélection : Grilles interactives affichant un aperçu visuel avant de lancer une partie
* Importation externe : Possibilité de charger n'importe quelle grille personnalisée au format JSON
* Interface de jeu adaptative :
    * Outils Crayon pour sélectionner la case souhaitée
    * Clavier numérique virtuel qui s'adapte dynamiquement à la taille et aux contraintes du motif
    * Gestion visuelle des erreurs en cas d'irrespect des règles
* Solveur automatique : Un bouton apparaît lorsqu'une partie est en cours pour compléter la grille instantanément

## Installation & Lancement

### Prérequis
* Python 3.10 ou une version supérieure
* La bibliothèque PyQt6

### Étapes d'exécution
1. Cloner le dépôt :
   ```bash
   git clone https://github.com/sathyne12/sae-ihm-graphes.git
   cd sae-ihm-graphes
   ```
2. Installer la bibliothèque PyQt6 si ce n'est pas encore fait :
   ```bash
   pip install PyQt6
   ```
3. Se placer dans le dossier `code` (indispensable pour le chargement des fichiers JSON et des images) et lancer le jeu :
   ```bash
   cd code
   python controller.py
   ```

## Aperçu visuel

### [Vidéo de présentation](https://youtu.be/xWko_6L9-HY?si=PsvZdN31__-AElD3)

### Aperçu de certaines grilles
![Aperçu d'une grille de jeu simple](code/grille1.png)
![Aperçu d'une grille de jeu avancée](code/grille9.png)

## Stack technique & Outils
* Langage : Python
* Interface graphique (IHM) : PyQt6
* Format de données : JSON
* Architecture logicielle : Modèle-Vue-Contrôleur (MVC)
* Outils : Visual Studio Code, GitLab

## Contribution personnelle
* Conception et structuration de l'architecture Modèle-Vue-Contrôleur
* Participation au développement de l'interface graphique avec PyQt6
* Réalisation de la vidéo publicitaire de présentation du jeu
* Coordination de l'équipe, assemblage des modules et tests de validation de l'application