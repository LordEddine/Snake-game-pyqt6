# views/main_window.py - CORRECTION
from PyQt6.QtWidgets import QMainWindow, QStackedWidget, QMessageBox
from PyQt6.QtCore import Qt
from views.home_page import HomePage
from views.game_page import GamePage
from views.leaderboard_page import LeaderboardPage
from controllers.score_controller import ScoreController


class MainWindow(QMainWindow):
    """
    Fenêtre principale de l'application Snake Game
    
    Gère la navigation entre les différentes pages grâce à un QStackedWidget.
    """
    
    # Index des pages dans le stack
    PAGE_HOME = 0
    PAGE_GAME = 1
    PAGE_LEADERBOARD = 2
    
    def __init__(self):
        super().__init__()
        # Stocker le nom du dernier joueur
        self.last_player_name = ""
        self.setup_window()
        self.setup_pages()
        self.connect_signals()
        
        
    
    def setup_window(self):
        """Configure les propriétés de la fenêtre"""
        self.setWindowTitle("🐍 Snake Game - PyQt6")
        self.setFixedSize(500, 650)
        
        # Centrer la fenêtre
        screen = self.screen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def setup_pages(self):
        """Crée et configure les pages"""
        # Widget empilé pour la navigation
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        
        # Créer les pages
        self.home_page = HomePage()
        self.game_page = GamePage()
        self.leaderboard_page = LeaderboardPage()
        
        # Ajouter les pages au stack (ordre important)
        self.stack.addWidget(self.home_page)       # Index 0
        self.stack.addWidget(self.game_page)       # Index 1
        self.stack.addWidget(self.leaderboard_page)  # Index 2
        
        # Afficher la page d'accueil
        self.show_home()
    
    def connect_signals(self):
        """Connecte les signaux de navigation"""
        # Page d'accueil
        self.home_page.play_clicked.connect(self.on_play_clicked)
        self.home_page.leaderboard_clicked.connect(self.show_leaderboard)
        
        # Page de jeu
        self.game_page.back_clicked.connect(self.show_home)
        self.game_page.game_finished.connect(self.on_game_finished)
        
        # Page leaderboard
        self.leaderboard_page.back_clicked.connect(self.show_home)
    
    # ==================== Navigation ====================
    
    def show_home(self):
        """Affiche la page d'accueil"""
        self.stack.setCurrentIndex(self.PAGE_HOME)
        
        # Préremplir le pseudo si on a joué récemment
        if self.last_player_name:
            self.home_page.set_player_name(self.last_player_name)
    
    def show_game(self, player_name):
        """
        Affiche la page de jeu et démarre une partie
        
        Args:
            player_name: Nom du joueur
        """
        self.last_player_name = player_name
        self.stack.setCurrentIndex(self.PAGE_GAME)
        self.game_page.start_game(player_name)
    
    def show_leaderboard(self):
        """Affiche la page des scores"""
        self.leaderboard_page.load_scores()
        self.stack.setCurrentIndex(self.PAGE_LEADERBOARD)
    
    # ==================== Gestionnaires d'événements ====================
    
    def on_play_clicked(self, player_name):
        """
        Gère le clic sur "Jouer"
        
        Args:
            player_name: Nom du joueur
        """
        self.show_game(player_name)
    
    def on_game_finished(self, player_name, score, level):
        """
        Gère la fin d'une partie
        
        Args:
            player_name: Nom du joueur
            score: Score final
            level: Niveau atteint
        """
        # Sauvegarder le score
        success = ScoreController.save_game_score(player_name, score, level)
        
        if success:
            # Vérifier si c'est un record
            is_record = ScoreController.is_new_high_score(player_name, score)
            rank = ScoreController.get_rank_for_score(score)
            
            # Construire le message
            message = f"Score: {score} points\nNiveau: {level}"
            
            if is_record:
                message = f"🎉 Nouveau record personnel !\n\n{message}"
            
            if rank and rank <= 10:
                message += f"\n\n🏆 Vous êtes #{rank} au classement !"
            
            # Afficher le résultat
            QMessageBox.information(
                self,
                "Partie terminée",
                message
            )
        else:
            QMessageBox.warning(
                self,
                "Erreur",
                "Impossible de sauvegarder le score."
            )
    
    # ==================== Événements de fenêtre ====================
    
    def closeEvent(self, event):
        """Gère la fermeture de la fenêtre"""
        # Nettoyer les ressources du jeu
        self.game_page.cleanup()
        event.accept()
    
    def keyPressEvent(self, event):
        """
        Gère les touches globales (si pas capturées par les pages)
        """
        # Échap pour revenir en arrière
        if event.key() == Qt.Key.Key_Escape:
            current = self.stack.currentIndex()
            if current != self.PAGE_HOME:
                if current == self.PAGE_GAME:
                    self.game_page.on_back_clicked()
                else:
                    self.show_home()
        else:
            super().keyPressEvent(event)