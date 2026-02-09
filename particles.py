"""
Particle System for Medieval Galaga
Visual effects for explosions, trails, and sparkles
"""
import pygame
import random
import math
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    RED, ORANGE, YELLOW, GOLD, WHITE, 
    LIGHT_BLUE, GREEN, PURPLE
)


class Particle(pygame.sprite.Sprite):
    """Individual particle with physics-based movement"""
    
    def __init__(self, x, y, velocity_x, velocity_y, lifetime, color, size):
        super().__init__()
        self.pos_x = float(x)
        self.pos_y = float(y)
        self.velocity_x = velocity_x
        self.velocity_y = velocity_y
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.color = color
        self.base_color = color
        self.size = size
        self.base_size = size
        self.active = True
        
        # Create surface
        self.image = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        self._draw()
        
    def _draw(self):
        """Draw the particle"""
        self.image.fill((0, 0, 0, 0))
        
        # Calculate alpha based on remaining lifetime
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        
        # Draw particle as a circle with fade
        color_with_alpha = (*self.color[:3], alpha)
        pygame.draw.circle(self.image, color_with_alpha, 
                          (self.size, self.size), self.size)
        
        # Add glow for larger particles
        if self.size > 3:
            glow_color = (*self.color[:3], alpha // 3)
            pygame.draw.circle(self.image, glow_color,
                              (self.size, self.size), self.size + 2)
                              
    def update(self):
        """Update particle position and lifetime"""
        # Update position
        self.pos_x += self.velocity_x
        self.pos_y += self.velocity_y
        
        # Apply gravity (slight)
        self.velocity_y += 0.1
        
        # Apply friction
        self.velocity_x *= 0.98
        self.velocity_y *= 0.98
        
        # Update rect position
        self.rect.centerx = int(self.pos_x)
        self.rect.centery = int(self.pos_y)
        
        # Decrease lifetime
        self.lifetime -= 1
        
        # Shrink as it dies
        life_ratio = self.lifetime / self.max_lifetime
        self.size = max(1, int(self.base_size * life_ratio))
        
        # Redraw with new size and alpha
        self._draw()
        
        # Kill when lifetime expires
        if self.lifetime <= 0:
            self.active = False
            self.kill()
            
    def draw(self, surface):
        """Draw particle to surface"""
        surface.blit(self.image, self.rect)


class ParticleSystem:
    """Manages particle effects and spawning"""
    
    def __init__(self):
        self.particles = pygame.sprite.Group()
        
    def spawn_explosion(self, x, y, explosion_type="enemy", intensity=1.0):
        """
        Spawn explosion particles
        
        Args:
            x, y: Explosion center position
            explosion_type: "enemy", "player", "fireball", "powerup"
            intensity: Multiplier for particle count (0.5 to 2.0)
        """
        # Define explosion presets
        presets = {
            "enemy": {
                "count": (8, 15),
                "colors": [RED, ORANGE, YELLOW],
                "speed_range": (2, 6),
                "size_range": (3, 6),
                "lifetime_range": (20, 40)
            },
            "player": {
                "count": (15, 25),
                "colors": [RED, ORANGE, YELLOW, WHITE],
                "speed_range": (3, 8),
                "size_range": (4, 8),
                "lifetime_range": (30, 50)
            },
            "fireball": {
                "count": (5, 10),
                "colors": [ORANGE, YELLOW, RED],
                "speed_range": (2, 5),
                "size_range": (2, 4),
                "lifetime_range": (15, 30)
            },
            "powerup": {
                "count": (10, 18),
                "colors": [GOLD, YELLOW, WHITE, LIGHT_BLUE],
                "speed_range": (2, 5),
                "size_range": (3, 5),
                "lifetime_range": (25, 45)
            },
            "sparkle": {
                "count": (3, 6),
                "colors": [WHITE, GOLD, LIGHT_BLUE],
                "speed_range": (1, 3),
                "size_range": (2, 4),
                "lifetime_range": (20, 35)
            }
        }
        
        preset = presets.get(explosion_type, presets["enemy"])
        
        # Calculate particle count based on intensity
        min_count, max_count = preset["count"]
        count = int(random.randint(min_count, max_count) * intensity)
        
        for _ in range(count):
            # Random angle and speed
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(*preset["speed_range"])
            
            velocity_x = math.cos(angle) * speed
            velocity_y = math.sin(angle) * speed
            
            # Random properties
            color = random.choice(preset["colors"])
            size = random.randint(*preset["size_range"])
            lifetime = random.randint(*preset["lifetime_range"])
            
            # Create particle
            particle = Particle(x, y, velocity_x, velocity_y, lifetime, color, size)
            self.particles.add(particle)
            
    def spawn_trail(self, x, y, trail_type="arrow", direction="up"):
        """
        Spawn trail effect behind projectiles
        
        Args:
            x, y: Trail spawn position
            trail_type: "arrow", "fireball"
            direction: "up" for arrows, "down" for fireballs
        """
        presets = {
            "arrow": {
                "color": (200, 200, 200),  # Light gray
                "size_range": (2, 3),
                "lifetime_range": (8, 15),
                "speed_range": (0.5, 1.5)
            },
            "fireball": {
                "color": ORANGE,
                "size_range": (3, 5),
                "lifetime_range": (10, 20),
                "speed_range": (1, 2)
            },
            "magic": {
                "color": PURPLE,
                "size_range": (2, 4),
                "lifetime_range": (12, 25),
                "speed_range": (0.5, 1.5)
            }
        }
        
        preset = presets.get(trail_type, presets["arrow"])
        
        # Spawn 1-3 particles per trail call
        count = random.randint(1, 3)
        
        for _ in range(count):
            # Trail moves opposite to projectile direction
            speed = random.uniform(*preset["speed_range"])
            if direction == "up":
                velocity_y = speed  # Trail falls down
                velocity_x = random.uniform(-0.5, 0.5)
            else:
                velocity_y = -speed  # Trail rises up
                velocity_x = random.uniform(-0.5, 0.5)
                
            size = random.randint(*preset["size_range"])
            lifetime = random.randint(*preset["lifetime_range"])
            
            # Add slight offset to position
            offset_x = random.randint(-3, 3)
            offset_y = random.randint(-3, 3)
            
            particle = Particle(
                x + offset_x, y + offset_y,
                velocity_x, velocity_y,
                lifetime, preset["color"], size
            )
            self.particles.add(particle)
            
    def spawn_sparkle(self, x, y, sparkle_type="powerup"):
        """
        Spawn sparkle effect for power-ups and collectibles
        
        Args:
            x, y: Sparkle center position
            sparkle_type: "powerup", "collect", "health"
        """
        presets = {
            "powerup": {
                "colors": [GOLD, YELLOW, WHITE],
                "count": (2, 4),
                "size_range": (2, 4),
                "lifetime_range": (15, 30)
            },
            "collect": {
                "colors": [GREEN, LIGHT_BLUE, WHITE],
                "count": (5, 10),
                "size_range": (3, 5),
                "lifetime_range": (20, 40)
            },
            "health": {
                "colors": [GREEN, WHITE, (100, 255, 100)],
                "count": (6, 12),
                "size_range": (3, 6),
                "lifetime_range": (25, 50)
            }
        }
        
        preset = presets.get(sparkle_type, presets["powerup"])
        count = random.randint(*preset["count"])
        
        for _ in range(count):
            # Sparkles float upward and outward
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(0.5, 2.5)
            
            velocity_x = math.cos(angle) * speed
            velocity_y = -abs(math.sin(angle) * speed) - 0.5  # Always upward
            
            color = random.choice(preset["colors"])
            size = random.randint(*preset["size_range"])
            lifetime = random.randint(*preset["lifetime_range"])
            
            # Offset from center
            offset_x = random.randint(-15, 15)
            offset_y = random.randint(-15, 15)
            
            particle = Particle(
                x + offset_x, y + offset_y,
                velocity_x, velocity_y,
                lifetime, color, size
            )
            self.particles.add(particle)
            
    def update(self):
        """Update all particles"""
        self.particles.update()
        
    def draw(self, surface):
        """Draw all particles"""
        for particle in self.particles:
            particle.draw(surface)
            
    def clear(self):
        """Remove all particles"""
        self.particles.empty()
        
    def get_count(self):
        """Return current particle count"""
        return len(self.particles)


# For backwards compatibility and standalone use
class EffectsManager:
    """Convenience wrapper for particle effects"""
    
    def __init__(self):
        self.system = ParticleSystem()
        
    def spawn_explosion(self, x, y, explosion_type="enemy", intensity=1.0):
        self.system.spawn_explosion(x, y, explosion_type, intensity)
        
    def spawn_trail(self, x, y, trail_type="arrow", direction="up"):
        self.system.spawn_trail(x, y, trail_type, direction)
        
    def spawn_sparkle(self, x, y, sparkle_type="powerup"):
        self.system.spawn_sparkle(x, y, sparkle_type)
        
    def update(self):
        self.system.update()
        
    def draw(self, surface):
        self.system.draw(surface)
        
    def clear(self):
        self.system.clear()
