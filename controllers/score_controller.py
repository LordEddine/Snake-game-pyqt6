# controllers/score_controller.py - CORRECTION
from database import get_top_scores, save_score, get_player_stats, get_player_best_score


class ScoreController:
    """
    Contrôleur pour la gestion des scores
    
    Fait le lien entre l'interface utilisateur et la base de données.
    """
    
    @staticmethod
    def get_leaderboard(limit=10):
        """
        Récupère le classement des meilleurs scores
        
        Args:
            limit: Nombre de scores à récupérer
            
        Returns:
            Liste de dictionnaires avec les infos de score
        """
        scores = get_top_scores(limit)
        
        return [
            {
                'rank': i + 1,
                'player_name': score.player_name,
                'score': score.score,
                'level': score.level,
                'date': score.created_at.strftime("%d/%m/%Y %H:%M")
            }
            for i, score in enumerate(scores)
        ]
    
    @staticmethod
    def save_game_score(player_name, score, level):
        """
        Sauvegarde un score de partie
        
        Args:
            player_name: Nom du joueur
            score: Score obtenu
            level: Niveau atteint
            
        Returns:
            True si sauvegardé avec succès, False sinon
        """
        result = save_score(player_name, score, level)
        return result is not None
    
    @staticmethod
    def get_player_statistics(player_name):
        """
        Récupère les statistiques d'un joueur
        
        Args:
            player_name: Nom du joueur
            
        Returns:
            Dict avec total_games, best_score, average_score
        """
        return get_player_stats(player_name)
    
    @staticmethod
    def is_new_high_score(player_name, score):
        """
        Vérifie si c'est un nouveau record personnel
        
        Args:
            player_name: Nom du joueur
            score: Score à vérifier
            
        Returns:
            True si c'est un nouveau record
        """
        best = get_player_best_score(player_name)
        if best is None:
            return True
        return score > best.score
    
    @staticmethod
    def get_rank_for_score(score):
        """
        Détermine le rang qu'aurait un score dans le classement
        
        Args:
            score: Score à évaluer
            
        Returns:
            Le rang (1 = meilleur), ou None si hors top 100
        """
        top_scores = get_top_scores(100)
        
        for i, s in enumerate(top_scores):
            if score > s.score:
                return i + 1
        
        if len(top_scores) < 100:
            return len(top_scores) + 1
        
        return None
