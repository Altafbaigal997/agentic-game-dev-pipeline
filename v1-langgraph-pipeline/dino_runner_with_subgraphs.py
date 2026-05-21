import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 300
GROUND_Y = 260
GROUND_HEIGHT = 40
BACKGROUND_COLOR = (255, 255, 255)  # White
GROUND_COLOR = (130, 90, 40)        # Brown

# Dino properties
DINO_WIDTH = 40
DINO_HEIGHT = 50
DINO_X = 80
DINO_JUMP_VELOCITY = -12
DINO_GRAVITY = 0.6
DINO_DUCK_HEIGHT = 25
DINO_COLOR = (0, 180, 0)            # Green

# Obstacle properties
CACTUS_WIDTH = 20
CACTUS_HEIGHT = 50
CACTUS_COLOR = (139, 0, 0)          # Dark red
PTERODACTYL_WIDTH = 50
PTERODACTYL_HEIGHT = 20
PTERODACTYL_COLOR = (0, 120, 255)   # Blue
PTERODACTYL_HEIGHTS = [100, 160, 200]

# Game speed
INITIAL_SPEED = 6
SPEED_INCREMENT = 0.002

# Spawn delay
MIN_SPAWN_DELAY = 1200  # ms
MAX_SPAWN_DELAY = 2000  # ms

# Font
FONT = pygame.font.Font(None, 36)

# Initialize screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Chrome Dino Runner")

# Global high score
high_score = 0

# Game state
class GameState:
    def __init__(self):
        self.score = 0
        self.game_speed = INITIAL_SPEED
        self.dino = Dino()
        self.obstacle = None
        self.spawn_delay = random.randint(MIN_SPAWN_DELAY, MAX_SPAWN_DELAY)
        self.game_over = False
        self.spawn_timer = 0
        self.frames_since_spawn = 0

class Dino:
    def __init__(self):
        self.x = DINO_X
        self.y = GROUND_Y - DINO_HEIGHT  # Start on ground
        self.height = DINO_HEIGHT
        self.velocity_y = 0
        self.is_ducking = False
        self.is_jumping = False
        self.is_on_ground = True
    
    def update(self):
        # Ducking
        if self.is_ducking:
            self.height = DINO_DUCK_HEIGHT
            self.y = GROUND_Y - self.height
        else:
            self.height = DINO_HEIGHT
            self.y = GROUND_Y - self.height
        
        # Jumping physics
        if self.is_jumping:
            self.velocity_y += DINO_GRAVITY
            self.y += self.velocity_y
            
            # Ground collision
            if self.y >= GROUND_Y - self.height:
                self.y = GROUND_Y - self.height
                self.velocity_y = 0
                self.is_jumping = False
                self.is_on_ground = True
    
    def jump(self):
        if self.is_on_ground:
            self.velocity_y = DINO_JUMP_VELOCITY
            self.is_jumping = True
            self.is_on_ground = False
    
    def duck(self):
        self.is_ducking = True
    
    def stand(self):
        self.is_ducking = False
    
    def draw(self):
        # Simple green rectangle for dino
        pygame.draw.rect(screen, DINO_COLOR, (self.x, self.y, DINO_WIDTH, self.height))
        
        # Add simple dino head and legs for visual appeal
        # Head
        pygame.draw.circle(screen, DINO_COLOR, (self.x + DINO_WIDTH, self.y + 15), 10)
        # Legs (when not ducking)
        if not self.is_ducking:
            pygame.draw.rect(screen, DINO_COLOR, (self.x + 5, self.y + self.height - 8, 5, 8))
            pygame.draw.rect(screen, DINO_COLOR, (self.x + DINO_WIDTH - 10, self.y + self.height - 8, 5, 8))

class Obstacle:
    def __init__(self, x, type):
        self.type = type  # "cactus" or "pterodactyl"
        self.x = x
        if type == "cactus":
            self.width = CACTUS_WIDTH
            self.height = CACTUS_HEIGHT
            self.y = GROUND_Y - self.height  # On top of ground
            self.color = CACTUS_COLOR
        else:  # pterodactyl
            self.width = PTERODACTYL_WIDTH
            self.height = PTERODACTYL_HEIGHT
            self.y = random.choice(PTERODACTYL_HEIGHTS)
            self.color = PTERODACTYL_COLOR
    
    def update(self, game_speed):
        self.x -= game_speed
    
    def draw(self):
        if self.type == "cactus":
            # Draw cactus body
            pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
            
            # Draw arms (two small rectangles on sides)
            arm_width = 5
            arm_height = 15
            # Left arm
            pygame.draw.rect(screen, self.color, (self.x - arm_width, self.y + 10, arm_width, arm_height))
            # Right arm
            pygame.draw.rect(screen, self.color, (self.x + self.width, self.y + 25, arm_width, arm_height))
            
        else:  # pterodactyl
            # Draw body
            pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
            
            # Draw wings as triangles
            # Left wing
            left_wing_points = [
                (self.x + 10, self.y + self.height // 2),
                (self.x - 15, self.y + 5),
                (self.x + 10, self.y + 5)
            ]
            pygame.draw.polygon(screen, self.color, left_wing_points)
            
            # Right wing
            right_wing_points = [
                (self.x + self.width - 10, self.y + self.height // 2),
                (self.x + self.width + 15, self.y + 5),
                (self.x + self.width - 10, self.y + 5)
            ]
            pygame.draw.polygon(screen, self.color, right_wing_points)

def spawn_obstacle():
    obstacle_type = random.choice(["cactus", "pterodactyl"])
    return Obstacle(SCREEN_WIDTH, obstacle_type)

def check_collision(dino, obstacle):
    if obstacle is None:
        return False
    dino_rect = pygame.Rect(dino.x, dino.y, DINO_WIDTH, dino.height)
    obstacle_rect = pygame.Rect(obstacle.x, obstacle.y, obstacle.width, obstacle.height)
    return dino_rect.colliderect(obstacle_rect)

def draw_ui(game_state):
    # Score
    score_text = FONT.render(f"Score: {int(game_state.score)}", True, (0, 0, 0))
    screen.blit(score_text, (10, 10))
    
    # High score
    high_score_text = FONT.render(f"High Score: {high_score}", True, (0, 0, 0))
    screen.blit(high_score_text, (10, 40))
    
    # Game over message
    if game_state.game_over:
        game_over_text = FONT.render("GAME OVER", True, (255, 0, 0))
        restart_text = FONT.render("Press R to Restart", True, (0, 0, 0))
        current_score_text = FONT.render(f"Score: {int(game_state.score)}", True, (0, 0, 0))
        
        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 60))
        screen.blit(current_score_text, (SCREEN_WIDTH // 2 - current_score_text.get_width() // 2, SCREEN_HEIGHT // 2 - 20))
        screen.blit(high_score_text, (SCREEN_WIDTH // 2 - high_score_text.get_width() // 2, SCREEN_HEIGHT // 2 + 20))
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 60))

def main():
    global high_score
    clock = pygame.time.Clock()
    game_state = GameState()
    
    running = True
    while running:
        dt = clock.tick(60)  # 60 FPS
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    if not game_state.game_over:
                        game_state.dino.jump()
                    else:
                        pass
                elif event.key == pygame.K_DOWN:
                    if not game_state.game_over:
                        game_state.dino.duck()
                elif event.key == pygame.K_r:
                    if game_state.game_over:
                        game_state = GameState()
                    else:
                        game_state = GameState()
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_DOWN:
                    game_state.dino.stand()
        
        # Update game state
        if not game_state.game_over:
            # Update dino
            game_state.dino.update()
            
            # Update game speed
            game_state.game_speed += SPEED_INCREMENT
            
            # Update obstacle
            if game_state.obstacle:
                game_state.obstacle.update(game_state.game_speed)
                
                # Check collision
                if check_collision(game_state.dino, game_state.obstacle):
                    game_state.game_over = True
                    if game_state.score > high_score:
                        high_score = game_state.score
                
                # Remove if off screen
                if game_state.obstacle and game_state.obstacle.x + game_state.obstacle.width < 0:
                    game_state.obstacle = None
            
            # Spawn new obstacle
            game_state.spawn_timer += dt
            if game_state.obstacle is None and game_state.spawn_timer >= game_state.spawn_delay:
                game_state.obstacle = spawn_obstacle()
                game_state.spawn_timer = 0
                game_state.spawn_delay = random.randint(MIN_SPAWN_DELAY, MAX_SPAWN_DELAY)
            
            # Update score (increment every 10 frames to match Chrome's pace)
            game_state.frames_since_spawn += 1
            if game_state.frames_since_spawn % 10 == 0:
                game_state.score += 1
        
        # Draw everything
        screen.fill(BACKGROUND_COLOR)
        
        # Draw ground
        pygame.draw.rect(screen, GROUND_COLOR, (0, GROUND_Y, SCREEN_WIDTH, GROUND_HEIGHT))
        
        # Draw dino
        game_state.dino.draw()
        
        # Draw obstacle
        if game_state.obstacle:
            game_state.obstacle.draw()
        
        # Draw UI
        draw_ui(game_state)
        
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()