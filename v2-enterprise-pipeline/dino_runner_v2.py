import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Game Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 300
GROUND_Y = 260
GROUND_HEIGHT = 40
DINO_SIZE = (40, 50)
DINO_START_X = 80
JUMP_VELOCITY = -12
GRAVITY = 0.6
DUCK_HEIGHT = 25
NORMAL_HEIGHT = 50
CACTUS_WIDTH = 20
CACTUS_HEIGHT = 50
PTERODACTYL_WIDTH = 50
PTERODACTYL_HEIGHT = 20
SPAWN_DELAY_MIN = 1200
SPAWN_DELAY_MAX = 2000
BASE_SPEED = 6
SPEED_INCREMENT = 0.002
SCORE_BOOST_THRESHOLD = 500
SCORE_BOOST_AMOUNT = 0.5
DAY_NIGHT_CYCLE_INTERVAL = 500
HIGH_SCORE_FILE = "high_score.txt"

# Colors
WHITE = (255, 255, 255)
DARK_BLUE = (20, 20, 40)
BROWN = (139, 69, 19)
DARK_GREY = (60, 60, 60)
GREEN = (0, 128, 0)
DARK_RED = (139, 0, 0)
BLUE = (0, 0, 255)

# Game State
dino_x = DINO_START_X
dino_y = GROUND_Y - DINO_SIZE[1]
dino_vy = 0
dino_is_ducking = False
obstacle = None
obstacle_spawn_time = pygame.time.get_ticks()
cluster_size = 1
score = 0
speed = BASE_SPEED
is_night = False
frame_count = 0
running = True

# High Score
try:
    with open(HIGH_SCORE_FILE, 'r') as file:
        high_score = int(file.read())
except FileNotFoundError:
    high_score = 0

# Pygame Setup
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                if dino_y >= GROUND_Y - DINO_SIZE[1]:
                    dino_vy = JUMP_VELOCITY
            elif event.key == pygame.K_DOWN:
                dino_is_ducking = True
            elif event.key == pygame.K_r:
                dino_x = DINO_START_X
                dino_y = GROUND_Y - DINO_SIZE[1]
                dino_vy = 0
                dino_is_ducking = False
                obstacle = None
                obstacle_spawn_time = pygame.time.get_ticks()
                cluster_size = 1
                score = 0
                speed = BASE_SPEED
                is_night = False
                frame_count = 0
        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_DOWN:
                dino_is_ducking = False

    # Update Game State
    dino_vy += GRAVITY
    dino_y += dino_vy
    if dino_y >= GROUND_Y - DINO_SIZE[1]:
        dino_y = GROUND_Y - DINO_SIZE[1]
        dino_vy = 0

    if dino_is_ducking:
        dino_y = GROUND_Y - DUCK_HEIGHT

    score += 1

    # Update speed — base + gradual accumulation + score tier boost
    speed = BASE_SPEED + (score * SPEED_INCREMENT) + (score // SCORE_BOOST_THRESHOLD) * SCORE_BOOST_AMOUNT

    if obstacle is None and pygame.time.get_ticks() - obstacle_spawn_time > random.randint(SPAWN_DELAY_MIN, SPAWN_DELAY_MAX):
        obstacle_spawn_time = pygame.time.get_ticks()
        cluster_size = random.randint(2, 3)
        obstacle_type = random.choice(['cactus', 'pterodactyl'])
        if obstacle_type == 'cactus':
            obstacle_x = SCREEN_WIDTH
            obstacle_y = GROUND_Y - CACTUS_HEIGHT
            obstacle_width = CACTUS_WIDTH
            obstacle_height = CACTUS_HEIGHT
        else:
            obstacle_x = SCREEN_WIDTH
            obstacle_y = random.choice([100, 160, 200])
            obstacle_width = PTERODACTYL_WIDTH
            obstacle_height = PTERODACTYL_HEIGHT
        obstacle = {'x': obstacle_x, 'y': obstacle_y, 'type': obstacle_type, 'width': obstacle_width, 'height': obstacle_height, 'cluster_size': cluster_size}

    if obstacle is not None:
        obstacle['x'] -= speed
        if obstacle['x'] < -obstacle['width']:
            obstacle = None
            obstacle_spawn_time = pygame.time.get_ticks()

    # Check Collision
    if obstacle is not None:
        dino_rect = pygame.Rect(dino_x, dino_y, DINO_SIZE[0], DINO_SIZE[1])
        obstacle_rect = pygame.Rect(obstacle['x'], obstacle['y'], obstacle['width'], obstacle['height'])
        if dino_rect.colliderect(obstacle_rect):
            screen.fill(DARK_BLUE)
            game_over_text = font.render('GAME OVER', True, (0, 0, 0))
            score_text = font.render(f'Score: {score}', True, (0, 0, 0))
            high_score_text = font.render(f'High Score: {high_score}', True, (0, 0, 0))
            restart_text = font.render('Press R to restart', True, (0, 0, 0))
            screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT // 2 - 50))
            screen.blit(score_text, (SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT // 2 - 10))
            screen.blit(high_score_text, (SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT // 2 + 30))
            screen.blit(restart_text, (SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT // 2 + 70))
            pygame.display.flip()
            waiting = True
            while waiting:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                        waiting = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_r:
                            waiting = False
                            dino_x = DINO_START_X
                            dino_y = GROUND_Y - DINO_SIZE[1]
                            dino_vy = 0
                            dino_is_ducking = False
                            obstacle = None
                            obstacle_spawn_time = pygame.time.get_ticks()
                            cluster_size = 1
                            score = 0
                            speed = BASE_SPEED
                            is_night = False
                            frame_count = 0

    # Update High Score
    if score > high_score:
        high_score = score
        with open(HIGH_SCORE_FILE, 'w') as file:
            file.write(str(high_score))

    # Draw Game
    frame_count += 1
    if frame_count % DAY_NIGHT_CYCLE_INTERVAL == 0:
        is_night = not is_night
    if is_night:
        screen.fill(DARK_BLUE)
        pygame.draw.rect(screen, DARK_GREY, (0, GROUND_Y, SCREEN_WIDTH, GROUND_HEIGHT))
    else:
        screen.fill(WHITE)
        pygame.draw.rect(screen, BROWN, (0, GROUND_Y, SCREEN_WIDTH, GROUND_HEIGHT))
    if dino_is_ducking:
        pygame.draw.rect(screen, GREEN, (dino_x, dino_y, DINO_SIZE[0], DUCK_HEIGHT))
    else:
        pygame.draw.rect(screen, GREEN, (dino_x, dino_y, DINO_SIZE[0], DINO_SIZE[1]))
    if obstacle is not None:
        for i in range(obstacle['cluster_size']):
            if obstacle['type'] == 'cactus':
                pygame.draw.rect(screen, DARK_RED, (obstacle['x'] + i * (obstacle['width'] + 10), obstacle['y'], obstacle['width'], obstacle['height']))
            else:
                pygame.draw.rect(screen, BLUE, (obstacle['x'] + i * (obstacle['width'] + 10), obstacle['y'], obstacle['width'], obstacle['height']))
    score_text = font.render(f'Score: {score}', True, (0, 0, 0))
    high_score_text = font.render(f'High Score: {high_score}', True, (0, 0, 0))
    screen.blit(score_text, (10, 10))
    screen.blit(high_score_text, (10, 40))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()