"""
Player Class for Medieval Galaga
Knight with movement, shooting, health system, and power-ups
"""
import pygame
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    PLAYER_WIDTH, PLAYER_HEIGHT, PLAYER_SPEED,
    PLAYER_START_HEALTH, PLAYER_START_X, PLAYER_START_Y,
    PLAYER_SHOOT_COOLDOWN, POWERUP_DURATION,
    BLUE, LIGHT_BLUE, DARK_BLUE, RED, GREEN, GOLD, BROWN, GRAY, WHITE, BLACK, YELLOW
)
from projectiles import Arrow, TripleArrow


class Knight(pygame.sprite.Sprite):
    """Player character - a knight that shoots arrows"""
    
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((PLAYER_WIDTH, PLAYER_HEIGHT), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.centerx = PLAYER_START_X
        self.rect.centery = PLAYER_START_Y
        
        # Movement
        self.speed = PLAYER_SPEED
        self.velocity_x = 0
        self.velocity_y = 0
        
        # Health system
        self.max_health = PLAYER_START_HEALTH
        self.health = PLAYER_START_HEALTH
        self.alive = True
        self.invulnerable = False
        self.invulnerable_duration = 1000  # 1 second
        self.invulnerable_timer = 0
        
        # Hitbox and hurtbox
        self.hitbox = None
        self.hurtbox = None
        self._update_hitboxes()
        
        # Shooting
        self.last_shot_time = 0
        self.shoot_cooldown = PLAYER_SHOOT_COOLDOWN
        
        # Power-ups
        self.powered_up = False
        self.power_up_timer = 0
        self.triple_shot = False
        self.speed_boost = False
        self.shield_active = False
        
        # Visual
        self.flash_timer = 0
        self._draw_knight()
        
    def _update_hitboxes(self):
        """Update collision boxes"""
        # Hitbox (where player can be hit) - slightly smaller than sprite
        hitbox_inset = 8
        self.hitbox = pygame.Rect(
            self.rect.x + hitbox_inset,
            self.rect.y + hitbox_inset,
            self.rect.width - hitbox_inset * 2,
            self.rect.height - hitbox_inset * 2
        )
        
        # Hurtbox (where player attacks from) - usually just the arrow spawn point
        self.hurtbox = pygame.Rect(
            self.rect.centerx - 5,
            self.rect.top,
            10,
            10
        )
        
    def _draw_knight(self):
        """Draw knight using pygame shapes"""
        self.image.fill((0, 0, 0, 0))
        
        # Shield (if active)
        if self.shield_active:
            shield_rect = pygame.Rect(-5, -5, PLAYER_WIDTH + 10, PLAYER_HEIGHT + 10)
            pygame.draw.ellipse(self.image, (100, 200, 255, 128), shield_rect)
            pygame.draw.ellipse(self.image, LIGHT_BLUE, shield_rect, 2)
        
        # Knight body (armor)
        body_color = GRAY if not self.powered_up else GOLD
        body_rect = pygame.Rect(10, 20, 20, 25)
        pygame.draw.rect(self.image, body_color, body_rect, border_radius=3)
        pygame.draw.rect(self.image, DARK_BLUE, body_rect, width=2, border_radius=3)
        
        # Knight helmet
        helmet_rect = pygame.Rect(12, 5, 16, 18)
        pygame.draw.ellipse(self.image, body_color, helmet_rect)
        pygame.draw.ellipse(self.image, DARK_BLUE, helmet_rect, 2)
        
        # Visor slit
        visor_rect = pygame.Rect(16, 12, 8, 3)
        pygame.draw.rect(self.image, BLACK, visor_rect)
        
        # Helmet plume (feather)
        plume_points = [
            (20, 5),
            (10, -5),
            (25, 3)
        ]
        plume_color = RED if not self.powered_up else GOLD
        pygame.draw.polygon(self.image, plume_color, plume_points)
        
        # Sword (held up)
        sword_x = 35
        pygame.draw.line(self.image, GRAY, (sword_x, 15), (sword_x, 45), 3)
        # Sword guard
        pygame.draw.line(self.image, GOLD, (sword_x - 5, 15), (sword_x + 5, 15), 3)
        # Sword blade
        pygame.draw.line(self.image, LIGHT_BLUE, (sword_x, 15), (sword_x, 5), 2)
        
        # Bow (on back or held)
        bow_color = BROWN
        bow_x = 5
        pygame.draw.arc(self.image, bow_color, 
                       (bow_x, 10, 8, 30), 
                       0, 3.14, 2)
        # Bowstring
        pygame.draw.line(self.image, WHITE, (bow_x + 4, 10), (bow_x + 4, 40), 1)
        
        # Power-up glow effect
        if self.powered_up:
            glow_surface = pygame.Surface((PLAYER_WIDTH, PLAYER_HEIGHT), pygame.SRCALPHA)
            pygame.draw.ellipse(glow_surface, (255, 215, 0, 50), 
                              (0, 0, PLAYER_WIDTH, PLAYER_HEIGHT))
            self.image.blit(glow_surface, (0, 0))
            
    def handle_input(self, keys):
        """Handle keyboard input for movement"""
        self.velocity_x = 0
        self.velocity_y = 0
        
        # Horizontal movement
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.velocity_x = -self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.velocity_x = self.speed
            
        # Vertical movement (limited range)
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.velocity_y = -self.speed * 0.5
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.velocity_y = self.speed * 0.5
            
    def update(self, current_time=0):
        """Update player position and state"""
        if not self.alive:
            return
            
        # Apply velocity
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        
        # Keep player on screen
        self.rect.clamp_ip(pygame.display.get_surface().get_rect())
        
        # Update hitboxes
        self._update_hitboxes()
        
        # Update invulnerability
        if self.invulnerable and current_time > self.invulnerable_timer:
            self.invulnerable = False
            
        # Update power-ups
        if self.powered_up and current_time > self.power_up_timer:
            self.deactivate_power_up()
            
        # Update flash effect
        if self.flash_timer > 0:
            self.flash_timer -= 1
            
    def shoot(self, current_time):
        """Shoot arrow(s) if cooldown has passed"""
        if current_time - self.last_shot_time >= self.shoot_cooldown:
            self.last_shot_time = current_time
            
            if self.triple_shot:
                # Return three arrows in spread pattern
                return TripleArrow.create(self.rect.centerx, self.rect.top)
            else:
                # Return single arrow
                return [Arrow(self.rect.centerx, self.rect.top, self.powered_up)]
        return []
        
    def take_damage(self, amount):
        """Apply damage to player"""
        if self.invulnerable or not self.alive:
            return False
            
        # Shield absorbs one hit
        if self.shield_active:
            self.shield_active = False
            self.invulnerable = True
            self.invulnerable_timer = pygame.time.get_ticks() + self.invulnerable_duration
            self.flash_timer = 10
            self._draw_knight()
            return False
            
        self.health -= amount
        self.flash_timer = 10  # Flash for 10 frames
        
        # Brief invulnerability
        self.invulnerable = True
        self.invulnerable_timer = pygame.time.get_ticks() + self.invulnerable_duration
        
        if self.health <= 0:
            self.die()
            return True
        return False
        
    def heal(self, amount):
        """Restore health"""
        self.health = min(self.health + amount, self.max_health)
        
    def activate_power_up(self, power_up_type, current_time):
        """Activate a power-up"""
        self.powered_up = True
        self.power_up_timer = current_time + POWERUP_DURATION
        
        if power_up_type == "speed":
            self.speed_boost = True
            self.speed = PLAYER_SPEED * 1.5
            self.shoot_cooldown = PLAYER_SHOOT_COOLDOWN // 2
        elif power_up_type == "triple":
            self.triple_shot = True
        elif power_up_type == "shield":
            self.shield_active = True
            
        self._draw_knight()
        
    def deactivate_power_up(self):
        """Deactivate all power-ups"""
        self.powered_up = False
        self.speed_boost = False
        self.triple_shot = False
        self.speed = PLAYER_SPEED
        self.shoot_cooldown = PLAYER_SHOOT_COOLDOWN
        # Keep shield if it was active (it's a one-use item)
        self._draw_knight()
        
    def die(self):
        """Handle player death"""
        self.alive = False
        # Don't kill from sprite group - let game handle death animation
        
    def draw(self, surface):
        """Draw the player"""
        if not self.alive:
            return
            
        # Apply flash effect
        if self.flash_timer > 0 and self.flash_timer % 4 < 2:
            # Flash white during invulnerability
            flash_surface = self.image.copy()
            flash_surface.fill((255, 255, 255, 128), special_flags=pygame.BLEND_RGBA_ADD)
            surface.blit(flash_surface, self.rect)
        else:
            surface.blit(self.image, self.rect)
            
        # Draw health bar
        self._draw_health_bar(surface)
        
        # Draw power-up indicator
        if self.powered_up:
            self._draw_power_up_indicator(surface)
            
    def _draw_health_bar(self, surface):
        """Draw health bar above player"""
        bar_width = PLAYER_WIDTH
        bar_height = 6
        bar_x = self.rect.x
        bar_y = self.rect.y - 12
        
        # Background
        pygame.draw.rect(surface, GRAY, (bar_x, bar_y, bar_width, bar_height))
        
        # Current health
        health_percent = self.health / self.max_health
        current_width = int(bar_width * health_percent)
        health_color = GREEN if health_percent > 0.6 else (YELLOW if health_percent > 0.3 else RED)
        pygame.draw.rect(surface, health_color, (bar_x, bar_y, current_width, bar_height))
        
        # Border
        pygame.draw.rect(surface, WHITE, (bar_x, bar_y, bar_width, bar_height), 1)
        
    def _draw_power_up_indicator(self, surface):
        """Draw indicator showing active power-up"""
        indicator_y = self.rect.y - 20
        
        # Draw small icons based on active power-ups
        if self.shield_active:
            pygame.draw.circle(surface, LIGHT_BLUE, (self.rect.centerx - 10, indicator_y), 4)
        if self.triple_shot:
            pygame.draw.circle(surface, RED, (self.rect.centerx, indicator_y), 4)
        if self.speed_boost:
            pygame.draw.circle(surface, GOLD, (self.rect.centerx + 10, indicator_y), 4)
            
    def get_hitbox(self):
        """Return collision rectangle for being hit"""
        return self.hitbox
        
    def get_hurtbox(self):
        """Return collision rectangle for attacks"""
        return self.hurtbox
        
    def is_alive(self):
        """Check if player is alive"""
        return self.alive
        
    def get_health_percent(self):
        """Get health as percentage"""
        return self.health / self.max_health


class PowerUp(pygame.sprite.Sprite):
    """Power-up item that falls from defeated enemies"""
    
    def __init__(self, x, y, power_type):
        super().__init__()
        self.power_type = power_type  # "speed", "triple", "shield", "health"
        self.image = pygame.Surface((25, 25), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.speed = 2
        self.active = True
        self._draw_power_up()
        
    def _draw_power_up(self):
        """Draw power-up based on type"""
        self.image.fill((0, 0, 0, 0))
        
        # Background circle
        if self.power_type == "speed":
            color = GOLD
            symbol = "S"
        elif self.power_type == "triple":
            color = RED
            symbol = "3"
        elif self.power_type == "shield":
            color = LIGHT_BLUE
            symbol = "O"
        elif self.power_type == "health":
            color = GREEN
            symbol = "+"
        else:
            color = WHITE
            symbol = "?"
            
        # Draw glowing orb
        pygame.draw.circle(self.image, color, (12, 12), 12)
        pygame.draw.circle(self.image, WHITE, (12, 12), 8)
        pygame.draw.circle(self.image, color, (12, 12), 5)
        
        # Draw symbol
        font = pygame.font.SysFont(None, 20)
        text = font.render(symbol, True, BLACK)
        text_rect = text.get_rect(center=(12, 12))
        self.image.blit(text, text_rect)
        
    def update(self):
        """Move power-up downward"""
        self.rect.y += self.speed
        
        # Deactivate if off screen
        screen_rect = pygame.display.get_surface().get_rect()
        if self.rect.top > screen_rect.height:
            self.active = False
            self.kill()
            
    def draw(self, surface):
        """Draw power-up"""
        surface.blit(self.image, self.rect)
        
    def apply(self, player, current_time):
        """Apply power-up effect to player"""
        if self.power_type == "health":
            player.heal(25)
        else:
            player.activate_power_up(self.power_type, current_time)
        self.active = False
        self.kill()
