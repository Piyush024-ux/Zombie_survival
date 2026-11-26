import pygame

# Initialize pygame
pygame.init()

# Screen
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Player Movement With Image")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Font
font = pygame.font.SysFont(None, 36)

# Player Image
player_size = 80

player_image = pygame.image.load(
    r"C:\Users\boy43\Downloads\fly.png"
).convert_alpha()

player_image = pygame.transform.scale(
    player_image,
    (player_size, player_size)
)

# Player Position
player_x = WIDTH // 2
player_y = HEIGHT // 2
player_speed = 5

# Game Variables
health = 100
score = 0
counter = 0

# Boundary Check Variable
touching_boundary = False

# Clock
clock = pygame.time.Clock()

# Game Loop
running = True

while running:

    clock.tick(60)

    # Fill Screen
    screen.fill(BLACK)

    # Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Movement
    keys = pygame.key.get_pressed()

    if keys[pygame.K_w] or keys[pygame.K_UP]:
        player_y -= player_speed

    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        player_y += player_speed

    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        player_x -= player_speed

    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        player_x += player_speed

    # Check Boundaries
    at_boundary = (
        player_x <= 0 or
        player_x >= WIDTH - player_size or
        player_y <= 0 or
        player_y >= HEIGHT - player_size
    )

    # Count Boundary Touches
    if at_boundary and not touching_boundary:
        counter += 1

    touching_boundary = at_boundary

    # Keep Player Inside Screen
    player_x = max(0, min(WIDTH - player_size, player_x))
    player_y = max(0, min(HEIGHT - player_size, player_y))

    # Draw Player Image
    screen.blit(player_image, (player_x, player_y))

    # Score Text
    score_text = font.render(
        f"Score: {score}",
        True,
        WHITE
    )
    screen.blit(score_text, (10, 10))

    # Health Text
    health_text = font.render(
        f"Health: {health}",
        True,
        WHITE
    )
    screen.blit(health_text, (10, 50))

    # Boundary Counter Text
    count_text = font.render(
        f"Boundary Touch: {counter}",
        True,
        WHITE
    )
    screen.blit(count_text, (10, 90))

    # Update Display
    pygame.display.update()

# Quit
pygame.quit()