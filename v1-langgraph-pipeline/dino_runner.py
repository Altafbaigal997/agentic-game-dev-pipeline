import pygame
import random

# Constants
WIDTH, HEIGHT = 800, 300
GROUND_Y = 260
WHITE = (255, 255, 255)
BROWN = (139, 69, 19)
GREEN = (0, 128, 0)
DARK_RED = (139, 0, 0)
BLUE = (0, 0, 139)

class Dino:
    def __init__(self):
        self.x = 80
        self.y = GROUND_Y - 50
        self.width = 40
        self.height = 50
        self.vy = 0
        self.ducking = False
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def update(self):
        self.vy += 0.6
        self.y += self.vy
        if self.y > GROUND_Y - self.height:
            self.y = GROUND_Y - self.height
            self.vy = 0
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def jump(self):
        self.vy = -12

    def draw(self, screen):
        pygame.draw.rect(screen, GREEN, (self.x, self.y, self.width, self.height))

class Cactus:
    def __init__(self):
        self.x = WIDTH
        self.y = GROUND_Y - 50
        self.width = 20
        self.height = 50
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def update(self, speed):
        self.x -= speed
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def draw(self, screen):
        pygame.draw.rect(screen, DARK_RED, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(screen, DARK_RED, (self.x - 5, self.y + 15, 5, 5))
        pygame.draw.rect(screen, DARK_RED, (self.x + self.width, self.y + 15, 5, 5))

class Pterodactyl:
    def __init__(self):
        self.x = WIDTH
        self.y = random.choice([100, 160, 200])
        self.width = 50
        self.height = 20
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def update(self, speed):
        self.x -= speed
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def draw(self, screen):
        pygame.draw.rect(screen, BLUE, (self.x, self.y, self.width, self.height))
        pygame.draw.polygon(screen, BLUE, [(self.x + 10, self.y + self.height), (self.x + self.width - 10, self.y + self.height), (self.x + self.width / 2, self.y + self.height + 10)])

def draw_text(screen, text, x, y):
    font = pygame.font.Font(None, 36)
    text_surface = font.render(text, True, (0, 0, 0))
    screen.blit(text_surface, (x, y))

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    dino = Dino()
    obstacle = None
    score = 0
    high_score = 0
    speed = 6
    obstacle_spawn_time = 0

    running = True
    game_over = False
    while running:
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    dino.jump()
                elif event.key == pygame.K_DOWN:
                    dino.ducking = True
                elif event.key == pygame.K_r and game_over:
                    game_over = False
                    score = 0
                    speed = 6
                    obstacle = None
                    dino = Dino()
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_DOWN:
                    dino.ducking = False

        screen.fill(WHITE)

        if not game_over:
            dino.update()
            if dino.ducking:
                dino.height = 25
            else:
                dino.height = 50
            dino.rect.height = dino.height

            if obstacle is None and pygame.time.get_ticks() - obstacle_spawn_time > random.randint(1200, 2000):
                obstacle_spawn_time = pygame.time.get_ticks()
                if random.random() < 0.5:
                    obstacle = Cactus()
                else:
                    obstacle = Pterodactyl()

            if obstacle is not None:
                obstacle.update(speed)
                if obstacle.rect.right < 0:
                    obstacle = None if obstacle.rect.right < 0 else obstacle

            if obstacle is not None and dino.rect.colliderect(obstacle.rect):
                game_over = True

            speed += 0.002

            score += 1
            if score > high_score:
                high_score = score

        pygame.draw.rect(screen, BROWN, (0, GROUND_Y, WIDTH, 40))

        if obstacle is not None:
            obstacle.draw(screen)

        dino.draw(screen)

        draw_text(screen, str(score), 10, 10)
        draw_text(screen, "High Score: " + str(high_score), 10, 50)
        if game_over:
            draw_text(screen, "GAME OVER", WIDTH / 2 - 100, HEIGHT / 2)
            draw_text(screen, "Press R to Restart", WIDTH / 2 - 100, HEIGHT / 2 + 100)

        pygame.display.flip()

        clock.tick(60)

if __name__ == "__main__":
    main()