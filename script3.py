import pygame

# Initialize pygame
pygame.init()

# Screen
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Boundary Counter Game")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)

# Font
font = pygame.font.SysFont(None, 36)

# Player
player_size = 40
player_x = WIDTH // 2
player_y = HEIGHT // 2
player_speed = 5

# Counter
touch_count = 0
touching_wall = False

clock = pygame.time.Clock()

running = True

while running:
    clock.tick(60)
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

    # Check if touching any wall
    is_touching = (
        player_x <= 0 or
        player_x >= WIDTH - player_size or
        player_y <= 0 or
        player_y >= HEIGHT - player_size
    )

    # Count only once per touch
    if is_touching and not touching_wall:
        touch_count += 1
        touching_wall = True

    if not is_touching:
        touching_wall = False

    # Keep player inside screen
    player_x = max(0, min(WIDTH - player_size, player_x))
    player_y = max(0, min(HEIGHT - player_size, player_y))

    # Draw player
    pygame.draw.rect(
        screen,
        GREEN,
        (player_x, player_y, player_size, player_size)
    )

    # Display counter
    counter_text = font.render(
        f"Wall Touches: {touch_count}/10",
        True,
        WHITE
    )
    screen.blit(counter_text, (10, 10))

    # Game Over
    if touch_count >= 10:
        over_text = font.render("GAME OVER", True, RED)
        screen.blit(over_text, (WIDTH // 2 - 100, HEIGHT // 2))
        pygame.display.update()
        pygame.time.delay(2000)
        running = False

    pygame.display.update()

pygame.quit()