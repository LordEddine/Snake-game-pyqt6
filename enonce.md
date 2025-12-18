# TP Final PyQt6 : Snake Game avec Base de Données Cloud

## Objectifs Pédagogiques

- Créer des interfaces avec **Qt Designer** et les intégrer dans PyQt6
- Implémenter la **navigation multi-pages** avec `QStackedWidget`
- Utiliser **Peewee ORM** avec une base de données **PostgreSQL Neon** (cloud)
- Gérer les **événements clavier** pour contrôler un jeu
- Appliquer le pattern **MVC** (Modèle-Vue-Contrôleur)
- Appliquer les emojis 🐍 🎮 du site : https://emojikeyboard.top/fr/

---

## Durée : 3 heures

---

## Contexte

Vous devez développer un jeu **Snake** complet avec :
1. Une page d'accueil pour saisir le pseudo du joueur
2. Une page de jeu avec contrôle au clavier
3. Une page de tableau des scores (leaderboard)
4. Persistance des scores dans une base de données cloud Neon


---

## Architecture du Projet

```
snake_game/
├── main.py                 # Point d'entrée
├── database.py             # Configuration Peewee + modèles
├── controllers/
│   ├── __init__.py
│   ├── game_controller.py  # Logique du jeu Snake
│   └── score_controller.py # Gestion des scores
├── views/
│   ├── __init__.py
│   ├── main_window.py      # Fenêtre principale (navigation)
│   ├── home_page.py        # Page d'accueil
│   ├── game_page.py        # Page du jeu
│   └── leaderboard_page.py # Page des scores
├── ui/
│   ├── home_page.ui        # Interface Qt Designer
│   ├── game_page.ui
│   └── leaderboard_page.ui
├── resources/
│   └── style.qss           # Feuille de style
└── requirements.txt
```

---

## Partie 1 : Configuration de la Base de Données Neon (30 min)

### 1.1 Créer un compte Neon

1. Aller sur https://neon.tech
2. Créer un compte gratuit
3. Créer un nouveau projet "snake_game"
4. Copier la **connection string** (format : `postgresql://user:password@host/dbname`)

### 1.2 Créer le fichier `database.py`

```python
# database.py
from peewee import *
from playhouse.postgres_ext import PostgresqlExtDatabase
import os
from datetime import datetime

# TODO: Remplacer par votre connection string Neon
DATABASE_URL = "postgresql://user:password@ep-xxx.region.neon.tech/dbname?sslmode=require"

# Configuration de la connexion
db = PostgresqlExtDatabase(
    DATABASE_URL,
    autorollback=True
)

class BaseModel(Model):
    """Modèle de base pour tous les modèles"""
    class Meta:
        database = db

class Score(BaseModel):
    """
    TODO: Définir le modèle Score avec les champs suivants :
    - id : AutoField (clé primaire)
    - player_name : CharField (max 50 caractères, non null)
    - score : IntegerField (défaut 0)
    - level : IntegerField (défaut 1)
    - created_at : DateTimeField (défaut datetime.now)
    """
    pass  # À compléter

def init_database():
    """Initialise la connexion et crée les tables"""
    db.connect()
    db.create_tables([Score], safe=True)
    print("✅ Base de données initialisée")

def close_database():
    """Ferme la connexion"""
    if not db.is_closed():
        db.close()
```

### Questions Partie 1

**Q1.1** Complétez le modèle `Score` avec les champs appropriés.

**Q1.2** Écrivez une fonction `get_top_scores(limit=10)` qui retourne les meilleurs scores triés par ordre décroissant.

**Q1.3** Écrivez une fonction `save_score(player_name, score, level)` qui enregistre un nouveau score.

---

## Partie 2 : Création des Interfaces avec Qt Designer (45 min)

### 2.1 Page d'Accueil (`home_page.ui`)

Créez une interface contenant :
- Un `QLabel` titre "🐍 SNAKE GAME" (objectName: `label_title`)
- Un `QLineEdit` pour le pseudo (objectName: `input_player_name`, placeholder: "Entrez votre pseudo...")
- Un `QPushButton` "Jouer" (objectName: `btn_play`)
- Un `QPushButton` "Voir les scores" (objectName: `btn_leaderboard`)
- Un `QLabel` pour les erreurs (objectName: `label_error`)

**Layout suggéré** : `QVBoxLayout` centré

### 2.2 Page de Jeu (`game_page.ui`)

Créez une interface contenant :
- Un `QLabel` affichant le joueur (objectName: `label_player`)
- Un `QLabel` affichant le score (objectName: `label_score`)
- Un `QLabel` affichant le niveau (objectName: `label_level`)
- Un `QWidget` servant de zone de jeu (objectName: `game_area`, taille fixe: 400x400)
- Un `QPushButton` "Pause" (objectName: `btn_pause`)
- Un `QPushButton` "Retour" (objectName: `btn_back`)

**Layout suggéré** : `QVBoxLayout` avec un `QHBoxLayout` pour les infos en haut

### 2.3 Page Leaderboard (`leaderboard_page.ui`)

Créez une interface contenant :
- Un `QLabel` titre "🏆 Meilleurs Scores" (objectName: `label_title`)
- Un `QTableWidget` pour afficher les scores (objectName: `table_scores`, 4 colonnes: Rang, Joueur, Score, Date)
- Un `QPushButton` "Retour" (objectName: `btn_back`)
- Un `QPushButton` "Actualiser" (objectName: `btn_refresh`)

---

## Partie 3 : Implémentation des Pages (45 min)

### 3.1 Conversion des fichiers .ui

```bash
# Convertir les fichiers .ui en .py
pyuic6 -x ui/home_page.ui -o ui/ui_home_page.py
pyuic6 -x ui/game_page.ui -o ui/ui_game_page.py
pyuic6 -x ui/leaderboard_page.ui -o ui/ui_leaderboard_page.py
```

### 3.2 Page d'Accueil (`views/home_page.py`)

```python
# views/home_page.py
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import pyqtSignal
from ui.ui_home_page import Ui_HomePage

class HomePage(QWidget):
    # Signaux personnalisés
    play_clicked = pyqtSignal(str)  # Émet le nom du joueur
    leaderboard_clicked = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.ui = Ui_HomePage()
        self.ui.setupUi(self)
        
        # TODO: Connecter les signaux des boutons
        # self.ui.btn_play.clicked.connect(...)
        # self.ui.btn_leaderboard.clicked.connect(...)
    
    def on_play_clicked(self):
        """
        TODO: Vérifier que le pseudo n'est pas vide
        - Si vide : afficher un message d'erreur dans label_error
        - Sinon : émettre le signal play_clicked avec le pseudo
        """
        pass
    
    def reset(self):
        """Remet la page à zéro"""
        self.ui.input_player_name.clear()
        self.ui.label_error.clear()
```

### 3.3 Page Leaderboard (`views/leaderboard_page.py`)

```python
# views/leaderboard_page.py
from PyQt6.QtWidgets import QWidget, QTableWidgetItem
from PyQt6.QtCore import pyqtSignal
from ui.ui_leaderboard_page import Ui_LeaderboardPage
from database import get_top_scores

class LeaderboardPage(QWidget):
    back_clicked = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.ui = Ui_LeaderboardPage()
        self.ui.setupUi(self)
        
        # Configuration du tableau
        self.ui.table_scores.setColumnCount(4)
        self.ui.table_scores.setHorizontalHeaderLabels(["Rang", "Joueur", "Score", "Date"])
        
        # TODO: Connecter les boutons
    
    def load_scores(self):
        """
        TODO: Charger les scores depuis la base de données
        - Utiliser get_top_scores(10)
        - Remplir le tableau avec les données
        """
        pass
```

---

## Partie 4 : Logique du Jeu Snake (45 min)

### 4.1 Contrôleur du Jeu (`controllers/game_controller.py`)

```python
# controllers/game_controller.py
from PyQt6.QtCore import QObject, QTimer, pyqtSignal, QRect
from PyQt6.QtGui import QPainter, QColor
from enum import Enum
import random

class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

class GameController(QObject):
    # Signaux
    score_changed = pyqtSignal(int)
    level_changed = pyqtSignal(int)
    game_over = pyqtSignal(int, int)  # score, level
    
    CELL_SIZE = 20
    
    def __init__(self, game_area):
        super().__init__()
        self.game_area = game_area
        self.grid_width = game_area.width() // self.CELL_SIZE
        self.grid_height = game_area.height() // self.CELL_SIZE
        
        # État du jeu
        self.snake = []
        self.direction = Direction.RIGHT
        self.food = None
        self.score = 0
        self.level = 1
        self.is_running = False
        
        # Timer pour la boucle de jeu
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_game)
        
    def start_game(self):
        """
        TODO: Initialiser et démarrer le jeu
        - Réinitialiser le snake au centre (3 segments)
        - Placer la nourriture aléatoirement
        - Réinitialiser score et level
        - Démarrer le timer (vitesse initiale: 150ms)
        """
        pass
    
    def update_game(self):
        """
        TODO: Mettre à jour l'état du jeu à chaque tick
        - Calculer la nouvelle position de la tête
        - Vérifier les collisions (murs, corps)
        - Vérifier si le snake mange la nourriture
        - Mettre à jour le snake
        - Redessiner
        """
        pass
    
    def change_direction(self, new_direction):
        """
        TODO: Changer la direction du snake
        - Empêcher le demi-tour (ex: si va à droite, ne peut pas aller à gauche)
        """
        pass
    
    def spawn_food(self):
        """
        TODO: Placer la nourriture aléatoirement
        - Ne pas placer sur le snake
        """
        pass
    
    def check_collision(self, position):
        """
        TODO: Vérifier si la position cause une collision
        - Avec les murs
        - Avec le corps du snake
        """
        pass
    
    def draw(self, painter):
        """
        TODO: Dessiner le jeu
        - Fond noir
        - Snake en vert
        - Nourriture en rouge
        """
        pass
    
    def pause(self):
        """Met le jeu en pause ou le reprend"""
        if self.is_running:
            self.timer.stop()
            self.is_running = False
        else:
            self.timer.start()
            self.is_running = True
    
    def stop(self):
        """Arrête le jeu"""
        self.timer.stop()
        self.is_running = False
```

### 4.2 Page de Jeu avec Événements Clavier (`views/game_page.py`)

```python
# views/game_page.py
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QPainter
from ui.ui_game_page import Ui_GamePage
from controllers.game_controller import GameController, Direction

class GamePage(QWidget):
    back_clicked = pyqtSignal()
    game_finished = pyqtSignal(str, int, int)  # player_name, score, level
    
    def __init__(self):
        super().__init__()
        self.ui = Ui_GamePage()
        self.ui.setupUi(self)
        
        self.player_name = ""
        self.game_controller = None
        
        # Connecter les boutons
        self.ui.btn_back.clicked.connect(self.on_back)
        self.ui.btn_pause.clicked.connect(self.on_pause)
        
        # Activer la capture des touches clavier
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    
    def start_game(self, player_name):
        """Démarre une nouvelle partie"""
        self.player_name = player_name
        self.ui.label_player.setText(f"Joueur: {player_name}")
        
        # Créer le contrôleur de jeu
        self.game_controller = GameController(self.ui.game_area)
        self.game_controller.score_changed.connect(self.update_score)
        self.game_controller.level_changed.connect(self.update_level)
        self.game_controller.game_over.connect(self.on_game_over)
        
        # Connecter le dessin
        self.ui.game_area.paintEvent = self.paint_game
        
        self.game_controller.start_game()
        self.setFocus()
    
    def keyPressEvent(self, event):
        """
        TODO: Gérer les touches du clavier
        - Flèche haut : Direction.UP
        - Flèche bas : Direction.DOWN
        - Flèche gauche : Direction.LEFT
        - Flèche droite : Direction.RIGHT
        - Espace : Pause
        """
        pass
    
    def paint_game(self, event):
        """Dessine le jeu"""
        if self.game_controller:
            painter = QPainter(self.ui.game_area)
            self.game_controller.draw(painter)
            painter.end()
    
    def update_score(self, score):
        self.ui.label_score.setText(f"Score: {score}")
    
    def update_level(self, level):
        self.ui.label_level.setText(f"Niveau: {level}")
    
    def on_game_over(self, score, level):
        """
        TODO: Gérer la fin de partie
        - Émettre le signal game_finished
        """
        pass
    
    def on_pause(self):
        if self.game_controller:
            self.game_controller.pause()
    
    def on_back(self):
        if self.game_controller:
            self.game_controller.stop()
        self.back_clicked.emit()
```

---

## Partie 5 : Navigation et Assemblage Final (15 min)

### 5.1 Fenêtre Principale (`views/main_window.py`)

```python
# views/main_window.py
from PyQt6.QtWidgets import QMainWindow, QStackedWidget
from views.home_page import HomePage
from views.game_page import GamePage
from views.leaderboard_page import LeaderboardPage
from database import save_score

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🐍 Snake Game")
        self.setFixedSize(500, 600)
        
        # Widget empilé pour la navigation
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        
        # Créer les pages
        self.home_page = HomePage()
        self.game_page = GamePage()
        self.leaderboard_page = LeaderboardPage()
        
        # Ajouter les pages au stack
        self.stack.addWidget(self.home_page)
        self.stack.addWidget(self.game_page)
        self.stack.addWidget(self.leaderboard_page)
        
        # TODO: Connecter les signaux de navigation
        # self.home_page.play_clicked.connect(...)
        # self.home_page.leaderboard_clicked.connect(...)
        # self.game_page.back_clicked.connect(...)
        # self.game_page.game_finished.connect(...)
        # self.leaderboard_page.back_clicked.connect(...)
    
    def show_home(self):
        self.stack.setCurrentWidget(self.home_page)
    
    def show_game(self, player_name):
        self.stack.setCurrentWidget(self.game_page)
        self.game_page.start_game(player_name)
    
    def show_leaderboard(self):
        self.leaderboard_page.load_scores()
        self.stack.setCurrentWidget(self.leaderboard_page)
    
    def on_game_finished(self, player_name, score, level):
        """
        TODO: Sauvegarder le score et afficher le leaderboard
        """
        pass
```

### 5.2 Point d'Entrée (`main.py`)

```python
# main.py
import sys
from PyQt6.QtWidgets import QApplication
from views.main_window import MainWindow
from database import init_database, close_database

def main():
    # Initialiser la base de données
    init_database()
    
    # Créer l'application
    app = QApplication(sys.argv)
    
    # Charger le style
    with open("resources/style.qss", "r") as f:
        app.setStyleSheet(f.read())
    
    # Créer et afficher la fenêtre
    window = MainWindow()
    window.show()
    
    # Lancer l'application
    code = app.exec()
    
    # Fermer la base de données
    close_database()
    
    sys.exit(code)

if __name__ == "__main__":
    main()
```

---

## Barème de Notation (20 points)

| Critère | Points |
|---------|--------|
| **Partie 1** : Base de données Peewee + Neon | 3 pts |
| **Partie 2** : Interfaces Qt Designer | 3 pts |
| **Partie 3** : Intégration des pages et signaux | 4 pts |
| **Partie 4** : Logique du jeu Snake | 6 pts |
| **Partie 5** : Navigation et assemblage | 2 pts |
| **Bonus** : Style QSS soigné | 2 pts |

---

## Indices et Conseils

1. **Pour Neon** : Installez `psycopg2-binary` pour la connexion PostgreSQL
2. **Pour les collisions** : Vérifiez si la nouvelle position est dans la liste du snake
3. **Pour le dessin** : Utilisez `painter.fillRect()` pour dessiner des rectangles
4. **Pour le niveau** : Augmentez la vitesse tous les 5 points (`timer.setInterval(max(50, 150 - level * 10))`)
5. **Débogage** : Testez chaque partie indépendamment avant l'assemblage

---

## Requirements.txt

```
PyQt6>=6.4.0
peewee>=3.16.0
psycopg2-binary>=2.9.0
```

Bonne chance ! 🐍🎮