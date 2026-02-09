"""
Enemy Classes for Medieval Galaga
Implements State Machine: Idle, Chase, Wander states
"""
import pygame
import random
import math
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    ENEMY_WIDTH, ENEMY_HEIGHT,
    DRAGON_SPEED, DRAGON_HEALTH, DRAGON_SCORE, DRAGON_SHOOT_COOLDOWN,
    ORC_SPEED, ORC_HEALTH, ORC_SCORE, ORC_DIVE_SPEED,
    MAGE_SPEED, MAGE_HEALTH, MAGE_SCORE, MAGE_SHOOT_COOLDOWN,
    STATE_IDLE, STATE_CHASE, STATE_WANDER, STATE_DIVE, STATE_RETREAT,
    RED, DARK_RED, GREEN, DARK_GREEN, PURPLE, DARK_PURPLE,
    ORANGE, YELLOW, GRAY, DARK_GRAY, BLACK, BROWN
)
from projectiles import Fireball


class Enemy(pygame.sprite.Sprite):
    """Base class for all enemies with health system and state machine"""
    
    def __init__(self, x, y, speed, health, score_value, color):
        super().__init__()
        self.image = pygame.Surface((ENEMY_WIDTH, ENEMY_HEIGHT), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        # Movement
        self.speed = speed
        self.base_speed = speed
        self.velocity_x = 0
        self.velocity_y = 0
        
        # Health system
        self.max_health = health
        self.health = health
        self.score_value = score_value
        self.alive = True
        self.invulnerable = False
        self.invulnerable_timer = 0
        
        # State machine
        self.state = STATE_IDLE
        self.state_timer = 0
        self.target_x = x
        self.target_y = y
        
        # Shooting
        self.can_shoot = False
        self.shoot_cooldown = 0
        self.last_shot_time = 0
        
        # Visual
        self.color = color
        self.flash_timer = 0
        self.hitbox = None
        self.hurtbox = None
        self._update_hitboxes()
        
    def _update_hitboxes(self):
        """Update collision boxes"""
        # Hitbox (where enemy can be hit) - slightly smaller than sprite
        hitbox_inset = 5
        self.hitbox = pygame.Rect(
            self.rect.x + hitbox_inset,
            self.rect.y + hitbox_inset,
            self.rect.width - hitbox_inset * 2,
            self.rect.height - hitbox_inset * 2
        )
        
        # Hurtbox (where enemy can hurt player) - usually same or similar
        self.hurtbox = self.hitbox.copy()
        
    def update(self, player_pos=None, current_time=0):
        """Update enemy state and position"""
        if not self.alive:
            return
            
        # Update state machine
        self._update_state(player_pos, current_time)
        
        # Update position based on state
        self._update_movement(player_pos)
        
        # Update hitboxes
        self._update_hitboxes()
        
        # Update invulnerability
        if self.invulnerable and current_time > self.invulnerable_timer:
            self.invulnerable = False
            
        # Update flash effect
        if self.flash_timer > 0:
            self.flash_timer -= 1
            
    def _update_state(self, player_pos, current_time):
        """Override in subclasses for specific state behavior"""
        pass
        
    def _update_movement(self, player_pos):
        """Override in subclasses for specific movement"""
        pass
        
    def take_damage(self, amount):
        """Apply damage to enemy"""
        if self.invulnerable or not self.alive:
            return False
            
        self.health -= amount
        self.flash_timer = 5  # Flash white for 5 frames
        
        # Brief invulnerability
        self.invulnerable = True
        self.invulnerable_timer = pygame.time.get_ticks() + 100
        
        if self.health <= 0:
            self.die()
            return True
        return False
        
    def die(self):
        """Handle enemy death"""
        self.alive = False
        self.kill()
        
    def draw(self, surface):
        """Draw the enemy sprite"""
        if not self.alive:
            return
            
        # Apply flash effect
        if self.flash_timer > 0:
            flash_surface = self.image.copy()
            flash_surface.fill((255, 255, 255, 128), special_flags=pygame.BLEND_RGBA_ADD)
            surface.blit(flash_surface, self.rect)
        else:
            surface.blit(self.image, self.rect)
            
        # Draw health bar
        self._draw_health_bar(surface)
        
    def _draw_health_bar(self, surface):
        """Draw health bar above enemy"""
        bar_width = ENEMY_WIDTH
        bar_height = 5
        bar_x = self.rect.x
        bar_y = self.rect.y - 10
        
        # Background (empty health)
        pygame.draw.rect(surface, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height))
        
        # Foreground (current health)
        health_percent = self.health / self.max_health
        current_width = int(bar_width * health_percent)
        health_color = GREEN if health_percent > 0.5 else (YELLOW if health_percent > 0.25 else RED)
        pygame.draw.rect(surface, health_color, (bar_x, bar_y, current_width, bar_height))
        
    def get_hitbox(self):
        """Return collision rectangle for being hit"""
        return self.hitbox
        
    def get_hurtbox(self):
        """Return collision rectangle for hurting player"""
        return self.hurtbox
        
    def can_shoot_now(self, current_time):
        """Check if enemy can shoot"""
        if not self.can_shoot:
            return False
        return current_time - self.last_shot_time >= self.shoot_cooldown


class Dragon(Enemy):
    """Fast enemy that shoots fireballs, medium health"""
    
    def __init__(self, x, y):
        super().__init__(
            x, y,
            speed=DRAGON_SPEED,
            health=DRAGON_HEALTH,
            score_value=DRAGON_SCORE,
            color=RED
        )
        self.can_shoot = True
        self.shoot_cooldown = DRAGON_SHOOT_COOLDOWN
        self._draw_dragon()
        
    def _draw_dragon(self):
        """Draw dragon using pygame shapes"""
        self.image.fill((0, 0, 0, 0))
        
        # Dragon body (ellipse)
        body_rect = pygame.Rect(5, 15, 40, 30)
        pygame.draw.ellipse(self.image, RED, body_rect)
        pygame.draw.ellipse(self.image, DARK_RED, body_rect, 2)
        
        # Dragon head (pointed toward player/bottom)
        head_points = [
            (25, 45),  # Neck
            (15, 50),  # Left jaw
            (25, 55),  # Chin
            (35, 50)   # Right jaw
        ]
        pygame.draw.polygon(self.image, DARK_RED, head_points)
        
        # Eyes (glowing)
        pygame.draw.circle(self.image, YELLOW, (20, 48), 3)
        pygame.draw.circle(self.image, YELLOW, (30, 48), 3)
        pygame.draw.circle(self.image, ORANGE, (20, 48), 1)
        pygame.draw.circle(self.image, ORANGE, (30, 48), 1)
        
        # Wings
        wing_color = DARK_RED
        left_wing = [
            (10, 20),
            (0, 5),
            (15, 15)
        ]
        right_wing = [
            (40, 20),
            (50, 5),
            (35, 15)
        ]
        pygame.draw.polygon(self.image, wing_color, left_wing)
        pygame.draw.polygon(self.image, wing_color, right_wing)
        
        # Spikes on back
        for i in range(3):
            spike_x = 12 + i * 12
            spike_points = [
                (spike_x, 15),
                (spike_x - 3, 5),
                (spike_x + 3, 15)
            ]
            pygame.draw.polygon(self.image, DARK_RED, spike_points)
            
    def _update_state(self, player_pos, current_time):
        """Dragon alternates between chase and wander"""
        self.state_timer += 1
        
        if player_pos:
            distance = math.sqrt(
                (player_pos[0] - self.rect.centerx) ** 2 +
                (player_pos[1] - self.rect.centery) ** 2
            )
            
            # Chase if player is close, otherwise wander
            if distance < 200:
                self.state = STATE_CHASE
            else:
                if self.state_timer > 120:  # Change direction every 2 seconds
                    self.state_timer = 0
                    self.state = STATE_WANDER if self.state == STATE_CHASE else STATE_IDLE
                    
    def _update_movement(self, player_pos):
        """Dragon movement based on state"""
        if self.state == STATE_CHASE and player_pos:
            # Move toward player
            dx = player_pos[0] - self.rect.centerx
            dy = player_pos[1] - self.rect.centery
            distance = math.sqrt(dx ** 2 + dy ** 2)
            
            if distance > 0:
                self.velocity_x = (dx / distance) * self.speed
                self.velocity_y = (dy / distance) * self.speed * 0.5
        elif self.state == STATE_WANDER:
            # Random wandering
            if self.state_timer % 60 == 0:
                self.velocity_x = random.uniform(-self.speed, self.speed)
                self.velocity_y = random.uniform(-self.speed * 0.5, self.speed * 0.5)
        else:
            # Idle - slow drift
            self.velocity_x *= 0.95
            self.velocity_y *= 0.95
            
        # Apply velocity
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        
        # Keep on screen
        self.rect.clamp_ip(pygame.display.get_surface().get_rect())
        
    def shoot(self, current_time, player_pos=None):
        """Shoot fireball toward player"""
        if self.can_shoot_now(current_time):
            self.last_shot_time = current_time
            target_x = player_pos[0] if player_pos else None
            return Fireball(self.rect.centerx, self.rect.bottom, target_x)
        return None


class Orc(Enemy):
    """Slow enemy with high health that dives at player"""
    
    def __init__(self, x, y):
        super().__init__(
            x, y,
            speed=ORC_SPEED,
            health=ORC_HEALTH,
            score_value=ORC_SCORE,
            color=GREEN
        )
        self.can_shoot = False
        self.dive_trigger_distance = 300
        self.dive_target = None
        self.start_y = y
        self._draw_orc()
        
    def _draw_orc(self):
        """Draw orc using pygame shapes"""
        self.image.fill((0, 0, 0, 0))
        
        # Orc body (rectangle with rounded corners)
        body_rect = pygame.Rect(10, 20, 30, 25)
        pygame.draw.rect(self.image, DARK_GREEN, body_rect, border_radius=5)
        pygame.draw.rect(self.image, GREEN, body_rect, width=2, border_radius=5)
        
        # Orc head (large with tusks)
        head_rect = pygame.Rect(12, 5, 26, 20)
        pygame.draw.ellipse(self.image, GREEN, head_rect)
        
        # Tusks
        tusk_color = (240, 240, 240)
        left_tusk = [
            (18, 20),
            (15, 28),
            (21, 22)
        ]
        right_tusk = [
            (32, 20),
            (35, 28),
            (29, 22)
        ]
        pygame.draw.polygon(self.image, tusk_color, left_tusk)
        pygame.draw.polygon(self.image, tusk_color, right_tusk)
        
        # Eyes (angry)
        pygame.draw.circle(self.image, RED, (18, 12), 4)
        pygame.draw.circle(self.image, RED, (32, 12), 4)
        pygame.draw.circle(self.image, BLACK, (18, 12), 2)
        pygame.draw.circle(self.image, BLACK, (32, 12), 2)
        
        # Helmet/horns
        horn_color = GRAY
        left_horn = [
            (12, 8),
            (5, 0),
            (14, 10)
        ]
        right_horn = [
            (38, 8),
            (45, 0),
            (36, 10)
        ]
        pygame.draw.polygon(self.image, horn_color, left_horn)
        pygame.draw.polygon(self.image, horn_color, right_horn)
        
        # Axe (held in hand)
        axe_handle = pygame.Rect(38, 15, 4, 20)
        pygame.draw.rect(self.image, BROWN, axe_handle)
        axe_head = [
            (36, 15),
            (44, 10),
            (44, 20)
        ]
        pygame.draw.polygon(self.image, GRAY, axe_head)
        
    def _update_state(self, player_pos, current_time):
        """Orc stays idle/wandering until player is close, then dives"""
        if player_pos:
            distance = math.sqrt(
                (player_pos[0] - self.rect.centerx) ** 2 +
                (player_pos[1] - self.rect.centery) ** 2
            )
            
            if self.state == STATE_DIVE:
                # Check if we should retreat back to formation
                if self.rect.y > SCREEN_HEIGHT - 100:
                    self.state = STATE_RETREAT
                    self.dive_target = None
            elif self.state == STATE_RETREAT:
                # Return to starting position
                if abs(self.rect.y - self.start_y) < 10:
                    self.state = STATE_IDLE
            elif distance < self.dive_trigger_distance:
                self.state = STATE_DIVE
                self.dive_target = player_pos
            else:
                self.state = STATE_WANDER
                
    def _update_movement(self, player_pos):
        """Orc movement based on state"""
        if self.state == STATE_DIVE and self.dive_target:
            # Dive at high speed toward player
            dx = self.dive_target[0] - self.rect.centerx
            dy = self.dive_target[1] - self.rect.centery
            distance = math.sqrt(dx ** 2 + dy ** 2)
            
            if distance > 0:
                self.velocity_x = (dx / distance) * ORC_DIVE_SPEED
                self.velocity_y = max((dy / distance) * ORC_DIVE_SPEED, 2)
                
        elif self.state == STATE_RETREAT:
            # Move back up to formation
            dx = self.rect.centerx - SCREEN_WIDTH // 2
            self.velocity_x = -dx * 0.02
            self.velocity_y = -ORC_SPEED * 2
            
        elif self.state == STATE_WANDER:
            # Slow side-to-side movement
            self.state_timer += 1
            if self.state_timer % 90 == 0:
                self.velocity_x = random.choice([-self.speed, self.speed])
            self.velocity_y = self.speed * 0.2
            
        else:  # IDLE
            self.velocity_x *= 0.9
            self.velocity_y = self.speed * 0.1
            
        # Apply velocity
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        
        # Keep on screen
        screen_rect = pygame.display.get_surface().get_rect()
        self.rect.clamp_ip(screen_rect)


class DarkMage(Enemy):
    """Medium speed enemy that shoots multiple fireballs, low health"""
    
    def __init__(self, x, y):
        super().__init__(
            x, y,
            speed=MAGE_SPEED,
            health=MAGE_HEALTH,
            score_value=MAGE_SCORE,
            color=PURPLE
        )
        self.can_shoot = True
        self.shoot_cooldown = MAGE_SHOOT_COOLDOWN
        self._draw_mage()
        
    def _draw_mage(self):
        """Draw dark mage using pygame shapes"""
        self.image.fill((0, 0, 0, 0))
        
        # Mage robe (triangle pointing down)
        robe_points = [
            (25, 10),   # Top (head)
            (5, 50),    # Bottom left
            (45, 50)    # Bottom right
        ]
        pygame.draw.polygon(self.image, DARK_PURPLE, robe_points)
        pygame.draw.polygon(self.image, PURPLE, robe_points, 2)
        
        # Hood/head
        head_rect = pygame.Rect(18, 5, 14, 12)
        pygame.draw.ellipse(self.image, PURPLE, head_rect)
        
        # Glowing eyes
        pygame.draw.circle(self.image, (0, 255, 255), (22, 10), 2)
        pygame.draw.circle(self.image, (0, 255, 255), (28, 10), 2)
        
        # Staff
        staff_x = 40
        pygame.draw.line(self.image, BROWN, (staff_x, 15), (staff_x, 50), 3)
        
        # Magic orb on staff
        pygame.draw.circle(self.image, PURPLE, (staff_x, 12), 5)
        pygame.draw.circle(self.image, (200, 0, 255), (staff_x, 12), 3)
        
        # Magic particles around mage
        for angle in [0, 120, 240]:
            rad = math.radians(angle)
            px = 25 + math.cos(rad) * 20
            py = 30 + math.sin(rad) * 10
            pygame.draw.circle(self.image, (150, 0, 200), (int(px), int(py)), 2)
            
    def _update_state(self, player_pos, current_time):
        """Mage maintains distance and shoots from afar"""
        if player_pos:
            distance = math.sqrt(
                (player_pos[0] - self.rect.centerx) ** 2 +
                (player_pos[1] - self.rect.centery) ** 2
            )
            
            # Chase if too far, retreat if too close
            if distance > 400:
                self.state = STATE_CHASE
            elif distance < 150:
                self.state = STATE_RETREAT
            else:
                # Wander to make targeting harder
                self.state_timer += 1
                if self.state_timer > 60:
                    self.state_timer = 0
                    self.state = STATE_WANDER
                    
    def _update_movement(self, player_pos):
        """Mage movement based on state"""
        if self.state == STATE_CHASE and player_pos:
            # Move toward player slowly
            dx = player_pos[0] - self.rect.centerx
            dy = player_pos[1] - self.rect.centery
            distance = math.sqrt(dx ** 2 + dy ** 2)
            
            if distance > 0:
                self.velocity_x = (dx / distance) * self.speed
                self.velocity_y = (dy / distance) * self.speed
                
        elif self.state == STATE_RETREAT:
            # Move away from player
            self.velocity_y = -self.speed * 1.5
            self.velocity_x = random.uniform(-self.speed, self.speed)
            
        elif self.state == STATE_WANDER:
            # Erratic movement
            self.state_timer += 1
            if self.state_timer % 30 == 0:
                self.velocity_x = random.uniform(-self.speed * 2, self.speed * 2)
                self.velocity_y = random.uniform(-self.speed, self.speed)
        else:
            self.velocity_x *= 0.9
            self.velocity_y *= 0.9
            
        # Apply velocity
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        
        # Keep on screen
        self.rect.clamp_ip(pygame.display.get_surface().get_rect())
        
    def shoot(self, current_time, player_pos=None):
        """Shoot multiple fireballs in a spread pattern"""
        if self.can_shoot_now(current_time):
            self.last_shot_time = current_time
            fireballs = []
            target_x = player_pos[0] if player_pos else self.rect.centerx
            
            # Three fireballs: left, center, right spread
            fireballs.append(Fireball(self.rect.centerx, self.rect.bottom, target_x, spread=-1))
            fireballs.append(Fireball(self.rect.centerx, self.rect.bottom, target_x, spread=0))
            fireballs.append(Fireball(self.rect.centerx, self.rect.bottom, target_x, spread=1))
            
            return fireballs
        return None
