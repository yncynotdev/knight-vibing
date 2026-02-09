"""
Medieval-themed UI System for Galaga Game
"""
import pygame
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    GOLD, DARK_RED, GRAY, DARK_GRAY,
    WHITE, BLACK, RED, GREEN, YELLOW,
    FONT_SIZE_SMALL, FONT_SIZE_MEDIUM, FONT_SIZE_LARGE
)


class Button:
    """Clickable button with hover effects"""
    
    def __init__(self, x, y, width, height, text, font_size=FONT_SIZE_MEDIUM):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = pygame.font.SysFont("arial", font_size, bold=True)
        self.hovered = False
        self.clicked = False
        
        # Medieval color scheme
        self.color_normal = (80, 60, 40)  # Stone brown
        self.color_hover = (120, 90, 60)   # Lighter stone
        self.color_border = GOLD
        self.color_text = GOLD
        self.color_text_hover = WHITE
        
    def update(self, mouse_pos):
        """Update hover state"""
        self.hovered = self.rect.collidepoint(mouse_pos)
        
    def draw(self, surface):
        """Draw button with medieval styling"""
        # Button background
        color = self.color_hover if self.hovered else self.color_normal
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        
        # Decorative border (double border for medieval look)
        pygame.draw.rect(surface, self.color_border, self.rect, width=3, border_radius=8)
        pygame.draw.rect(surface, DARK_GRAY, self.rect, width=1, border_radius=8)
        
        # Inner decorative line
        inner_rect = self.rect.inflate(-8, -8)
        pygame.draw.rect(surface, self.color_border, inner_rect, width=1, border_radius=4)
        
        # Text
        text_color = self.color_text_hover if self.hovered else self.color_text
        text_surface = self.font.render(self.text, True, text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        
        # Text shadow
        shadow_surface = self.font.render(self.text, True, BLACK)
        shadow_rect = shadow_surface.get_rect(center=(text_rect.centerx + 2, text_rect.centery + 2))
        surface.blit(shadow_surface, shadow_rect)
        surface.blit(text_surface, text_rect)
        
    def is_clicked(self, event):
        """Check if button was clicked"""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hovered:
                return True
        return False


class UIManager:
    """Manages all UI rendering for the game"""
    
    def __init__(self):
        # Initialize fonts (using system fonts)
        self.font_small = pygame.font.SysFont("arial", FONT_SIZE_SMALL)
        self.font_medium = pygame.font.SysFont("arial", FONT_SIZE_MEDIUM, bold=True)
        self.font_large = pygame.font.SysFont("arial", FONT_SIZE_LARGE, bold=True)
        self.font_title = pygame.font.SysFont("timesnewroman", 64, bold=True)
        
        # Medieval colors
        self.gold = GOLD
        self.dark_red = DARK_RED
        self.stone_gray = GRAY
        self.dark_stone = DARK_GRAY
        
        # Create buttons
        self._create_buttons()
        
        # Wave transition animation
        self.wave_transition_timer = 0
        self.wave_transition_alpha = 0
        
    def _create_buttons(self):
        """Create all UI buttons"""
        center_x = SCREEN_WIDTH // 2
        
        # Main menu buttons
        self.btn_start = Button(center_x - 100, 280, 200, 50, "ENTER THE REALM")
        self.btn_quit = Button(center_x - 100, 350, 200, 50, "ABANDON QUEST")
        
        # Pause menu buttons
        self.btn_resume = Button(center_x - 100, 220, 200, 50, "RESUME BATTLE")
        self.btn_restart = Button(center_x - 100, 290, 200, 50, "NEW QUEST")
        self.btn_quit_to_menu = Button(center_x - 100, 360, 200, 50, "RETURN TO CAMP")
        
        # Game over buttons
        self.btn_retry = Button(center_x - 100, 380, 200, 50, "TRY AGAIN")
        self.btn_main_menu = Button(center_x - 100, 450, 200, 50, "MAIN CAMP")
        
    def draw_hud(self, surface, player, score, wave, lives):
        """Draw heads-up display during gameplay"""
        # Semi-transparent background bar at top
        hud_bg = pygame.Surface((SCREEN_WIDTH, 50), pygame.SRCALPHA)
        hud_bg.fill((0, 0, 0, 128))
        surface.blit(hud_bg, (0, 0))
        
        # Score - displayed with medieval styling
        score_text = self.font_medium.render(f"GOLD: {score}", True, self.gold)
        surface.blit(score_text, (15, 10))
        
        # Wave indicator
        wave_text = self.font_medium.render(f"WAVE: {wave}", True, WHITE)
        wave_rect = wave_text.get_rect(centerx=SCREEN_WIDTH // 2, top=10)
        surface.blit(wave_text, wave_rect)
        
        # Lives (represented as knight helmets or shields)
        lives_text = self.font_medium.render(f"LIVES: ", True, WHITE)
        surface.blit(lives_text, (SCREEN_WIDTH - 150, 10))
        
        # Draw life icons
        for i in range(lives):
            # Draw small shield icon for each life
            shield_x = SCREEN_WIDTH - 80 + (i * 25)
            self._draw_shield_icon(surface, shield_x, 20, 15)
            
    def _draw_shield_icon(self, surface, x, y, size):
        """Draw a small shield icon for lives"""
        points = [
            (x, y - size//2),           # Top
            (x + size//2, y - size//4), # Right top
            (x + size//2, y + size//4), # Right bottom
            (x, y + size//2),           # Bottom
            (x - size//2, y + size//4), # Left bottom
            (x - size//2, y - size//4)  # Left top
        ]
        pygame.draw.polygon(surface, self.gold, points)
        pygame.draw.polygon(surface, WHITE, points, 2)
        
    def draw_health_bar(self, surface, entity, x, y, width=50, height=6):
        """Draw health bar overlay for entities"""
        if not hasattr(entity, 'health') or not hasattr(entity, 'max_health'):
            return
            
        health_percent = entity.health / entity.max_health
        
        # Background
        bg_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, DARK_GRAY, bg_rect)
        
        # Health fill
        fill_width = int(width * health_percent)
        if fill_width > 0:
            fill_rect = pygame.Rect(x, y, fill_width, height)
            # Color based on health percentage
            if health_percent > 0.6:
                color = GREEN
            elif health_percent > 0.3:
                color = YELLOW
            else:
                color = RED
            pygame.draw.rect(surface, color, fill_rect)
            
        # Border
        pygame.draw.rect(surface, WHITE, bg_rect, 1)
        
    def draw_main_menu(self, surface):
        """Draw main menu with medieval theme"""
        # Dark background overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((20, 10, 5, 200))
        surface.blit(overlay, (0, 0))
        
        # Decorative border
        border_margin = 30
        border_rect = pygame.Rect(
            border_margin, border_margin,
            SCREEN_WIDTH - border_margin * 2,
            SCREEN_HEIGHT - border_margin * 2
        )
        pygame.draw.rect(surface, self.gold, border_rect, width=4, border_radius=10)
        pygame.draw.rect(surface, self.dark_red, border_rect, width=2, border_radius=10)
        
        # Title with shadow
        title_shadow = self.font_title.render("MEDIEVAL GALAGA", True, BLACK)
        title = self.font_title.render("MEDIEVAL GALAGA", True, self.gold)
        
        # Decorative banner behind title
        banner_rect = pygame.Rect(SCREEN_WIDTH//2 - 250, 80, 500, 100)
        pygame.draw.rect(surface, self.dark_red, banner_rect, border_radius=5)
        pygame.draw.rect(surface, self.gold, banner_rect, width=3, border_radius=5)
        
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 130))
        surface.blit(title_shadow, (title_rect.x + 3, title_rect.y + 3))
        surface.blit(title, title_rect)
        
        # Subtitle
        subtitle = self.font_medium.render("DEFEND THE REALM", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 180))
        surface.blit(subtitle, subtitle_rect)
        
        # Draw buttons
        self.btn_start.draw(surface)
        self.btn_quit.draw(surface)
        
        # Instructions
        instructions = self.font_small.render("Arrow keys or WASD to move  |  SPACE to shoot", True, GRAY)
        inst_rect = instructions.get_rect(center=(SCREEN_WIDTH // 2, 500))
        surface.blit(instructions, inst_rect)
        
    def draw_pause_menu(self, surface):
        """Draw pause menu overlay"""
        # Semi-transparent dark overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        
        # Menu panel
        panel_rect = pygame.Rect(SCREEN_WIDTH//2 - 150, 100, 300, 350)
        pygame.draw.rect(surface, (40, 30, 20), panel_rect, border_radius=10)
        pygame.draw.rect(surface, self.gold, panel_rect, width=3, border_radius=10)
        
        # Title
        title = self.font_large.render("- BATTLE PAUSED -", True, self.gold)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        surface.blit(title, title_rect)
        
        # Draw buttons
        self.btn_resume.draw(surface)
        self.btn_restart.draw(surface)
        self.btn_quit_to_menu.draw(surface)
        
    def draw_game_over(self, surface, score, high_score=0):
        """Draw game over screen"""
        # Dark overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((20, 5, 5, 220))
        surface.blit(overlay, (0, 0))
        
        # Blood-red border
        border_margin = 40
        border_rect = pygame.Rect(
            border_margin, border_margin,
            SCREEN_WIDTH - border_margin * 2,
            SCREEN_HEIGHT - border_margin * 2
        )
        pygame.draw.rect(surface, self.dark_red, border_rect, width=5, border_radius=10)
        pygame.draw.rect(surface, self.gold, border_rect, width=2, border_radius=10)
        
        # "DEFEAT" title
        defeat_shadow = self.font_title.render("DEFEAT", True, BLACK)
        defeat = self.font_title.render("DEFEAT", True, RED)
        defeat_rect = defeat.get_rect(center=(SCREEN_WIDTH // 2, 150))
        surface.blit(defeat_shadow, (defeat_rect.x + 3, defeat_rect.y + 3))
        surface.blit(defeat, defeat_rect)
        
        # Subtitle
        subtitle = self.font_medium.render("THE REALM HAS FALLEN", True, GRAY)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 200))
        surface.blit(subtitle, subtitle_rect)
        
        # Score display
        score_panel = pygame.Rect(SCREEN_WIDTH//2 - 120, 240, 240, 80)
        pygame.draw.rect(surface, (40, 30, 20), score_panel, border_radius=8)
        pygame.draw.rect(surface, self.gold, score_panel, width=2, border_radius=8)
        
        score_text = self.font_medium.render(f"GOLD EARNED: {score}", True, self.gold)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 265))
        surface.blit(score_text, score_rect)
        
        high_score_text = self.font_small.render(f"BEST: {max(score, high_score)}", True, GRAY)
        high_rect = high_score_text.get_rect(center=(SCREEN_WIDTH // 2, 295))
        surface.blit(high_score_text, high_rect)
        
        # Draw buttons
        self.btn_retry.draw(surface)
        self.btn_main_menu.draw(surface)
        
    def draw_wave_transition(self, surface, wave):
        """Draw 'Wave X' announcement"""
        # Fade in/out effect
        current_time = pygame.time.get_ticks()
        if self.wave_transition_timer == 0:
            self.wave_transition_timer = current_time
            
        elapsed = current_time - self.wave_transition_timer
        
        # Animation duration: 2 seconds total
        if elapsed < 500:
            # Fade in
            alpha = int((elapsed / 500) * 255)
        elif elapsed < 1500:
            # Hold
            alpha = 255
        elif elapsed < 2000:
            # Fade out
            alpha = int(((2000 - elapsed) / 500) * 255)
        else:
            # Animation complete
            self.wave_transition_timer = 0
            return False
            
        # Create text with alpha
        wave_text = self.font_title.render(f"WAVE {wave}", True, self.gold)
        
        # Semi-transparent background
        bg_surface = pygame.Surface((SCREEN_WIDTH, 150), pygame.SRCALPHA)
        bg_surface.fill((0, 0, 0, min(alpha // 2, 200)))
        surface.blit(bg_surface, (0, SCREEN_HEIGHT // 2 - 75))
        
        # Draw text with alpha
        text_surface = pygame.Surface(wave_text.get_size(), pygame.SRCALPHA)
        text_surface.blit(wave_text, (0, 0))
        text_surface.set_alpha(alpha)
        
        text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        surface.blit(text_surface, text_rect)
        
        # Draw warning for higher waves
        if wave > 1:
            warning = self.font_medium.render("THE HORDE GROWS STRONGER!", True, RED)
            warning_surface = pygame.Surface(warning.get_size(), pygame.SRCALPHA)
            warning_surface.blit(warning, (0, 0))
            warning_surface.set_alpha(alpha)
            warning_rect = warning_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            surface.blit(warning_surface, warning_rect)
            
        return True
        
    def reset_wave_transition(self):
        """Reset wave transition animation"""
        self.wave_transition_timer = 0
        
    def update_buttons(self, mouse_pos, game_state):
        """Update button hover states based on current game state"""
        if game_state == "MENU":
            self.btn_start.update(mouse_pos)
            self.btn_quit.update(mouse_pos)
        elif game_state == "PAUSED":
            self.btn_resume.update(mouse_pos)
            self.btn_restart.update(mouse_pos)
            self.btn_quit_to_menu.update(mouse_pos)
        elif game_state == "GAME_OVER":
            self.btn_retry.update(mouse_pos)
            self.btn_main_menu.update(mouse_pos)
            
    def handle_click(self, event, game_state):
        """Handle button clicks and return action"""
        if game_state == "MENU":
            if self.btn_start.is_clicked(event):
                return "START"
            elif self.btn_quit.is_clicked(event):
                return "QUIT"
                
        elif game_state == "PAUSED":
            if self.btn_resume.is_clicked(event):
                return "RESUME"
            elif self.btn_restart.is_clicked(event):
                return "RESTART"
            elif self.btn_quit_to_menu.is_clicked(event):
                return "MENU"
                
        elif game_state == "GAME_OVER":
            if self.btn_retry.is_clicked(event):
                return "RETRY"
            elif self.btn_main_menu.is_clicked(event):
                return "MENU"
                
        return None
