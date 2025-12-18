# controllers/game_controller.py - CORRECTION
from PyQt6.QtCore import QObject, QTimer, pyqtSignal, QPoint
from PyQt6.QtGui import QPainter, QColor, QBrush, QPen
from enum import Enum
import random


class Direction(Enum):
    """Directions possibles pour le snake"""
    UP = QPoint(0, -1)
    DOWN = QPoint(0, 1)
    LEFT = QPoint(-1, 0)
    RIGHT = QPoint(1, 0)


class GameController(QObject):
    """
    Contrôleur principal du jeu Snake
    
    Gère la logique du jeu : déplacement du snake, collisions,
    score, niveaux et boucle de jeu.
    """
    
    # Signaux émis par le contrôleur
    score_changed = pyqtSignal(int)
    level_changed = pyqtSignal(int)
    game_over = pyqtSignal(int, int)  # score, level
    game_updated = pyqtSignal()  # Pour demander un rafraîchissement
    
    # Constantes
    CELL_SIZE = 20
    INITIAL_SPEED = 150  # ms entre chaque mouvement
    SPEED_INCREMENT = 10  # Réduction du délai par niveau
    MIN_SPEED = 50  # Vitesse maximale (délai minimum)
    POINTS_PER_FOOD = 10
    POINTS_FOR_LEVEL_UP = 50
    
    def __init__(self, game_area):
        """
        Initialise le contrôleur de jeu
        
        Args:
            game_area: Widget QWidget où le jeu sera dessiné
        """
        super().__init__()
        
        self.game_area = game_area
        
        # Calculer les dimensions de la grille
        self.grid_width = game_area.width() // self.CELL_SIZE
        self.grid_height = game_area.height() // self.CELL_SIZE
        
        # État du jeu
        self.snake = []  # Liste de QPoint, tête en premier
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT  # Pour éviter les demi-tours rapides
        self.food = None
        self.score = 0
        self.level = 1
        self.is_running = False
        self.is_paused = False
        
        # Timer pour la boucle de jeu
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_game)
        
        # Couleurs
        self.color_background = QColor(20, 20, 30)
        self.color_snake_head = QColor(0, 200, 0)
        self.color_snake_body = QColor(0, 150, 0)
        self.color_food = QColor(255, 50, 50)
        self.color_grid = QColor(40, 40, 50)
    
    def start_game(self):
        """Initialise et démarre une nouvelle partie"""
        # Réinitialiser le snake au centre
        center_x = self.grid_width // 2
        center_y = self.grid_height // 2
        
        self.snake = [
            QPoint(center_x, center_y),      # Tête
            QPoint(center_x - 1, center_y),  # Corps
            QPoint(center_x - 2, center_y),  # Queue
        ]
        
        # Réinitialiser l'état
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT
        self.score = 0
        self.level = 1
        self.is_running = True
        self.is_paused = False
        
        # Émettre les signaux initiaux
        self.score_changed.emit(self.score)
        self.level_changed.emit(self.level)
        
        # Placer la première nourriture
        self.spawn_food()
        
        # Démarrer le timer
        self.timer.start(self.INITIAL_SPEED)
        
        # Rafraîchir l'affichage
        self.game_updated.emit()
    
    def update_game(self):
        """
        Met à jour l'état du jeu à chaque tick du timer
        
        Cette méthode est appelée périodiquement par le timer.
        Elle gère le déplacement du snake, les collisions et le score.
        """
        if not self.is_running or self.is_paused:
            return
        
        # Appliquer la direction mise en file
        self.direction = self.next_direction
        
        # Calculer la nouvelle position de la tête
        head = self.snake[0]
        delta = self.direction.value
        new_head = QPoint(head.x() + delta.x(), head.y() + delta.y())
        
        # Vérifier les collisions
        if self.check_collision(new_head):
            self.on_game_over()
            return
        
        # Ajouter la nouvelle tête
        self.snake.insert(0, new_head)
        
        # Vérifier si le snake mange la nourriture
        if new_head == self.food:
            self.on_food_eaten()
        else:
            # Retirer la queue (le snake ne grandit pas)
            self.snake.pop()
        
        # Rafraîchir l'affichage
        self.game_updated.emit()
    
    def change_direction(self, new_direction):
        """
        Change la direction du snake
        
        Args:
            new_direction: Nouvelle direction (Direction enum)
        
        Note:
            Le snake ne peut pas faire demi-tour directement.
            La direction est mise en file pour le prochain tick.
        """
        # Empêcher le demi-tour
        opposite_directions = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT,
        }
        
        if new_direction != opposite_directions.get(self.direction):
            self.next_direction = new_direction
    
    def spawn_food(self):
        """Place la nourriture à une position aléatoire libre"""
        # Liste des positions occupées par le snake
        snake_positions = set((p.x(), p.y()) for p in self.snake)
        
        # Liste des positions libres
        free_positions = [
            QPoint(x, y)
            for x in range(self.grid_width)
            for y in range(self.grid_height)
            if (x, y) not in snake_positions
        ]
        
        if free_positions:
            self.food = random.choice(free_positions)
        else:
            # Le snake remplit tout l'écran = victoire !
            self.on_game_over()
    
    def check_collision(self, position):
        """
        Vérifie si une position cause une collision
        
        Args:
            position: QPoint à vérifier
        
        Returns:
            True si collision, False sinon
        """
        # Collision avec les murs
        if (position.x() < 0 or position.x() >= self.grid_width or
            position.y() < 0 or position.y() >= self.grid_height):
            return True
        
        # Collision avec le corps du snake (exclure la queue qui va bouger)
        for segment in self.snake[:-1]:
            if position == segment:
                return True
        
        return False
    
    def on_food_eaten(self):
        """Gère l'événement : le snake mange la nourriture"""
        # Augmenter le score
        self.score += self.POINTS_PER_FOOD
        self.score_changed.emit(self.score)
        
        # Vérifier le changement de niveau
        new_level = (self.score // self.POINTS_FOR_LEVEL_UP) + 1
        if new_level > self.level:
            self.level = new_level
            self.level_changed.emit(self.level)
            
            # Augmenter la vitesse
            new_speed = max(
                self.MIN_SPEED,
                self.INITIAL_SPEED - (self.level - 1) * self.SPEED_INCREMENT
            )
            self.timer.setInterval(new_speed)
        
        # Placer une nouvelle nourriture
        self.spawn_food()
    
    def on_game_over(self):
        """Gère la fin de partie"""
        self.timer.stop()
        self.is_running = False
        self.game_over.emit(self.score, self.level)
    
    def pause(self):
        """Met le jeu en pause ou le reprend"""
        if not self.is_running:
            return
        
        if self.is_paused:
            self.timer.start()
            self.is_paused = False
        else:
            self.timer.stop()
            self.is_paused = True
    
    def stop(self):
        """Arrête complètement le jeu"""
        self.timer.stop()
        self.is_running = False
        self.is_paused = False
    
    def draw(self, painter):
        """
        Dessine le jeu
        
        Args:
            painter: QPainter configuré pour dessiner
        """
        # Fond
        painter.fillRect(
            0, 0,
            self.grid_width * self.CELL_SIZE,
            self.grid_height * self.CELL_SIZE,
            self.color_background
        )
        
        # Grille (optionnel, pour le style)
        painter.setPen(QPen(self.color_grid, 1))
        for x in range(0, self.grid_width * self.CELL_SIZE, self.CELL_SIZE):
            painter.drawLine(x, 0, x, self.grid_height * self.CELL_SIZE)
        for y in range(0, self.grid_height * self.CELL_SIZE, self.CELL_SIZE):
            painter.drawLine(0, y, self.grid_width * self.CELL_SIZE, y)
        
        # Nourriture
        if self.food:
            painter.setBrush(QBrush(self.color_food))
            painter.setPen(QPen(self.color_food.darker(120), 2))
            self.draw_cell(painter, self.food, rounded=True)
        
        # Snake
        for i, segment in enumerate(self.snake):
            if i == 0:
                # Tête
                painter.setBrush(QBrush(self.color_snake_head))
                painter.setPen(QPen(self.color_snake_head.darker(120), 2))
            else:
                # Corps - dégradé progressif
                factor = 100 + (i * 5)
                color = self.color_snake_body.darker(min(factor, 150))
                painter.setBrush(QBrush(color))
                painter.setPen(QPen(color.darker(120), 1))
            
            self.draw_cell(painter, segment, rounded=(i == 0))
        
        # Message de pause
        if self.is_paused:
            painter.setPen(QPen(QColor(255, 255, 255)))
            painter.setFont(painter.font())
            painter.drawText(
                0, 0,
                self.grid_width * self.CELL_SIZE,
                self.grid_height * self.CELL_SIZE,
                0x0084,  # Qt.AlignCenter
                "⏸️ PAUSE"
            )
    
    def draw_cell(self, painter, position, rounded=False):
        """
        Dessine une cellule de la grille
        
        Args:
            painter: QPainter
            position: QPoint de la cellule
            rounded: Si True, dessine un rectangle arrondi
        """
        margin = 2
        x = position.x() * self.CELL_SIZE + margin
        y = position.y() * self.CELL_SIZE + margin
        size = self.CELL_SIZE - 2 * margin
        
        if rounded:
            painter.drawRoundedRect(x, y, size, size, 5, 5)
        else:
            painter.drawRect(x, y, size, size)
