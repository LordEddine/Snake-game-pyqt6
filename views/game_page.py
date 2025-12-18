import os
from PyQt6.QtWidgets import QWidget, QFrame, QMessageBox
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QPainter
from PyQt6 import uic
from controllers.game_controller import GameController, Direction


class GameArea(QFrame):
    """
    Zone de dessin pour le jeu Snake
    
    Widget personnalisé qui gère le rendu du jeu.
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.game_controller = None
        # Le style est déjà défini dans le fichier .ui pour l'objet game_area
    
    def set_controller(self, controller):
        """Définit le contrôleur de jeu"""
        self.game_controller = controller
        # Connecter le signal de mise à jour
        if controller:
            controller.game_updated.connect(self.update)
    
    def paintEvent(self, event):
        """Dessine le contenu du jeu"""
        super().paintEvent(event)
        
        if self.game_controller:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            self.game_controller.draw(painter)
            painter.end()


class GamePage(QWidget):
    """
    Page principale du jeu Snake
    
    Gère l'affichage du jeu, les contrôles clavier et les événements.
    """
    
    # Signaux
    back_clicked = pyqtSignal()
    game_finished = pyqtSignal(str, int, int)  # player_name, score, level
    
    def __init__(self):
        super().__init__()
        self.player_name = ""
        self.game_controller = None
        self.setup_ui()
        self.connect_signals()
    
    def setup_ui(self):
        """Configure l'interface utilisateur en chargeant le fichier .ui"""
        ui_path = os.path.join(os.path.dirname(__file__), "..", "ui", "game_page.ui")
        uic.loadUi(ui_path, self)
        
        # Promotion manuelle : remplacer le QFrame générique par notre GameArea personnalisée
        # On récupère le layout parent de game_area
        parent_layout = self.game_layout
        index = parent_layout.indexOf(self.game_area)
        
        # Supprimer l'ancien widget
        old_game_area = self.game_area
        parent_layout.removeWidget(old_game_area)
        old_game_area.deleteLater()
        
        # Créer le nouveau widget personnalisé
        self.game_area = GameArea(self)
        self.game_area.setObjectName("game_area")
        self.game_area.setMinimumSize(400, 400)
        self.game_area.setMaximumSize(400, 400)
        self.game_area.setStyleSheet("background-color: #1a1a2e; border: 2px solid #4a4a6a;")
        
        # L'insérer au même endroit
        parent_layout.insertWidget(index, self.game_area)
        
        # Cacher le bouton rejouer au départ
        self.btn_restart.hide()
    
    def connect_signals(self):
        """Connecte les signaux aux slots"""
        self.btn_back.clicked.connect(self.on_back_clicked)
        self.btn_pause.clicked.connect(self.on_pause_clicked)
        self.btn_restart.clicked.connect(self.on_restart_clicked)
    
    def start_game(self, player_name):
        """
        Démarre une nouvelle partie
        """
        self.player_name = player_name
        self.label_player.setText(f"Joueur: {player_name}")
        self.label_score.setText("Score: 0")
        self.label_level.setText("Niveau: 1")
        
        # Afficher le bouton pause, cacher rejouer
        self.btn_pause.show()
        self.btn_pause.setText("⏸️ Pause")
        self.btn_restart.hide()
        
        # Créer le contrôleur de jeu
        self.game_controller = GameController(self.game_area)
        
        # Connecter les signaux du contrôleur
        self.game_controller.score_changed.connect(self.update_score)
        self.game_controller.level_changed.connect(self.update_level)
        self.game_controller.game_over.connect(self.on_game_over)
        
        # Associer le contrôleur à la zone de jeu
        self.game_area.set_controller(self.game_controller)
        
        # Démarrer le jeu
        self.game_controller.start_game()
        
        # Prendre le focus pour les touches clavier
        self.setFocus()
    
    def keyPressEvent(self, event):
        """Gère les événements clavier"""
        if not self.game_controller:
            return
        
        key = event.key()
        
        direction_map = {
            Qt.Key.Key_Up: Direction.UP,
            Qt.Key.Key_Down: Direction.DOWN,
            Qt.Key.Key_Left: Direction.LEFT,
            Qt.Key.Key_Right: Direction.RIGHT,
            Qt.Key.Key_Z: Direction.UP,
            Qt.Key.Key_W: Direction.UP,
            Qt.Key.Key_S: Direction.DOWN,
            Qt.Key.Key_Q: Direction.LEFT,
            Qt.Key.Key_A: Direction.LEFT,
            Qt.Key.Key_D: Direction.RIGHT,
        }
        
        if key in direction_map:
            self.game_controller.change_direction(direction_map[key])
        elif key == Qt.Key.Key_Space:
            self.on_pause_clicked()
        elif key == Qt.Key.Key_Escape:
            self.on_back_clicked()
    
    def update_score(self, score):
        """Met à jour l'affichage du score"""
        self.label_score.setText(f"Score: {score}")
    
    def update_level(self, level):
        """Met à jour l'affichage du niveau"""
        self.label_level.setText(f"Niveau: {level}")
    
    def on_game_over(self, score, level):
        """Gère la fin de partie"""
        self.btn_pause.hide()
        self.btn_restart.show()
        
        self.label_help.setText(f"💀 Game Over ! Score: {score} - Niveau: {level}")
        self.label_help.setStyleSheet("color: #e74c3c; font-weight: bold;")
        
        self.game_finished.emit(self.player_name, score, level)
    
    def on_pause_clicked(self):
        """Gère le clic sur pause"""
        if self.game_controller:
            self.game_controller.pause()
            
            if self.game_controller.is_paused:
                self.btn_pause.setText("▶️ Reprendre")
                self.label_help.setText("Jeu en pause - Appuyez sur Espace pour continuer")
            else:
                self.btn_pause.setText("⏸️ Pause")
                self.label_help.setText("Utilisez les flèches ⬆️⬇️⬅️➡️ pour diriger le serpent")
                self.setFocus()
    
    def on_restart_clicked(self):
        """Relance une partie avec le même joueur"""
        self.label_help.setText("Utilisez les flèches ⬆️⬇️⬅️➡️ pour diriger le serpent")
        self.label_help.setStyleSheet("color: #888;")
        self.start_game(self.player_name)
    
    def on_back_clicked(self):
        """Gère le retour à l'accueil"""
        if self.game_controller and self.game_controller.is_running:
            self.game_controller.pause()
            
            reply = QMessageBox.question(
                self,
                "Quitter la partie ?",
                "La partie en cours sera perdue. Voulez-vous vraiment quitter ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.game_controller.stop()
                self.back_clicked.emit()
            else:
                self.game_controller.pause()
                self.setFocus()
        else:
            self.back_clicked.emit()
    
    def cleanup(self):
        """Nettoie les ressources"""
        if self.game_controller:
            self.game_controller.stop()
            self.game_controller = None
