"""
Game Manager for Medieval Galaga
Handles game state, wave management, spawning, and collisions
"""
import pygame
import random
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    PLAYER_START_X, PLAYER_START_Y,
    STATE_IDLE, STATE_CHASE, STATE_WANDER
)
from player import Knight, PowerUp
from enemies import Dragon, Orc, DarkMage
from projectiles import Arrow, Fireball
from particles import ParticleSystem


# Game States
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_GAME_OVER = "game_over"
STATE_VICTORY = "victory"


class GameManager:
    """Main game manager handling all game logic"""
    
    def __init__(self):
        # Game state
        self.state = STATE_MENU
        self.wave = 1
        self.score = 0
        self.lives = 3
        self.max_lives = 5
        
        # Player
        self.player = None
        
        # Sprite groups
        self.all_sprites = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.player_arrows = pygame.sprite.Group()
        self.enemy_fireballs = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.particles = ParticleSystem()
        
        # Wave management
        self.wave_in_progress = False
        self.wave_start_time = 0
        self.wave_delay = 2000  # 2 seconds between waves
        self.enemies_to_spawn = 0
        self.enemies_spawned = 0
        self.spawn_timer = 0
        self.spawn_delay = 500  # Time between enemy spawns
        
        # Difficulty scaling
        self.base_enemy_count = 3
        self.enemy_health_multiplier = 1.0
        self.enemy_speed_multiplier = 1.0
        
        # Game stats
        self.enemies_killed = 0
        self.arrows_shot = 0
        self.damage_taken = 0
        
        # UI
        self.font_large = pygame.font.SysFont("arial", 48)
        self.font_medium = pygame.font.SysFont("arial", 32)
        self.font_small = pygame.font.SysFont("arial", 20)
        
    def start_game(self):
        """Initialize a new game"""
        self.reset_game()
        self.state = STATE_PLAYING
        self.start_wave()
        
    def reset_game(self):
        """Reset game to initial state"""
        self.wave = 1
        self.score = 0
        self.lives = 3
        self.enemies_killed = 0
        self.arrows_shot = 0
        self.damage_taken = 0
        
        # Clear all sprite groups
        self.all_sprites.empty()
        self.enemies.empty()
        self.player_arrows.empty()
        self.enemy_fireballs.empty()
        self.powerups.empty()
        self.particles.clear()
        
        # Create player
        self.player = Knight()
        self.all_sprites.add(self.player)
        
        # Reset difficulty
        self.enemy_health_multiplier = 1.0
        self.enemy_speed_multiplier = 1.0
        self.wave_in_progress = False
        
    def start_wave(self):
        """Start a new wave"""
        self.wave_in_progress = True
        self.wave_start_time = pygame.time.get_ticks()
        self.enemies_spawned = 0
        
        # Calculate enemies for this wave
        self.enemies_to_spawn = self.base_enemy_count + (self.wave - 1) * 2
        
        # Increase difficulty every 3 waves
        self.enemy_health_multiplier = 1.0 + (self.wave // 3) * 0.2
        self.enemy_speed_multiplier = 1.0 + (self.wave // 3) * 0.1
        
    def spawn_enemy(self, x=None, y=None, enemy_type=None):
        """
        Spawn a single enemy
        
        Args:
            x, y: Spawn position (random if None)
            enemy_type: "dragon", "orc", "mage" (random if None)
        """
        if x is None:
            x = random.randint(50, SCREEN_WIDTH - 50)
        if y is None:
            y = random.randint(30, 150)
            
        if enemy_type is None:
            # Random enemy type with wave-based weighting
            roll = random.random()
            if self.wave >= 5:
                # Higher waves have more variety
                if roll < 0.4:
                    enemy_type = "dragon"
                elif roll < 0.7:
                    enemy_type = "orc"
                else:
                    enemy_type = "mage"
            elif self.wave >= 3:
                if roll < 0.5:
                    enemy_type = "dragon"
                else:
                    enemy_type = "orc"
            else:
                # Early waves: mostly dragons
                enemy_type = "dragon"
                
        # Create enemy based on type
        if enemy_type == "dragon":
            enemy = Dragon(x, y)
        elif enemy_type == "orc":
            enemy = Orc(x, y)
        elif enemy_type == "mage":
            enemy = DarkMage(x, y)
        else:
            enemy = Dragon(x, y)
            
        # Apply difficulty scaling
        enemy.max_health = int(enemy.max_health * self.enemy_health_multiplier)
        enemy.health = enemy.max_health
        enemy.speed = enemy.speed * self.enemy_speed_multiplier
        enemy.base_speed = enemy.speed
        
        # Add to groups
        self.enemies.add(enemy)
        self.all_sprites.add(enemy)
        
        self.enemies_spawned += 1
        return enemy
        
    def spawn_wave(self):
        """Spawn wave formation - called during update"""
        current_time = pygame.time.get_ticks()
        
        # Check if wave should start spawning
        if current_time - self.wave_start_time < self.wave_delay:
            return
            
        # Spawn enemies gradually
        if self.enemies_spawned < self.enemies_to_spawn:
            if current_time - self.spawn_timer > self.spawn_delay:
                self.spawn_timer = current_time
                
                # Create formation positions
                if self.enemies_spawned < self.enemies_to_spawn // 3:
                    # Front row
                    x = 100 + (self.enemies_spawned % 6) * 100
                    y = 80
                elif self.enemies_spawned < 2 * self.enemies_to_spawn // 3:
                    # Middle row
                    x = 150 + (self.enemies_spawned % 5) * 120
                    y = 140
                else:
                    # Back row
                    x = 200 + (self.enemies_spawned % 4) * 140
                    y = 200
                    
                self.spawn_enemy(x, y)
                
    def spawn_powerup(self, x, y):
        """Spawn a random power-up at position"""
        powerup_types = ["speed", "triple", "shield", "health"]
        weights = [0.25, 0.25, 0.25, 0.25]
        
        # Increase health drop chance if player is low on health
        if self.player and self.player.health < self.player.max_health * 0.5:
            weights[3] = 0.4
            weights[0] = weights[1] = weights[2] = 0.2
            
        powerup_type = random.choices(powerup_types, weights=weights)[0]
        powerup = PowerUp(x, y, powerup_type)
        
        self.powerups.add(powerup)
        self.all_sprites.add(powerup)
        
    def update(self, keys):
        """Main update loop"""
        current_time = pygame.time.get_ticks()
        
        if self.state == STATE_PLAYING:
            self._update_playing(keys, current_time)
        elif self.state == STATE_MENU:
            self._update_menu(keys)
        elif self.state == STATE_PAUSED:
            self._update_paused(keys)
        elif self.state == STATE_GAME_OVER:
            self._update_game_over(keys)
            
    def _update_playing(self, keys, current_time):
        """Update logic during gameplay"""
        # Spawn wave
        if self.wave_in_progress:
            self.spawn_wave()
            
        # Update player
        if self.player and self.player.alive:
            self.player.handle_input(keys)
            self.player.update(current_time)
            
            # Handle shooting
            if keys[pygame.K_SPACE]:
                arrows = self.player.shoot(current_time)
                if arrows:
                    self.arrows_shot += len(arrows)
                    for arrow in arrows:
                        self.player_arrows.add(arrow)
                        self.all_sprites.add(arrow)
                        
        # Update enemies
        player_pos = None
        if self.player and self.player.alive:
            player_pos = (self.player.rect.centerx, self.player.rect.centery)
            
        for enemy in self.enemies:
            enemy.update(player_pos, current_time)
            
            # Enemy shooting
            if hasattr(enemy, 'shoot'):
                fireball = enemy.shoot(current_time, player_pos)
                if fireball:
                    if isinstance(fireball, list):
                        for fb in fireball:
                            self.enemy_fireballs.add(fb)
                            self.all_sprites.add(fb)
                    else:
                        self.enemy_fireballs.add(fireball)
                        self.all_sprites.add(fireball)
                        
            # Spawn trail effect for moving enemies
            if abs(enemy.velocity_x) > 0.1 or abs(enemy.velocity_y) > 0.1:
                if random.random() < 0.1:  # 10% chance per frame
                    self.particles.spawn_trail(
                        enemy.rect.centerx, enemy.rect.centery,
                        "magic" if isinstance(enemy, DarkMage) else "fireball",
                        "down"
                    )
                    
        # Update projectiles
        for arrow in self.player_arrows:
            arrow.update()
            # Spawn trail effect
            if random.random() < 0.3:
                self.particles.spawn_trail(
                    arrow.rect.centerx, arrow.rect.bottom,
                    "arrow", "up"
                )
                
        for fireball in self.enemy_fireballs:
            fireball.update()
            # Spawn trail effect
            if random.random() < 0.4:
                self.particles.spawn_trail(
                    fireball.rect.centerx, fireball.rect.top,
                    "fireball", "down"
                )
                    
        # Update power-ups
        for powerup in self.powerups:
            powerup.update()
            # Spawn sparkle effect
            if random.random() < 0.2:
                self.particles.spawn_sparkle(
                    powerup.rect.centerx, powerup.rect.centery,
                    "powerup"
                )
                
        # Update particles
        self.particles.update()
        
        # Check collisions
        self.check_collisions(current_time)
        
        # Check win/lose conditions
        self.check_game_state()
        
    def check_collisions(self, current_time):
        """Handle all collision detection"""
        # Arrow vs Enemy collisions
        arrow_hits = pygame.sprite.groupcollide(
            self.player_arrows, self.enemies, True, False
        )
        
        for arrow, enemies in arrow_hits.items():
            for enemy in enemies:
                # Deal damage
                killed = enemy.take_damage(arrow.damage)
                
                # Spawn hit particles
                self.particles.spawn_explosion(
                    arrow.rect.centerx, arrow.rect.centery,
                    "fireball", intensity=0.5
                )
                
                if killed:
                    # Enemy died
                    self.score += enemy.score_value
                    self.enemies_killed += 1
                    
                    # Spawn death explosion
                    self.particles.spawn_explosion(
                        enemy.rect.centerx, enemy.rect.centery,
                        "enemy", intensity=1.0
                    )
                    
                    # Chance to drop power-up (20%)
                    if random.random() < 0.2:
                        self.spawn_powerup(enemy.rect.centerx, enemy.rect.centery)
                        
        # Fireball vs Player collisions
        if self.player and self.player.alive:
            fireball_hits = pygame.sprite.spritecollide(
                self.player, self.enemy_fireballs, True,
                collided=lambda player, fireball: player.hitbox.colliderect(fireball.rect)
            )
            
            for fireball in fireball_hits:
                # Deal damage to player
                died = self.player.take_damage(fireball.damage)
                self.damage_taken += fireball.damage
                
                # Spawn hit particles
                self.particles.spawn_explosion(
                    fireball.rect.centerx, fireball.rect.centery,
                    "fireball", intensity=0.8
                )
                
                if died:
                    self._handle_player_death()
                    
        # Enemy vs Player collisions (ramming)
        if self.player and self.player.alive:
            enemy_hits = pygame.sprite.spritecollide(
                self.player, self.enemies, False,
                collided=lambda player, enemy: player.hitbox.colliderect(enemy.hurtbox)
            )
            
            for enemy in enemy_hits:
                # Both take damage
                enemy_killed = enemy.take_damage(25)  # Ramming damage
                player_died = self.player.take_damage(15)
                self.damage_taken += 15
                
                # Spawn collision particles
                self.particles.spawn_explosion(
                    (self.player.rect.centerx + enemy.rect.centerx) // 2,
                    (self.player.rect.centery + enemy.rect.centery) // 2,
                    "enemy", intensity=0.7
                )
                
                if enemy_killed:
                    self.score += enemy.score_value // 2  # Half points for ramming kill
                    self.enemies_killed += 1
                    self.particles.spawn_explosion(
                        enemy.rect.centerx, enemy.rect.centery,
                        "enemy", intensity=1.0
                    )
                    
                if player_died:
                    self._handle_player_death()
                    
        # Player vs Powerup collisions
        if self.player and self.player.alive:
            powerup_hits = pygame.sprite.spritecollide(
                self.player, self.powerups, True,
                collided=lambda player, powerup: player.hitbox.colliderect(powerup.rect)
            )
            
            for powerup in powerup_hits:
                # Apply power-up
                powerup.apply(self.player, current_time)
                
                # Spawn collection sparkles
                self.particles.spawn_sparkle(
                    powerup.rect.centerx, powerup.rect.centery,
                    "collect" if powerup.power_type != "health" else "health"
                )
                
                # Bonus score for collecting power-up
                self.score += 50
                
    def _handle_player_death(self):
        """Handle player death"""
        self.lives -= 1
        
        # Spawn death explosion
        if self.player:
            self.particles.spawn_explosion(
                self.player.rect.centerx, self.player.rect.centery,
                "player", intensity=2.0
            )
            
        if self.lives <= 0:
            self.state = STATE_GAME_OVER
        else:
            # Respawn player after delay
            self.player.kill()
            self.player = Knight()
            self.all_sprites.add(self.player)
            
    def check_game_state(self):
        """Check for wave completion or game over"""
        # Check if wave is complete
        if self.wave_in_progress and len(self.enemies) == 0:
            if self.enemies_spawned >= self.enemies_to_spawn:
                # Wave complete - start next wave after delay
                self.wave_in_progress = False
                self.wave += 1
                self.score += 500  # Wave completion bonus
                
                # Small heal between waves
                if self.player and self.player.alive:
                    self.player.heal(10)
                    
                # Schedule next wave
                pygame.time.set_timer(pygame.USEREVENT, 2000)
                
        # Check pause
        keys = pygame.key.get_pressed()
        if keys[pygame.K_ESCAPE]:
            self.state = STATE_PAUSED
            
    def next_wave(self):
        """Clear current enemies and start next wave"""
        # Clear remaining enemies
        for enemy in self.enemies:
            enemy.kill()
            
        # Clear projectiles
        for arrow in self.player_arrows:
            arrow.kill()
        for fireball in self.enemy_fireballs:
            fireball.kill()
            
        # Start next wave
        self.start_wave()
        
    def _update_menu(self, keys):
        """Update logic for menu state"""
        if keys[pygame.K_RETURN] or keys[pygame.K_SPACE]:
            self.start_game()
            
    def _update_paused(self, keys):
        """Update logic for paused state"""
        if keys[pygame.K_ESCAPE] or keys[pygame.K_RETURN]:
            self.state = STATE_PLAYING
            
    def _update_game_over(self, keys):
        """Update logic for game over state"""
        if keys[pygame.K_RETURN]:
            self.state = STATE_MENU
            
    def draw(self, surface):
        """Draw the game"""
        if self.state == STATE_MENU:
            self._draw_menu(surface)
        elif self.state == STATE_PLAYING:
            self._draw_playing(surface)
        elif self.state == STATE_PAUSED:
            self._draw_playing(surface)  # Draw game behind pause overlay
            self._draw_pause_overlay(surface)
        elif self.state == STATE_GAME_OVER:
            self._draw_playing(surface)  # Draw final state behind
            self._draw_game_over(surface)
            
    def _draw_playing(self, surface):
        """Draw gameplay elements"""
        # Draw all sprites
        self.all_sprites.draw(surface)
        
        # Draw particles (on top of sprites)
        self.particles.draw(surface)
        
        # Draw UI
        self._draw_ui(surface)
        
    def _draw_ui(self, surface):
        """Draw game UI (score, lives, wave)"""
        # Score
        score_text = self.font_medium.render(f"Score: {self.score}", True, (255, 255, 255))
        surface.blit(score_text, (10, 10))
        
        # Wave
        wave_text = self.font_medium.render(f"Wave: {self.wave}", True, (255, 255, 255))
        surface.blit(wave_text, (SCREEN_WIDTH // 2 - wave_text.get_width() // 2, 10))
        
        # Lives
        lives_text = self.font_medium.render(f"Lives: {self.lives}", True, (255, 255, 255))
        surface.blit(lives_text, (SCREEN_WIDTH - lives_text.get_width() - 10, 10))
        
        # Enemies remaining indicator
        if self.wave_in_progress:
            remaining = len(self.enemies)
            remaining_text = self.font_small.render(
                f"Enemies: {remaining}/{self.enemies_to_spawn}", True, (200, 200, 200)
            )
            surface.blit(remaining_text, (10, 50))
            
        # Player health bar (if alive)
        if self.player and self.player.alive:
            health_percent = self.player.health / self.player.max_health
            bar_width = 200
            bar_height = 15
            bar_x = 10
            bar_y = SCREEN_HEIGHT - 30
            
            # Background
            pygame.draw.rect(surface, (64, 64, 64), 
                           (bar_x, bar_y, bar_width, bar_height))
            
            # Current health
            current_width = int(bar_width * health_percent)
            if health_percent > 0.6:
                health_color = (0, 255, 0)
            elif health_percent > 0.3:
                health_color = (255, 255, 0)
            else:
                health_color = (255, 0, 0)
            pygame.draw.rect(surface, health_color, 
                           (bar_x, bar_y, current_width, bar_height))
            
            # Border
            pygame.draw.rect(surface, (255, 255, 255), 
                           (bar_x, bar_y, bar_width, bar_height), 2)
            
            # Health text
            health_text = self.font_small.render(
                f"HP: {self.player.health}/{self.player.max_health}", 
                True, (255, 255, 255)
            )
            surface.blit(health_text, (bar_x + 5, bar_y - 20))
            
    def _draw_menu(self, surface):
        """Draw main menu"""
        # Background
        surface.fill((20, 20, 40))
        
        # Title
        title = self.font_large.render("MEDIEVAL GALAGA", True, (255, 215, 0))
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 150))
        
        # Subtitle
        subtitle = self.font_medium.render("Knight vs Dragons", True, (200, 200, 200))
        surface.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 220))
        
        # Instructions
        instructions = [
            "Controls:",
            "Arrow Keys / WASD - Move",
            "SPACE - Shoot",
            "ESC - Pause",
            "",
            "Press ENTER to Start"
        ]
        
        y_offset = 300
        for line in instructions:
            text = self.font_small.render(line, True, (255, 255, 255))
            surface.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, y_offset))
            y_offset += 30
            
    def _draw_pause_overlay(self, surface):
        """Draw pause screen overlay"""
        # Semi-transparent background
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        # Pause text
        pause_text = self.font_large.render("PAUSED", True, (255, 255, 255))
        surface.blit(pause_text, (SCREEN_WIDTH // 2 - pause_text.get_width() // 2, 250))
        
        # Resume instruction
        resume_text = self.font_medium.render("Press ESC to Resume", True, (200, 200, 200))
        surface.blit(resume_text, (SCREEN_WIDTH // 2 - resume_text.get_width() // 2, 320))
        
    def _draw_game_over(self, surface):
        """Draw game over screen"""
        # Semi-transparent background
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        # Game Over text
        game_over_text = self.font_large.render("GAME OVER", True, (255, 0, 0))
        surface.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 150))
        
        # Final stats
        stats = [
            f"Final Score: {self.score}",
            f"Waves Survived: {self.wave}",
            f"Enemies Killed: {self.enemies_killed}",
            f"Arrows Shot: {self.arrows_shot}",
            f"Total Damage: {self.damage_taken}"
        ]
        
        y_offset = 250
        for stat in stats:
            text = self.font_medium.render(stat, True, (255, 255, 255))
            surface.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, y_offset))
            y_offset += 40
            
        # Restart instruction
        restart_text = self.font_medium.render("Press ENTER for Menu", True, (200, 200, 200))
        surface.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 500))
        
    def get_state(self):
        """Return current game state"""
        return self.state
        
    def is_playing(self):
        """Check if game is in playing state"""
        return self.state == STATE_PLAYING
