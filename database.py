# database.py - CORRECTION
from peewee import *
from datetime import datetime
import os

# ============================================================
# CONFIGURATION NEON
# ============================================================
# Option 1: Utiliser une variable d'environnement (recommandé pour la sécurité)
# DATABASE_URL = os.getenv("DATABASE_URL")

# Option 2: Connection string directe (pour le TP)
# Remplacez par votre propre connection string Neon
DATABASE_URL="*****************************"

# Pour le TP, on peut aussi utiliser SQLite localement
# Décommentez cette ligne pour utiliser SQLite à la place
# db = SqliteDatabase('snake_scores.db')

# Configuration PostgreSQL avec Neon
db = PostgresqlDatabase(
    None  # Sera configuré avec la connection string
)

def configure_database():
    """Configure la connexion à partir de l'URL"""
    from playhouse.db_url import connect
    global db
    
    # Pour le développement local, utiliser SQLite
    if not DATABASE_URL or DATABASE_URL.startswith("postgresql://user:password"):
        print("⚠️  Utilisation de SQLite local (configurez DATABASE_URL pour Neon)")
        db = SqliteDatabase('snake_scores.db')
    else:
        db = connect(DATABASE_URL)
    
    return db


# ============================================================
# MODÈLES
# ============================================================

class BaseModel(Model):
    """Modèle de base pour tous les modèles"""
    class Meta:
        database = db


class Score(BaseModel):
    """Modèle représentant un score de partie"""
    id = AutoField(primary_key=True)
    player_name = CharField(max_length=50, null=False)
    score = IntegerField(default=0)
    level = IntegerField(default=1)
    created_at = DateTimeField(default=datetime.now)
    
    class Meta:
        table_name = 'scores'
        # Trier par score décroissant par défaut
        order_by = ['-score']


# ============================================================
# FONCTIONS UTILITAIRES
# ============================================================

def init_database():
    """Initialise la connexion et crée les tables"""
    global db
    db = configure_database()
    
    # Mettre à jour la référence dans BaseModel
    Score._meta.database = db
    
    try:
        db.connect(reuse_if_open=True)
        db.create_tables([Score], safe=True)
        print("✅ Base de données initialisée avec succès")
        return True
    except Exception as e:
        print(f"❌ Erreur d'initialisation: {e}")
        return False


def close_database():
    """Ferme proprement la connexion"""
    global db
    if db and not db.is_closed():
        db.close()
        print("🔌 Connexion fermée")


def get_top_scores(limit=10):
    """
    Récupère les meilleurs scores
    
    Args:
        limit: Nombre de scores à retourner (défaut: 10)
    
    Returns:
        Liste des scores triés par ordre décroissant
    """
    try:
        return list(
            Score
            .select()
            .order_by(Score.score.desc(), Score.created_at.desc())
            .limit(limit)
        )
    except Exception as e:
        print(f"❌ Erreur lors de la récupération des scores: {e}")
        return []


def save_score(player_name, score, level):
    """
    Enregistre un nouveau score
    
    Args:
        player_name: Nom du joueur
        score: Score obtenu
        level: Niveau atteint
    
    Returns:
        L'objet Score créé ou None en cas d'erreur
    """
    try:
        new_score = Score.create(
            player_name=player_name.strip(),
            score=score,
            level=level,
            created_at=datetime.now()
        )
        print(f"✅ Score sauvegardé: {player_name} - {score} points")
        return new_score
    except Exception as e:
        print(f"❌ Erreur lors de la sauvegarde: {e}")
        return None


def get_player_best_score(player_name):
    """
    Récupère le meilleur score d'un joueur
    
    Args:
        player_name: Nom du joueur
    
    Returns:
        Le meilleur Score du joueur ou None
    """
    try:
        return (
            Score
            .select()
            .where(Score.player_name == player_name)
            .order_by(Score.score.desc())
            .first()
        )
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return None


def get_player_stats(player_name):
    """
    Récupère les statistiques d'un joueur
    
    Returns:
        Dict avec total_games, best_score, average_score
    """
    try:
        from peewee import fn
        
        stats = (
            Score
            .select(
                fn.COUNT(Score.id).alias('total_games'),
                fn.MAX(Score.score).alias('best_score'),
                fn.AVG(Score.score).alias('average_score')
            )
            .where(Score.player_name == player_name)
            .dicts()
            .first()
        )
        return stats or {'total_games': 0, 'best_score': 0, 'average_score': 0}
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return {'total_games': 0, 'best_score': 0, 'average_score': 0}


def delete_all_scores():
    """Supprime tous les scores (pour les tests)"""
    try:
        deleted = Score.delete().execute()
        print(f"🗑️ {deleted} scores supprimés")
        return deleted
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return 0


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":
    # Test de la base de données
    print("=" * 50)
    print("Test de la base de données")
    print("=" * 50)
    
    # Initialiser
    if init_database():
        # Ajouter quelques scores de test
        save_score("Alice", 150, 3)
        save_score("Bob", 200, 4)
        save_score("Charlie", 100, 2)
        
        # Afficher le classement
        print("\n🏆 Top 10 des scores:")
        for i, score in enumerate(get_top_scores(10), 1):
            print(f"  {i}. {score.player_name}: {score.score} pts (Niveau {score.level})")
        
        # Stats d'un joueur
        print("\n📊 Stats de Bob:")
        stats = get_player_stats("Bob")
        print(f"  Parties: {stats['total_games']}")
        print(f"  Meilleur: {stats['best_score']}")
        print(f"  Moyenne: {stats['average_score']:.1f}")
    
    # Fermer
    close_database()
