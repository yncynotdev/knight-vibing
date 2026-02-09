"""
Game Constants for Medieval Galaga
"""
import pygame

# Initialize pygame for color constants
pygame.init()

# Screen Settings
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
DARK_RED = (139, 0, 0)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 100, 0)
BLUE = (0, 0, 255)
LIGHT_BLUE = (135, 206, 235)
DARK_BLUE = (0, 0, 139)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
DARK_PURPLE = (75, 0, 130)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
BROWN = (139, 69, 19)
GOLD = (255, 215, 0)
SILVER = (192, 192, 192)

# Player Settings
PLAYER_WIDTH = 40
PLAYER_HEIGHT = 50
PLAYER_SPEED = 5
PLAYER_START_HEALTH = 100
PLAYER_START_X = SCREEN_WIDTH // 2
PLAYER_START_Y = SCREEN_HEIGHT - 80
PLAYER_SHOOT_COOLDOWN = 250  # milliseconds

# Enemy Settings
ENEMY_WIDTH = 50
ENEMY_HEIGHT = 50

# Dragon
DRAGON_SPEED = 3
DRAGON_HEALTH = 50
DRAGON_SCORE = 100
DRAGON_SHOOT_COOLDOWN = 2000  # milliseconds

# Orc
ORC_SPEED = 1.5
ORC_HEALTH = 100
ORC_SCORE = 150
ORC_DIVE_SPEED = 5

# Dark Mage
MAGE_SPEED = 2
MAGE_HEALTH = 30
MAGE_SCORE = 200
MAGE_SHOOT_COOLDOWN = 1500

# Projectile Settings
ARROW_WIDTH = 6
ARROW_HEIGHT = 20
ARROW_SPEED = 8
ARROW_DAMAGE = 25

FIREBALL_WIDTH = 12
FIREBALL_HEIGHT = 12
FIREBALL_SPEED = 5
FIREBALL_DAMAGE = 15

# Power-up Settings
POWERUP_WIDTH = 25
POWERUP_HEIGHT = 25
POWERUP_SPEED = 2
POWERUP_DURATION = 5000  # milliseconds

# Hitbox/Hurtbox Settings (for collision detection)
HITBOX_OFFSET = 5  # pixels to shrink hitbox from sprite size

# State Machine States for Enemies
STATE_IDLE = "idle"
STATE_CHASE = "chase"
STATE_WANDER = "wander"
STATE_DIVE = "dive"
STATE_RETREAT = "retreat"

# Font Settings
FONT_NAME = "arial"
FONT_SIZE_SMALL = 18
FONT_SIZE_MEDIUM = 24
FONT_SIZE_LARGE = 36
