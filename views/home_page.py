import os
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6 import uic


class HomePage(QWidget):
    """
    Page d'accueil du jeu Snake
    
    Permet de saisir le pseudo du joueur et de naviguer
    vers le jeu ou le tableau des scores.
    """
    
    # Signaux émis par la page
    play_clicked = pyqtSignal(str)  # Émet le nom du joueur
    leaderboard_clicked = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.connect_signals()
    
    def setup_ui(self):
        """Configure l'interface utilisateur en chargeant le fichier .ui"""
        # Chemin vers le fichier .ui
        ui_path = os.path.join(os.path.dirname(__file__), "..", "ui", "home_page.ui")
        uic.loadUi(ui_path, self)
        
        # Configuration additionnelle non présente dans le .ui (optionnel)
        self.label_error.setStyleSheet("color: #e74c3c;")
    
    def connect_signals(self):
        """Connecte les signaux aux slots"""
        self.btn_play.clicked.connect(self.on_play_clicked)
        self.btn_leaderboard.clicked.connect(self.leaderboard_clicked.emit)
        
        # Permettre de jouer avec Entrée
        self.input_player_name.returnPressed.connect(self.on_play_clicked)
    
    def on_play_clicked(self):
        """Gère le clic sur le bouton Jouer"""
        player_name = self.input_player_name.text().strip()
        
        if not player_name:
            self.label_error.setText("⚠️ Veuillez entrer un pseudo")
            self.input_player_name.setFocus()
            return
        
        if len(player_name) < 2:
            self.label_error.setText("⚠️ Le pseudo doit faire au moins 2 caractères")
            self.input_player_name.setFocus()
            return
        
        # Pseudo valide, émettre le signal
        self.label_error.clear()
        self.play_clicked.emit(player_name)
    
    def reset(self):
        """Remet la page à son état initial"""
        self.input_player_name.clear()
        self.label_error.clear()
        self.input_player_name.setFocus()
    
    def set_player_name(self, name):
        """Définit le nom du joueur (pour rejouer)"""
        self.input_player_name.setText(name)
