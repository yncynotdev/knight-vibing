"""
Projectile Classes for Medieval Galaga
"""
import pygame
from constants import (
    ARROW_WIDTH, ARROW_HEIGHT, ARROW_SPEED, ARROW_DAMAGE,
    FIREBALL_WIDTH, FIREBALL_HEIGHT, FIREBALL_SPEED, FIREBALL_DAMAGE,
    BROWN, ORANGE, RED, YELLOW, GOLD, SILVER, GRAY, WHITE
)


class Projectile(pygame.sprite.Sprite):
    """Base class for all projectiles"""
    
    def __init__(self, x, y, speed, damage, width, height, color):
        super().__init__()
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.speed = speed
        self.damage = damage
        self.color = color
        self.active = True
        
    def update(self):
        """Update projectile position - override in subclasses"""
        pass
        
    def draw(self, surface):
        """Draw the projectile"""
        surface.blit(self.image, self.rect)
        
    def get_hitbox(self):
        """Return collision rectangle"""
        return self.rect
        
    def is_off_screen(self):
        """Check if projectile has left the screen"""
        screen_rect = pygame.display.get_surface().get_rect()
        return not self.rect.colliderect(screen_rect)


class Arrow(Projectile):
    """Player's arrow projectile - travels upward"""
    
    def __init__(self, x, y, power_up=False):
        super().__init__(
            x, y, 
            speed=-ARROW_SPEED * (1.5 if power_up else 1),  # Negative for upward movement
            damage=ARROW_DAMAGE * (2 if power_up else 1),
            width=ARROW_WIDTH,
            height=ARROW_HEIGHT,
            color=BROWN
        )
        self.power_up = power_up
        self._draw_arrow()
        
    def _draw_arrow(self):
        """Draw arrow shape using pygame primitives"""
        # Clear surface
        self.image.fill((0, 0, 0, 0))
        
        # Arrow shaft color
        shaft_color = GOLD if self.power_up else BROWN
        tip_color = SILVER if self.power_up else GRAY
        
        # Draw arrow shaft (rectangle)
        shaft_rect = pygame.Rect(
            ARROW_WIDTH // 2 - 2,
            ARROW_HEIGHT // 2,
            4,
            ARROW_HEIGHT // 2
        )
        pygame.draw.rect(self.image, shaft_color, shaft_rect)
        
        # Draw arrow tip (triangle pointing up)
        tip_points = [
            (ARROW_WIDTH // 2, 0),  # Top point
            (0, ARROW_HEIGHT // 2),  # Bottom left
            (ARROW_WIDTH, ARROW_HEIGHT // 2)  # Bottom right
        ]
        pygame.draw.polygon(self.image, tip_color, tip_points)
        
        # Draw fletching (feathers) at bottom
        fletch_color = RED if self.power_up else BROWN
        fletch_points_left = [
            (ARROW_WIDTH // 2, ARROW_HEIGHT - 5),
            (0, ARROW_HEIGHT),
            (ARROW_WIDTH // 2 - 3, ARROW_HEIGHT - 5)
        ]
        fletch_points_right = [
            (ARROW_WIDTH // 2, ARROW_HEIGHT - 5),
            (ARROW_WIDTH, ARROW_HEIGHT),
            (ARROW_WIDTH // 2 + 3, ARROW_HEIGHT - 5)
        ]
        pygame.draw.polygon(self.image, fletch_color, fletch_points_left)
        pygame.draw.polygon(self.image, fletch_color, fletch_points_right)
        
    def update(self):
        """Move arrow upward"""
        self.rect.y += self.speed
        
        # Deactivate if off screen
        if self.is_off_screen():
            self.active = False
            self.kill()


class Fireball(Projectile):
    """Enemy fireball projectile - travels downward with optional horizontal tracking"""
    
    def __init__(self, x, y, target_x=None, spread=0):
        """
        Args:
            x, y: Starting position
            target_x: Optional x-coordinate to track toward (for homing fireballs)
            spread: Horizontal spread offset (for multi-shot patterns)
        """
        super().__init__(
            x, y,
            speed=FIREBALL_SPEED,
            damage=FIREBALL_DAMAGE,
            width=FIREBALL_WIDTH,
            height=FIREBALL_HEIGHT,
            color=ORANGE
        )
        self.target_x = target_x
        self.spread = spread
        self.horizontal_speed = spread
        self.animation_frame = 0
        self._draw_fireball()
        
    def _draw_fireball(self):
        """Draw fireball with animated flame effect"""
        self.image.fill((0, 0, 0, 0))
        
        # Outer flame (orange)
        pygame.draw.circle(self.image, ORANGE, 
                          (FIREBALL_WIDTH // 2, FIREBALL_HEIGHT // 2), 
                          FIREBALL_WIDTH // 2)
        
        # Inner flame (yellow)
        pygame.draw.circle(self.image, YELLOW,
                          (FIREBALL_WIDTH // 2, FIREBALL_HEIGHT // 2),
                          FIREBALL_WIDTH // 3)
        
        # Core (white/bright)
        pygame.draw.circle(self.image, WHITE,
                          (FIREBALL_WIDTH // 2, FIREBALL_HEIGHT // 2),
                          FIREBALL_WIDTH // 5)
        
        # Add flame trail
        trail_points = [
            (FIREBALL_WIDTH // 2 - 3, 0),
            (FIREBALL_WIDTH // 2, -8),
            (FIREBALL_WIDTH // 2 + 3, 0)
        ]
        pygame.draw.polygon(self.image, RED, trail_points)
        
    def update(self):
        """Move fireball downward with optional horizontal movement"""
        self.rect.y += self.speed
        self.rect.x += self.horizontal_speed
        
        # Slight homing if target specified
        if self.target_x is not None:
            diff = self.target_x - self.rect.centerx
            if abs(diff) > 5:
                self.rect.x += (1 if diff > 0 else -1)
        
        # Bounce off screen edges
        screen_rect = pygame.display.get_surface().get_rect()
        if self.rect.left < 0 or self.rect.right > screen_rect.width:
            self.horizontal_speed *= -1
        
        # Animate
        self.animation_frame += 1
        if self.animation_frame % 5 == 0:
            self._draw_fireball()
        
        # Deactivate if off screen (bottom)
        if self.rect.top > screen_rect.height:
            self.active = False
            self.kill()


class TripleArrow:
    """Helper class to spawn three arrows in a spread pattern"""
    
    @staticmethod
    def create(x, y):
        """Create three arrows in a spread pattern"""
        arrows = []
        arrows.append(Arrow(x - 15, y))
        arrows.append(Arrow(x, y - 5))
        arrows.append(Arrow(x + 15, y))
        return arrows
