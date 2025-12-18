import os
from PyQt6.QtWidgets import QWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QColor
from PyQt6 import uic
from controllers.score_controller import ScoreController


class LeaderboardPage(QWidget):
    """
    Page affichant le tableau des meilleurs scores
    """
    
    # Signaux
    back_clicked = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.connect_signals()
    
    def setup_ui(self):
        """Configure l'interface utilisateur en chargeant le fichier .ui"""
        ui_path = os.path.join(os.path.dirname(__file__), "..", "ui", "leaderboard_page.ui")
        uic.loadUi(ui_path, self)
        
        # Configuration additionnelle du tableau
        self.setup_table()
    
    def setup_table(self):
        """Configure le comportement et le style du tableau des scores"""
        # Style du header
        header = self.table_scores.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        
        # Largeurs fixes
        self.table_scores.setColumnWidth(0, 60)   # Rang
        self.table_scores.setColumnWidth(2, 80)   # Score
        self.table_scores.setColumnWidth(3, 70)   # Niveau
        
        # Comportement
        self.table_scores.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    
    def connect_signals(self):
        """Connecte les signaux aux slots"""
        self.btn_back.clicked.connect(self.back_clicked.emit)
        self.btn_refresh.clicked.connect(self.load_scores)
    
    def load_scores(self):
        """Charge les scores depuis la base de données"""
        # Récupérer les scores
        scores = ScoreController.get_leaderboard(limit=15)
        
        # Vider le tableau
        self.table_scores.setRowCount(0)
        
        if not scores:
            # Aucun score, afficher un message
            self.table_scores.setRowCount(1)
            item = QTableWidgetItem("Aucun score enregistré")
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table_scores.setItem(0, 0, item)
            self.table_scores.setSpan(0, 0, 1, 5)
            return
        
        # Remplir le tableau
        self.table_scores.setRowCount(len(scores))
        
        for row, score_data in enumerate(scores):
            # Rang avec médaille pour le top 3
            rank_text = self.get_rank_display(score_data['rank'])
            rank_item = QTableWidgetItem(rank_text)
            rank_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Joueur
            player_item = QTableWidgetItem(score_data['player_name'])
            
            # Score
            score_item = QTableWidgetItem(str(score_data['score']))
            score_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Niveau
            level_item = QTableWidgetItem(str(score_data['level']))
            level_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Date
            date_item = QTableWidgetItem(score_data['date'])
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Colorer les lignes du top 3
            if score_data['rank'] <= 3:
                color = self.get_rank_color(score_data['rank'])
                for item in [rank_item, player_item, score_item, level_item, date_item]:
                    item.setBackground(color)
            
            # Ajouter les items
            self.table_scores.setItem(row, 0, rank_item)
            self.table_scores.setItem(row, 1, player_item)
            self.table_scores.setItem(row, 2, score_item)
            self.table_scores.setItem(row, 3, level_item)
            self.table_scores.setItem(row, 4, date_item)
    
    def get_rank_display(self, rank):
        """Retourne l'affichage du rang avec médaille"""
        medals = {1: "🥇", 2: "🥈", 3: "🥉"}
        return medals.get(rank, str(rank))
    
    def get_rank_color(self, rank):
        """Retourne la couleur de fond pour le rang"""
        colors = {
            1: QColor(255, 215, 0, 50),    # Or
            2: QColor(192, 192, 192, 50),  # Argent
            3: QColor(205, 127, 50, 50),   # Bronze
        }
        return colors.get(rank, QColor(255, 255, 255, 0))
    
    def highlight_player(self, player_name):
        """
        Met en surbrillance un joueur dans le tableau
        
        Args:
            player_name: Nom du joueur à surligner
        """
        for row in range(self.table_scores.rowCount()):
            item = self.table_scores.item(row, 1)
            if item and item.text() == player_name:
                self.table_scores.selectRow(row)
                self.table_scores.scrollToItem(item)
                break
