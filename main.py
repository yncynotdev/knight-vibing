"""
Main Entry Point for Medieval Galaga Game
Handles initialization, game loop, and state management
"""
import pygame
import random
import sys
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    WHITE, BLACK, DARK_GRAY, DARK_RED, GOLD
)
from player import Knight, PowerUp
from enemies import Dragon, Orc, DarkMage
from projectiles import Arrow, Fireball
from particles import ParticleSystem
from ui import UIManager


class GameManager:
    """Manages game state and logic"""
    
    def __init__(self):
        # Sprite groups
        self.all_sprites = pygame.sprite.Group()
        self.player_group = pygame.sprite.Group()
        self.enemy_group = pygame.sprite.Group()
        self.player_arrows = pygame.sprite.Group()
        self.enemy_projectiles = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        
        # Game state
        self.state = "MENU"  # MENU, PLAYING, PAUSED, GAME_OVER
        self.score = 0
        self.high_score = 0
        self.wave = 1
        self.lives = 3
        self.wave_in_progress = False
        self.wave_transition_active = False
        
        # Player
        self.player = None
        
        # Particle effects
        self.particles = ParticleSystem()
        
        # UI
        self.ui = UIManager()
        
        # Wave management
        self.wave_enemies_remaining = 0
        self.wave_spawn_timer = 0
        self.enemies_to_spawn = []
        
    def start_game(self):
        """Start a new game"""
        # Clear all sprites
        self.all_sprites.empty()
        self.player_group.empty()
        self.enemy_group.empty()
        self.player_arrows.empty()
        self.enemy_projectiles.empty()
        self.powerups.empty()
        self.particles.clear()
        
        # Reset game state
        self.score = 0
        self.wave = 1
        self.lives = 3
        self.wave_in_progress = False
        self.wave_transition_active = False
        
        # Create player
        self.player = Knight()
        self.player_group.add(self.player)
        self.all_sprites.add(self.player)
        
        # Start first wave
        self.start_wave()
        
        self.state = "PLAYING"
        
    def start_wave(self):
        """Initialize a new wave"""
        self.wave_in_progress = True
        self.wave_transition_active = True
        self.ui.reset_wave_transition()
        
        # Determine enemy composition based on wave
        self.enemies_to_spawn = []
        
        # Base number of enemies increases with wave
        base_enemies = 3 + self.wave * 2
        
        # Add dragons (fast shooters)
        dragon_count = min(2 + self.wave // 2, 8)
        for _ in range(dragon_count):
            self.enemies_to_spawn.append('dragon')
            
        # Add orcs (tanks that dive)
        orc_count = min(1 + self.wave // 3, 5)
        for _ in range(orc_count):
            self.enemies_to_spawn.append('orc')
            
        # Add mages (spread shooters) - appear from wave 2
        if self.wave >= 2:
            mage_count = min(self.wave - 1, 4)
            for _ in range(mage_count):
                self.enemies_to_spawn.append('mage')
                
        # Shuffle spawn order
        random.shuffle(self.enemies_to_spawn)
        self.wave_enemies_remaining = len(self.enemies_to_spawn)
        self.wave_spawn_timer = pygame.time.get_ticks()
        
    def spawn_enemy(self):
        """Spawn next enemy in wave"""
        if not self.enemies_to_spawn:
            return
            
        enemy_type = self.enemies_to_spawn.pop(0)
        
        # Spawn at random x position, above screen
        x = random.randint(50, SCREEN_WIDTH - 50)
        y = -60
        
        if enemy_type == 'dragon':
            enemy = Dragon(x, y)
        elif enemy_type == 'orc':
            enemy = Orc(x, y)
        elif enemy_type == 'mage':
            enemy = DarkMage(x, y)
        else:
            return
            
        self.enemy_group.add(enemy)
        self.all_sprites.add(enemy)
        
    def update(self, current_time):
        """Update game logic"""
        if self.state != "PLAYING":
            return
            
        # Handle wave transition
        if self.wave_transition_active:
            return  # Don't update game during transition
            
        # Spawn enemies
        if self.enemies_to_spawn:
            if current_time - self.wave_spawn_timer > 1000:  # Spawn every second
                self.spawn_enemy()
                self.wave_spawn_timer = current_time
                
        # Get player position for enemy AI
        player_pos = None
        if self.player and self.player.alive:
            player_pos = (self.player.rect.centerx, self.player.rect.centery)
            
        # Update player
        self.player_group.update(current_time)
        
        # Update enemies
        for enemy in self.enemy_group:
            enemy.update(player_pos, current_time)
            
            # Enemy shooting
            if enemy.can_shoot:
                projectile = enemy.shoot(current_time, player_pos)
                if projectile:
                    if isinstance(projectile, list):
                        for p in projectile:
                            self.enemy_projectiles.add(p)
                            self.all_sprites.add(p)
                    else:
                        self.enemy_projectiles.add(projectile)
                        self.all_sprites.add(projectile)
                        
        # Update projectiles
        self.player_arrows.update()
        self.enemy_projectiles.update()
        
        # Update powerups
        self.powerups.update()
        
        # Update particles
        self.particles.update()
        
        # Check collisions
        self._check_collisions()
        
        # Check wave completion
        if not self.enemies_to_spawn and len(self.enemy_group) == 0:
            self.wave += 1
            self.start_wave()
            
        # Check player death
        if self.player and not self.player.alive:
            self.lives -= 1
            if self.lives > 0:
                # Respawn player
                self.player = Knight()
                self.player_group.add(self.player)
                self.all_sprites.add(self.player)
            else:
                # Game over
                self.high_score = max(self.score, self.high_score)
                self.state = "GAME_OVER"
                
    def _check_collisions(self):
        """Handle all collision detection"""
        # Player arrows hitting enemies
        def hitbox_collided(e, a):
            e_hitbox = e.get_hitbox()
            a_hitbox = a.get_hitbox()
            if e_hitbox and a_hitbox:
                return e_hitbox.colliderect(a_hitbox)
            return False

        collisions = pygame.sprite.groupcollide(
            self.enemy_group, self.player_arrows,
            False, False,
            collided=hitbox_collided
        )
        
        for enemy, arrows in collisions.items():
            for arrow in arrows:
                if enemy.take_damage(arrow.damage):
                    # Enemy died
                    self.score += enemy.score_value
                    self.particles.spawn_explosion(
                        enemy.rect.centerx, enemy.rect.centery,
                        "enemy", 1.0
                    )
                    
                    # Chance to spawn powerup
                    if random.random() < 0.15:  # 15% chance
                        self._spawn_powerup(enemy.rect.centerx, enemy.rect.centery)
                        
                arrow.kill()
                
        # Enemy projectiles hitting player
        if self.player and self.player.alive:
            player_hitbox = self.player.get_hitbox()
            for projectile in self.enemy_projectiles:
                proj_hitbox = projectile.get_hitbox()
                if player_hitbox and proj_hitbox and player_hitbox.colliderect(proj_hitbox):
                    if self.player.take_damage(projectile.damage):
                        self.particles.spawn_explosion(
                            self.player.rect.centerx, self.player.rect.centery,
                            "player", 1.5
                        )
                    projectile.kill()

            # Enemy body collision with player
            for enemy in self.enemy_group:
                enemy_hitbox = enemy.get_hitbox()
                if player_hitbox and enemy_hitbox and player_hitbox.colliderect(enemy_hitbox):
                    if self.player.take_damage(25):  # Crash damage
                        self.particles.spawn_explosion(
                            self.player.rect.centerx, self.player.rect.centery,
                            "player", 1.5
                        )
                    enemy.take_damage(100)  # Enemy dies on crash

            # Powerup collection
            for powerup in self.powerups:
                if player_hitbox and powerup.rect and player_hitbox.colliderect(powerup.rect):
                    powerup.apply(self.player, pygame.time.get_ticks())
                    self.particles.spawn_sparkle(powerup.rect.centerx, powerup.rect.centery, "collect")
                    powerup.kill()
                    
    def _spawn_powerup(self, x, y):
        """Spawn a random powerup"""
        powerup_types = ["speed", "triple", "shield", "health"]
        weights = [0.25, 0.25, 0.25, 0.25]
        
        power_type = random.choices(powerup_types, weights)[0]
        powerup = PowerUp(x, y, power_type)
        self.powerups.add(powerup)
        self.all_sprites.add(powerup)
        
    def handle_input(self, keys, current_time):
        """Handle player input during gameplay"""
        if self.state != "PLAYING" or not self.player or not self.player.alive:
            return
            
        # Movement
        self.player.handle_input(keys)
        
        # Shooting
        if keys[pygame.K_SPACE]:
            arrows = self.player.shoot(current_time)
            for arrow in arrows:
                self.player_arrows.add(arrow)
                self.all_sprites.add(arrow)
                
    def draw(self, surface):
        """Render the game"""
        # Clear screen with dark background
        surface.fill(DARK_GRAY)
        
        # Draw background pattern (stone floor effect)
        for y in range(0, SCREEN_HEIGHT, 40):
            for x in range(0, SCREEN_WIDTH, 40):
                if (x // 40 + y // 40) % 2 == 0:
                    pygame.draw.rect(surface, (50, 45, 40), (x, y, 40, 40))
                    
        if self.state == "MENU":
            self.ui.draw_main_menu(surface)
            
        elif self.state in ["PLAYING", "PAUSED"]:
            # Draw game entities
            for sprite in self.all_sprites:
                sprite.draw(surface)
                
            # Draw particles
            self.particles.draw(surface)
            
            # Draw HUD
            if self.player:
                self.ui.draw_hud(surface, self.player, self.score, self.wave, self.lives)
                
            # Draw enemy health bars
            for enemy in self.enemy_group:
                self.ui.draw_health_bar(surface, enemy, enemy.rect.x, enemy.rect.y - 15)
                
            # Draw wave transition
            if self.wave_transition_active:
                self.wave_transition_active = self.ui.draw_wave_transition(surface, self.wave)
                
            # Draw pause overlay
            if self.state == "PAUSED":
                self.ui.draw_pause_menu(surface)
                
        elif self.state == "GAME_OVER":
            # Draw final game state
            for sprite in self.all_sprites:
                sprite.draw(surface)
            self.particles.draw(surface)
            
            # Draw game over screen
            self.ui.draw_game_over(surface, self.score, self.high_score)


def main():
    """Main entry point and game loop"""
    # Initialize pygame
    pygame.init()
    pygame.display.set_caption("Medieval Galaga - Defend the Realm")
    
    # Create game window
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    
    # Initialize game manager
    game = GameManager()
    
    # Main game loop
    running = True
    
    while running:
        current_time = pygame.time.get_ticks()
        mouse_pos = pygame.mouse.get_pos()
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game.state == "PLAYING":
                        game.state = "PAUSED"
                    elif game.state == "PAUSED":
                        game.state = "PLAYING"
                    elif game.state == "MENU":
                        running = False
                        
                # Space to start from menu
                if event.key == pygame.K_SPACE and game.state == "MENU":
                    game.start_game()
                    
            # Handle mouse clicks
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                action = game.ui.handle_click(event, game.state)
                
                if action == "START" or action == "RETRY" or action == "RESTART":
                    game.start_game()
                elif action == "QUIT":
                    running = False
                elif action == "RESUME":
                    game.state = "PLAYING"
                elif action == "MENU":
                    game.state = "MENU"
                    
        # Update button hover states
        game.ui.update_buttons(mouse_pos, game.state)
        
        # Handle gameplay input
        if game.state == "PLAYING":
            keys = pygame.key.get_pressed()
            game.handle_input(keys, current_time)
            
        # Update game logic
        game.update(current_time)
        
        # Render
        game.draw(screen)
        
        # Update display
        pygame.display.flip()
        
        # Cap FPS
        clock.tick(FPS)
        
    # Clean exit
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
