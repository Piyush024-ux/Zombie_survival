import pygame
import random
import math

pygame.init()

WIDTH = 1000
HEIGHT = 650
FPS = 60
START_LIVES = 5

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Aim Master - Reflex & Accuracy Challenge")

clock = pygame.time.Clock()

# =========================
# FONTS
# =========================
FONT = pygame.font.SysFont("arial", 24)
SMALL_FONT = pygame.font.SysFont("arial", 18)
TITLE_FONT = pygame.font.SysFont("arial", 58, bold=True)

# =========================
# COLORS
# =========================
BACKGROUND = (18, 22, 32)
WHITE = (245, 245, 245)
RED = (220, 60, 60)
DARK_RED = (130, 30, 30)
YELLOW = (245, 205, 70)
GREEN = (70, 210, 120)
BLUE = (70, 150, 235)
GRAY = (120, 125, 140)

# =========================
# HIGH SCORE
# =========================
HIGH_SCORE_FILE = "highscore.txt"


def load_high_score():

    try:
        with open(HIGH_SCORE_FILE, "r") as file:
            return int(file.read())

    except:
        return 0


def save_high_score(score):

    with open(HIGH_SCORE_FILE, "w") as file:
        file.write(str(score))


high_score = load_high_score()


# =========================
# TEXT
# =========================
def draw_text(text, font, color, position):

    text_surface = font.render(str(text), True, color)

    text_rect = text_surface.get_rect(
        center=position
    )

    screen.blit(text_surface, text_rect)


# =========================
# BUTTON
# =========================
def draw_button(rect, text, color):

    pygame.draw.rect(
        screen,
        color,
        rect,
        border_radius=12
    )

    draw_text(
        text,
        FONT,
        WHITE,
        rect.center
    )


# =========================
# CREATE TARGET
# =========================
def create_target(radius):

    margin = radius + 10

    x = random.randint(
        margin,
        WIDTH - margin
    )

    y = random.randint(
        120 + radius,
        HEIGHT - margin
    )

    return x, y


# =========================
# DRAW TARGET
# =========================
def draw_target(x, y, radius):

    pygame.draw.circle(
        screen,
        WHITE,
        (x, y),
        radius + 4
    )

    pygame.draw.circle(
        screen,
        DARK_RED,
        (x, y),
        radius
    )

    pygame.draw.circle(
        screen,
        RED,
        (x, y),
        radius - 5
    )

    pygame.draw.circle(
        screen,
        WHITE,
        (x, y),
        max(2, radius // 2)
    )

    pygame.draw.circle(
        screen,
        RED,
        (x, y),
        max(2, radius // 3)
    )


# =========================
# HUD
# =========================
def draw_hud(
    score,
    hits,
    clicks,
    lives,
    time_left
):

    pygame.draw.rect(
        screen,
        (25, 30, 43),
        (0, 0, WIDTH, 85)
    )

    pygame.draw.line(
        screen,
        GRAY,
        (0, 84),
        (WIDTH, 84),
        2
    )

    if clicks > 0:
        accuracy = hits / clicks * 100
    else:
        accuracy = 0

    draw_text(
        f"Score: {score}",
        FONT,
        WHITE,
        (100, 40)
    )

    draw_text(
        f"Hits: {hits}",
        FONT,
        WHITE,
        (260, 40)
    )

    draw_text(
        f"Accuracy: {accuracy:.1f}%",
        FONT,
        WHITE,
        (450, 40)
    )

    draw_text(
        f"Time: {max(0, time_left):.1f}s",
        FONT,
        WHITE,
        (650, 40)
    )

    draw_text(
        f"Lives: {lives}",
        FONT,
        WHITE,
        (850, 40)
    )


# =====================================================
# START SCREEN
# =====================================================
def start_screen():

    while True:

        screen.fill(BACKGROUND)

        draw_text(
            "AIM MASTER",
            TITLE_FONT,
            WHITE,
            (WIDTH // 2, 120)
        )

        draw_text(
            "Reflex & Accuracy Challenge",
            FONT,
            YELLOW,
            (WIDTH // 2, 180)
        )

        draw_text(
            "Select Game Time",
            FONT,
            WHITE,
            (WIDTH // 2, 250)
        )

        # Time options
        times = [10, 20, 30, 40, 50, 60]

        buttons = []

        start_x = 150
        y = 320

        for i, time in enumerate(times):

            x = start_x + i * 140

            button = pygame.Rect(
                x,
                y,
                110,
                55
            )

            buttons.append(
                (button, time)
            )

            draw_button(
                button,
                f"{time}s",
                BLUE
            )

        draw_text(
            f"High Score: {high_score}",
            FONT,
            YELLOW,
            (WIDTH // 2, 470)
        )

        draw_text(
            "Click a time to start the game",
            SMALL_FONT,
            GRAY,
            (WIDTH // 2, 520)
        )

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                pygame.quit()
                exit()

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    for button, selected_time in buttons:

                        if button.collidepoint(event.pos):

                            return selected_time


# =====================================================
# GAME
# =====================================================
def play_game(game_time):

    global high_score

    score = 0
    hits = 0
    clicks = 0
    lives = START_LIVES

    target_radius = 40

    target_x, target_y = create_target(target_radius)

    start_time = pygame.time.get_ticks()

    # Time when the current target appeared
    target_start_time = pygame.time.get_ticks()

    # Target will stay visible for 1 seconds
    TARGET_LIFETIME = 1

    running = True

    while running:

        current_time = pygame.time.get_ticks()

        elapsed_time = (
            current_time - start_time
        ) / 1000

        time_left = game_time - elapsed_time
        target_age = (
                             current_time - target_start_time
                     ) / 1000

        if target_age >= TARGET_LIFETIME:
            # Target disappears
            target_x, target_y = create_target(
                target_radius
            )

            # Reset target timer
            target_start_time = current_time
        # Time finished
        if time_left <= 0:
            break

        # Difficulty
        target_radius = max(
            15,
            40 - (score // 100) * 2
        )

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                pygame.quit()
                exit()

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    clicks += 1

                    mouse_x, mouse_y = event.pos

                    distance = math.sqrt(
                        (mouse_x - target_x) ** 2 +
                        (mouse_y - target_y) ** 2
                    )

                    # HIT
                    if distance <= target_radius:

                        hits += 1

                        points = 10

                        # Bonus for smaller targets
                        if target_radius <= 25:
                            points += 5

                        if target_radius <= 20:
                            points += 10

                        score += points

                        target_x, target_y = create_target(
                            target_radius
                        )
                        target_start_time = pygame.time.get_ticks()

                    # MISS
                    else:

                        lives -= 1

                        if lives <= 0:

                            running = False

        screen.fill(BACKGROUND)

        draw_hud(
            score,
            hits,
            clicks,
            lives,
            time_left
        )

        draw_target(
            target_x,
            target_y,
            target_radius
        )

        pygame.display.flip()

        clock.tick(FPS)

    # Accuracy
    if clicks > 0:
        accuracy = hits / clicks * 100
    else:
        accuracy = 0

    # High score
    if score > high_score:

        high_score = score

        save_high_score(score)

    return (
        score,
        hits,
        clicks,
        accuracy,
        high_score,
        game_time
    )


# =====================================================
# GAME OVER
# =====================================================
def game_over_screen(results):

    score, hits, clicks, accuracy, best_score, game_time = results

    while True:

        screen.fill(BACKGROUND)

        draw_text(
            "GAME OVER",
            TITLE_FONT,
            WHITE,
            (WIDTH // 2, 90)
        )

        draw_text(
            f"Game Time: {game_time} seconds",
            FONT,
            YELLOW,
            (WIDTH // 2, 155)
        )

        draw_text(
            f"Final Score: {score}",
            FONT,
            WHITE,
            (WIDTH // 2, 220)
        )

        draw_text(
            f"Targets Hit: {hits}",
            FONT,
            WHITE,
            (WIDTH // 2, 265)
        )

        draw_text(
            f"Total Clicks: {clicks}",
            FONT,
            WHITE,
            (WIDTH // 2, 310)
        )

        draw_text(
            f"Accuracy: {accuracy:.1f}%",
            FONT,
            WHITE,
            (WIDTH // 2, 355)
        )

        draw_text(
            f"High Score: {best_score}",
            FONT,
            YELLOW,
            (WIDTH // 2, 400)
        )

        play_again_button = pygame.Rect(
            WIDTH // 2 - 220,
            475,
            200,
            60
        )

        quit_button = pygame.Rect(
            WIDTH // 2 + 20,
            475,
            200,
            60
        )

        draw_button(
            play_again_button,
            "PLAY AGAIN",
            GREEN
        )

        draw_button(
            quit_button,
            "QUIT",
            RED
        )

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                pygame.quit()
                exit()

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    if play_again_button.collidepoint(
                        event.pos
                    ):

                        return True

                    if quit_button.collidepoint(
                        event.pos
                    ):

                        return False


# =====================================================
# MAIN
# =====================================================
def main():

    while True:

        # Select time
        selected_time = start_screen()

        # Start game
        results = play_game(
            selected_time
        )

        # Game over
        play_again = game_over_screen(
            results
        )

        if not play_again:
            break

    pygame.quit()


# =====================================================
# RUN
# =====================================================
if __name__ == "__main__":

    main()