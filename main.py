# main.py - CORRECTION
"""
Snake Game - Application PyQt6
==============================

Un jeu Snake complet avec :
- Interface créée avec Qt Designer (ou en code Python)
- Navigation multi-pages avec QStackedWidget
- Base de données PostgreSQL Neon avec Peewee ORM
- Contrôles clavier pour le gameplay
- Utilisez les emojis pour les boutons : https://emojikeyboard.top/fr/

Auteur: [Nom de l'étudiant]
Date: [Date]
"""

import sys
import os

from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtGui import QIcon

from views.main_window import MainWindow
from database import init_database, close_database


def load_stylesheet(app):
    """
    Charge la feuille de style QSS
    
    Args:
        app: QApplication
    """
    style_path = os.path.join(os.path.dirname(__file__), "resources", "style.qss")
    
    if os.path.exists(style_path):
        with open(style_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
            print("✅ Style chargé")
    else:
        # Style par défaut intégré
        app.setStyleSheet(DEFAULT_STYLE)
        print("ℹ️ Style par défaut utilisé")


def main():
    """Point d'entrée principal de l'application"""
    
    # Initialiser la base de données
    print("=" * 50)
    print("🐍 Snake Game - Démarrage")
    print("=" * 50)
    
    if not init_database():
        print("❌ Impossible d'initialiser la base de données")
        # Continuer quand même, les scores ne seront pas sauvegardés
    
    # Créer l'application Qt
    app = QApplication(sys.argv)
    app.setApplicationName("Snake Game")
    app.setOrganizationName("USTO")
    
    # Charger le style
    load_stylesheet(app)
    
    # Créer et afficher la fenêtre principale
    window = MainWindow()
    window.show()
    
    print("✅ Application démarrée")
    print("=" * 50)
    
    # Lancer la boucle événementielle
    exit_code = app.exec()
    
    # Fermer proprement la base de données
    close_database()
    
    print("=" * 50)
    print("👋 Au revoir !")
    print("=" * 50)
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
