import tkinter as tk
import random

WIDTH = 600
HEIGHT = 400

player_x = 300
player_y = 200

zombies = []
score = 0
health = 100

root = tk.Tk()
root.title("Zombie Survival")

canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="black")
canvas.pack()

score_label = tk.Label(root, text="Score: 0 | Health: 100")
score_label.pack()

player = canvas.create_rectangle(
    player_x, player_y,
    player_x + 20, player_y + 20,
    fill="green"
)

def spawn_zombie():
    side = random.choice(["top", "bottom", "left", "right"])

    if side == "top":
        x = random.randint(0, WIDTH)
        y = 0
    elif side == "bottom":
        x = random.randint(0, WIDTH)
        y = HEIGHT
    elif side == "left":
        x = 0
        y = random.randint(0, HEIGHT)
    else:
        x = WIDTH
        y = random.randint(0, HEIGHT)

    zombie = canvas.create_rectangle(
        x, y, x + 20, y + 20,
        fill="red"
    )

    zombies.append(zombie)

def move_player(event):
    global player_x, player_y

    if event.keysym == "Up":
        player_y -= 15
    elif event.keysym == "Down":
        player_y += 15
    elif event.keysym == "Left":
        player_x -= 15
    elif event.keysym == "Right":
        player_x += 15

    player_x = max(0, min(WIDTH - 20, player_x))
    player_y = max(0, min(HEIGHT - 20, player_y))

    canvas.coords(
        player,
        player_x, player_y,
        player_x + 20, player_y + 20
    )

def shoot(event):
    global score

    hit = False

    for zombie in zombies[:]:
        zx1, zy1, zx2, zy2 = canvas.coords(zombie)

        if abs(zx1 - player_x) < 80 and abs(zy1 - player_y) < 80:
            canvas.delete(zombie)
            zombies.remove(zombie)
            score += 1
            hit = True
            break

def update_game():
    global health

    for zombie in zombies[:]:

        zx1, zy1, zx2, zy2 = canvas.coords(zombie)

        dx = player_x - zx1
        dy = player_y - zy1

        if dx != 0:
            zx1 += dx / abs(dx) * 2
            zx2 += dx / abs(dx) * 2

        if dy != 0:
            zy1 += dy / abs(dy) * 2
            zy2 += dy / abs(dy) * 2

        canvas.coords(zombie, zx1, zy1, zx2, zy2)

        if abs(zx1 - player_x) < 20 and abs(zy1 - player_y) < 20:
            health -= 1

    score_label.config(
        text=f"Score: {score} | Health: {health}"
    )

    if health <= 0:
        canvas.create_text(
            WIDTH//2,
            HEIGHT//2,
            text="GAME OVER",
            fill="white",
            font=("Arial", 30)
        )
        return

    if random.randint(1, 40) == 1:
        spawn_zombie()

    root.after(50, update_game)

root.bind("<Key>", move_player)
root.bind("<space>", shoot)

for _ in range(5):
    spawn_zombie()

update_game()

root.mainloop()