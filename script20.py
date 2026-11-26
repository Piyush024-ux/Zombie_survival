"""
=============================================================================
COURSE PROJECT: 2D TOP-DOWN ZOMBIE SURVIVAL GAME
Course: CS201 - Object-Oriented Programming & Game Architecture
Student Name: Piyush Thakur
Registration Number: 12516769
Program: B.Tech Computer Science & Engineering
Department of Computer Science & Engineering, Lovely Professional University
=============================================================================
Academic Highlights (CS201 Evaluation Criteria):
1. Object-Oriented Programming (OOP):
   - Base class 'Entity' defining shared attributes (position, health, speed)
   - Inherited by 'Player' and 'Zombie' classes
   - Polymorphism through specialized zombie subclasses:
     * 'FastZombie': High speed, low health
     * 'TankZombie': High health, slow speed
     * 'BossZombie': Massive boss entity with enrage behavior
2. Applied Mathematics & Physics:
   - 360-degree aiming using trigonometry: math.atan2(dy, dx)
   - Directional vector normalization to eliminate diagonal speed exploit
   - Circle-based Euclidean distance collision detection (math.hypot)
3. Gameplay Mechanics:
   - Player sprint & stamina management (Hold SHIFT)
   - Rapid-Fire M4A1 Assault Rifle starter weapon with hold-to-shoot
   - Dynamic 5-wave progression system culminating in a Goliath Boss fight
   - Elaborate celebratory Victory Screen upon completing Wave 5
   - Developer shortcut: Press CTRL + SHIFT + ENTER or 'B' for Boss Wave
=============================================================================
"""

import pygame
import math
import random
import sys

# =============================================================================
# 1. CONSTANTS & CONFIGURATION
# =============================================================================
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "Zombie Survival: Outbreak (CS201 Student Project)"

# Color Definitions (RGB)
COLOR_BG = (28, 32, 40)
COLOR_GRID = (36, 42, 54)
COLOR_WHITE = (240, 240, 245)
COLOR_BLACK = (15, 15, 20)
COLOR_GRAY = (120, 125, 135)
COLOR_DARK_GRAY = (50, 55, 65)

COLOR_PLAYER = (52, 152, 219)  # Blue
COLOR_GUN = (180, 190, 200)  # Silver gun barrel
COLOR_STAMINA = (46, 204, 113)  # Green/Emerald
COLOR_STAMINA_LOW = (230, 126, 34)  # Orange warning

COLOR_ZOMBIE = (46, 180, 80)  # Standard Zombie (Green)
COLOR_FAST = (231, 76, 60)  # Fast Zombie (Red)
COLOR_TANK = (30, 100, 50)  # Tank Zombie (Dark Olive)
COLOR_BOSS = (155, 89, 182)  # Boss Zombie (Purple)
COLOR_BOSS_ENRAGE = (192, 57, 43)  # Enraged Boss (Crimson)

COLOR_BULLET = (241, 196, 15)  # Yellow / Gold
COLOR_HEALTH_BAR = (231, 76, 60)
COLOR_HEALTH_FILL = (46, 204, 113)


# =============================================================================
# 2. AUDIO SYNTHESIS (Zero External File Dependencies)
# =============================================================================
def generate_simple_tone(frequency, duration=0.1, volume=0.25):
    """
    Generates an in-memory sound tone using mathematical sine wave calculation.
    Ensures the game runs out-of-the-box on any lab computer without audio files.
    """
    try:
        sample_rate = 22050
        num_samples = int(sample_rate * duration)
        samples = bytearray()
        for i in range(num_samples):
            t = i / sample_rate
            raw_val = math.sin(2.0 * math.pi * frequency * t)
            decay = 1.0 - (i / num_samples)
            sample_val = int(raw_val * decay * volume * 32767)
            samples += int.to_bytes(sample_val if sample_val >= 0 else 65536 + sample_val, 2, 'little')
        return pygame.mixer.Sound(buffer=bytes(samples))
    except Exception:
        return None


def generate_victory_fanfare():
    """
    Synthesizes an upbeat 4-note victory arpeggio (C5 -> E5 -> G5 -> C6)
    in pure Python. Celebrates completing Wave 5 without audio files.
    """
    try:
        sample_rate = 22050
        duration = 0.65
        num_samples = int(sample_rate * duration)
        samples = bytearray()
        notes = [
            (0.00, 0.15, 523.25),
            (0.15, 0.30, 659.25),
            (0.30, 0.45, 784.00),
            (0.45, 0.65, 1046.50)
        ]
        for i in range(num_samples):
            t = i / sample_rate
            val = 0.0
            for start, end, freq in notes:
                if start <= t < end:
                    note_t = t - start
                    env = math.exp(-note_t * 5.0)
                    val = math.sin(2.0 * math.pi * freq * note_t) * env * 0.35
                    break
            sample_val = int(max(-1.0, min(1.0, val)) * 32767)
            samples += int.to_bytes(sample_val if sample_val >= 0 else 65536 + sample_val, 2, 'little')
        return pygame.mixer.Sound(buffer=bytes(samples))
    except Exception:
        return None


# =============================================================================
# 3. BASE CLASS: Entity (OOP Inheritance Demonstration)
# =============================================================================
class Entity:
    """
    Abstract base class representing any living object in the game.
    Demonstrates OOP Encapsulation and Inheritance.
    """

    def __init__(self, x, y, radius, speed, health, color):
        self.x = float(x)
        self.y = float(y)
        self.radius = radius
        self.speed = speed
        self.health = float(health)
        self.max_health = float(health)
        self.color = color

    def take_damage(self, amount):
        """Reduces health and prevents it from falling below zero."""
        self.health = max(0.0, self.health - amount)

    def is_alive(self):
        """Returns True if the entity has health remaining."""
        return self.health > 0.0

    def draw_health_bar(self, screen, x, y, width=40, height=5):
        """Draws a standard green/red health bar above an entity."""
        if self.health < self.max_health:
            health_pct = max(0.0, self.health / self.max_health)
            pygame.draw.rect(screen, COLOR_HEALTH_BAR, (x - width // 2, y, width, height))
            pygame.draw.rect(screen, COLOR_HEALTH_FILL, (x - width // 2, y, int(width * health_pct), height))

    def update(self):
        pass

    def draw(self, screen):
        pass


# =============================================================================
# 4. PLAYER CLASS (Derived from Entity)
# =============================================================================
class Player(Entity):
    """
    The player character controlled by keyboard and mouse.
    Implements vector normalization, sprint mechanics, and mouse aiming.
    """

    def __init__(self, x, y):
        super().__init__(x, y, radius=18, speed=4.0, health=100.0, color=COLOR_PLAYER)
        self.sprint_speed = 6.8
        self.walk_speed = 4.0

        # Stamina System
        self.stamina = 100.0
        self.max_stamina = 100.0
        self.stamina_drain = 0.75
        self.stamina_regen = 0.40
        self.is_sprinting = False

        # Aiming & Weapons (Weapon 1 = M4A1 Assault Rifle default)
        self.angle = 0.0
        self.current_weapon = 1
        self.shoot_cooldown = 0
        self.score = 0
        self.kills = 0

    def handle_input(self, keys):
        """
        Handles keyboard input and normalizes diagonal movement vectors.
        Prevents the Pythagorean diagonal speed exploit (1.414x speed).
        """
        dx = 0.0
        dy = 0.0

        if keys[pygame.K_w] or keys[pygame.K_UP]:    dy -= 1.0
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy += 1.0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx -= 1.0
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1.0

        # Vector Normalization
        if dx != 0.0 and dy != 0.0:
            length = math.hypot(dx, dy)
            dx /= length
            dy /= length

        # Sprint logic with stamina management
        shift_held = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        is_moving = (dx != 0.0 or dy != 0.0)

        if shift_held and is_moving and self.stamina > 2.0:
            self.is_sprinting = True
            current_speed = self.sprint_speed
            self.stamina = max(0.0, self.stamina - self.stamina_drain)
        else:
            self.is_sprinting = False
            current_speed = self.walk_speed
            if self.stamina < self.max_stamina:
                self.stamina = min(self.max_stamina, self.stamina + self.stamina_regen)

        # Apply displacement
        self.x += dx * current_speed
        self.y += dy * current_speed

        # Screen boundaries clamping
        self.x = max(self.radius, min(SCREEN_WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(SCREEN_HEIGHT - self.radius, self.y))

    def update_aim(self, mouse_pos):
        """Calculates 360-degree rotation angle towards cursor using math.atan2."""
        mx, my = mouse_pos
        self.angle = math.atan2(my - self.y, mx - self.x)

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def draw(self, screen):
        """Draws player body, gun barrel, and direction indicator."""
        gun_length = 24
        gun_end_x = self.x + math.cos(self.angle) * gun_length
        gun_end_y = self.y + math.sin(self.angle) * gun_length
        pygame.draw.line(screen, COLOR_GUN, (self.x, self.y), (gun_end_x, gun_end_y), 6)

        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, COLOR_WHITE, (int(self.x), int(self.y)), self.radius, 2)


# =============================================================================
# 5. BULLET CLASS
# =============================================================================
class Bullet:
    """Represents a fired projectile moving with constant ballistic velocity."""

    def __init__(self, x, y, angle, speed=16.0, damage=28.0):
        self.x = float(x)
        self.y = float(y)
        self.speed = speed
        self.damage = damage
        self.radius = 4
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed

    def update(self):
        self.x += self.vx
        self.y += self.vy

    def is_offscreen(self):
        return self.x < -10 or self.x > SCREEN_WIDTH + 10 or self.y < -10 or self.y > SCREEN_HEIGHT + 10

    def draw(self, screen):
        pygame.draw.circle(screen, COLOR_BULLET, (int(self.x), int(self.y)), self.radius)


# =============================================================================
# 6. ZOMBIE BASE CLASS & POLYMORPHIC SUBCLASSES
# =============================================================================
class Zombie(Entity):
    """Base Zombie class demonstrating path-tracking movement towards player."""

    def __init__(self, x, y, radius=16, speed=2.0, health=50.0, color=COLOR_ZOMBIE, damage=10.0, score_val=10):
        super().__init__(x, y, radius, speed, health, color)
        self.damage = damage
        self.score_val = score_val

    def update(self, player):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)

        if dist > 0.0:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, COLOR_BLACK, (int(self.x), int(self.y)), self.radius, 2)
        self.draw_health_bar(screen, self.x, self.y - self.radius - 8, width=self.radius * 2, height=4)


class FastZombie(Zombie):
    """Polymorphic Variant 1: Fast Runner."""

    def __init__(self, x, y):
        super().__init__(x, y, radius=13, speed=3.7, health=28.0, color=COLOR_FAST, damage=8.0, score_val=15)


class TankZombie(Zombie):
    """Polymorphic Variant 2: Tank Brute."""

    def __init__(self, x, y):
        super().__init__(x, y, radius=24, speed=1.2, health=140.0, color=COLOR_TANK, damage=22.0, score_val=30)


class BossZombie(Zombie):
    """Polymorphic Variant 3: Goliath Boss Zombie."""

    def __init__(self, x, y):
        super().__init__(x, y, radius=38, speed=1.0, health=500.0, color=COLOR_BOSS, damage=35.0, score_val=100)
        self.is_enraged = False

    def update(self, player):
        if self.health < (self.max_health * 0.5) and not self.is_enraged:
            self.is_enraged = True
            self.speed = 1.8
            self.color = COLOR_BOSS_ENRAGE

        super().update(player)

    def draw(self, screen):
        super().draw(screen)
        pygame.draw.circle(screen, COLOR_BLACK, (int(self.x), int(self.y)), int(self.radius * 0.45))


# =============================================================================
# 7. PARTICLE EFFECTS & CELEBRATION CONFETTI
# =============================================================================
class Particle:
    """Simple combat particle for hit and death effects."""

    def __init__(self, x, y, color):
        self.x = float(x)
        self.y = float(y)
        self.color = color
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(1.5, 4.5)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.radius = random.randint(2, 4)
        self.life = random.randint(12, 24)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, screen):
        if self.life > 0:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)


class ConfettiParticle:
    """Celebratory confetti particle for the fancy victory screen."""

    def __init__(self, x=None, y=None):
        self.x = float(x if x is not None else random.randint(0, SCREEN_WIDTH))
        self.y = float(y if y is not None else random.randint(-40, SCREEN_HEIGHT // 2))
        self.vx = random.uniform(-1.8, 1.8)
        self.vy = random.uniform(1.8, 4.2)
        self.color = random.choice([
            (241, 196, 15),  # Gold
            (46, 204, 113),  # Emerald
            (52, 152, 219),  # Blue / Cyan
            (231, 76, 60),  # Ruby Red
            (155, 89, 182),  # Purple
            (240, 240, 245),  # Sparkle White
        ])
        self.size_w = random.randint(5, 9)
        self.size_h = random.randint(3, 6)
        self.angle = random.uniform(0.0, 360.0)
        self.spin = random.uniform(-4.0, 4.0)

    def update(self):
        self.x += self.vx + math.sin(self.y * 0.04) * 0.8
        self.y += self.vy
        self.angle += self.spin
        if self.y > SCREEN_HEIGHT + 15:
            self.y = -10.0
            self.x = float(random.randint(0, SCREEN_WIDTH))

    def draw(self, screen):
        surf = pygame.Surface((self.size_w, self.size_h), pygame.SRCALPHA)
        surf.fill(self.color)
        rot_surf = pygame.transform.rotate(surf, self.angle)
        rect = rot_surf.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(rot_surf, rect)


# =============================================================================
# 8. MASTER GAME CLASS
# =============================================================================
class Game:
    """Orchestrates the game state machine, wave progression, and graphics."""

    def __init__(self):
        pygame.init()
        pygame.mixer.init(frequency=22050, size=-16, channels=1)

        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.font_title = pygame.font.SysFont("arial", 38, bold=True)
        self.font_large = pygame.font.SysFont("arial", 28, bold=True)
        self.font_hud = pygame.font.SysFont("arial", 18, bold=True)
        self.font_small = pygame.font.SysFont("arial", 14)

        # Procedural Sound Effects
        self.sound_shoot = generate_simple_tone(600, 0.08, 0.25)
        self.sound_hit = generate_simple_tone(180, 0.06, 0.20)
        self.sound_zombie = generate_simple_tone(110, 0.14, 0.18)
        self.sound_wave = generate_simple_tone(440, 0.25, 0.30)
        self.sound_victory = generate_victory_fanfare()

        # Celebration confetti for fancy victory screen
        self.confetti = []

        # Game State: 'MENU', 'PLAYING', 'GAME_OVER', 'VICTORY'
        self.state = "MENU"
        self.reset_game()

    def reset_game(self):
        """Initializes a new playthrough session."""
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.bullets = []
        self.zombies = []
        self.particles = []
        self.confetti = []

        self.wave = 1
        self.max_waves = 5
        self.wave_intermission_timer = 0
        self.spawn_wave(self.wave)

    def play_sfx(self, sound):
        if sound:
            try:
                sound.play()
            except Exception:
                pass

    def spawn_zombie_at_edge(self, zombie_type):
        side = random.randint(0, 3)
        if side == 0:
            x, y = random.randint(0, SCREEN_WIDTH), -30
        elif side == 1:
            x, y = SCREEN_WIDTH + 30, random.randint(0, SCREEN_HEIGHT)
        elif side == 2:
            x, y = random.randint(0, SCREEN_WIDTH), SCREEN_HEIGHT + 30
        else:
            x, y = -30, random.randint(0, SCREEN_HEIGHT)

        if zombie_type == "fast":
            return FastZombie(x, y)
        elif zombie_type == "tank":
            return TankZombie(x, y)
        elif zombie_type == "boss":
            return BossZombie(x, y)
        else:
            return Zombie(x, y)

    def spawn_wave(self, wave_num):
        self.play_sfx(self.sound_wave)
        self.zombies.clear()

        if wave_num == 1:
            for _ in range(6):
                self.zombies.append(self.spawn_zombie_at_edge("normal"))
        elif wave_num == 2:
            for _ in range(8):
                self.zombies.append(self.spawn_zombie_at_edge("normal"))
            for _ in range(2):
                self.zombies.append(self.spawn_zombie_at_edge("fast"))
        elif wave_num == 3:
            for _ in range(10):
                self.zombies.append(self.spawn_zombie_at_edge("normal"))
            for _ in range(4):
                self.zombies.append(self.spawn_zombie_at_edge("fast"))
            self.zombies.append(self.spawn_zombie_at_edge("tank"))
        elif wave_num == 4:
            for _ in range(12):
                self.zombies.append(self.spawn_zombie_at_edge("normal"))
            for _ in range(6):
                self.zombies.append(self.spawn_zombie_at_edge("fast"))
            for _ in range(2):
                self.zombies.append(self.spawn_zombie_at_edge("tank"))
        elif wave_num == 5:
            # BOSS LEVEL: Goliath Boss + 4 Runners
            self.zombies.append(self.spawn_zombie_at_edge("boss"))
            for _ in range(4):
                self.zombies.append(self.spawn_zombie_at_edge("fast"))

    def trigger_boss_cheat(self):
        """Developer Shortcut: CTRL + SHIFT + ENTER or 'B' -> Jump to Boss Wave."""
        self.wave = 5
        self.player.health = self.player.max_health
        self.player.stamina = self.player.max_stamina
        self.spawn_wave(5)
        self.state = "PLAYING"

    def shoot_weapon(self):
        """Fires bullets according to the equipped weapon (Weapon 1 = Rapid M4A1)."""
        if self.player.shoot_cooldown > 0:
            return

        p = self.player
        base_angle = p.angle

        if p.current_weapon == 1:
            # Weapon 1: M4A1 Assault Rifle (Rapid-fire starter gun with continuous auto-fire)
            jitter = random.uniform(-0.04, 0.04)
            self.bullets.append(Bullet(p.x, p.y, base_angle + jitter, speed=17.5, damage=28.0))
            p.shoot_cooldown = 5  # ~12 shots per second rapid continuous fire
            self.play_sfx(self.sound_shoot)

        elif p.current_weapon == 2:
            # Weapon 2: Combat Shotgun (5-pellet radial spread)
            spread_angles = [-0.22, -0.11, 0.0, 0.11, 0.22]
            for offset in spread_angles:
                self.bullets.append(Bullet(p.x, p.y, base_angle + offset, speed=13.0, damage=18.0))
            p.shoot_cooldown = 32
            self.play_sfx(self.sound_shoot)

        elif p.current_weapon == 3:
            # Weapon 3: Vector SMG (Hyper rapid-fire spray)
            jitter = random.uniform(-0.08, 0.08)
            self.bullets.append(Bullet(p.x, p.y, base_angle + jitter, speed=18.0, damage=20.0))
            p.shoot_cooldown = 3  # 20 shots per second
            self.play_sfx(self.sound_shoot)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

                if self.state == "MENU":
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.state = "PLAYING"
                elif self.state in ("GAME_OVER", "VICTORY"):
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.reset_game()
                        self.state = "PLAYING"
                elif self.state == "PLAYING":
                    # Weapon Switching Hotkeys
                    if event.key == pygame.K_1:
                        self.player.current_weapon = 1
                    elif event.key == pygame.K_2:
                        self.player.current_weapon = 2
                    elif event.key == pygame.K_3:
                        self.player.current_weapon = 3

                    # Developer Cheat Check: CTRL + SHIFT + ENTER or 'B'
                    mods = pygame.key.get_mods()
                    ctrl_pressed = (mods & pygame.KMOD_CTRL)
                    shift_pressed = (mods & pygame.KMOD_SHIFT)
                    if (ctrl_pressed and shift_pressed and event.key == pygame.K_RETURN) or (event.key == pygame.K_b):
                        self.trigger_boss_cheat()

        return True

    def update_physics(self):
        if self.state != "PLAYING":
            return

        keys = pygame.key.get_pressed()
        self.player.handle_input(keys)
        self.player.update_aim(pygame.mouse.get_pos())

        # Continuous firing when holding Left Mouse Button
        if pygame.mouse.get_pressed()[0]:
            self.shoot_weapon()

        # Update bullets
        for b in self.bullets[:]:
            b.update()
            if b.is_offscreen():
                self.bullets.remove(b)

        # Update particles
        for part in self.particles[:]:
            part.update()
            if part.life <= 0:
                self.particles.remove(part)

        # Update zombies and check collisions
        for z in self.zombies[:]:
            z.update(self.player)

            # 1. Circle-Circle Collision: Zombie vs Player
            dist_to_player = math.hypot(z.x - self.player.x, z.y - self.player.y)
            if dist_to_player < (z.radius + self.player.radius):
                self.player.take_damage(0.45)
                if not self.player.is_alive():
                    self.state = "GAME_OVER"

            # 2. Circle-Circle Collision: Bullets vs Zombie
            for b in self.bullets[:]:
                dist_to_bullet = math.hypot(z.x - b.x, z.y - b.y)
                if dist_to_bullet < (z.radius + b.radius):
                    z.take_damage(b.damage)
                    self.play_sfx(self.sound_hit)

                    for _ in range(4):
                        self.particles.append(Particle(b.x, b.y, COLOR_HEALTH_BAR))

                    if b in self.bullets:
                        self.bullets.remove(b)

                    # Zombie elimination
                    if not z.is_alive():
                        self.player.score += z.score_val
                        self.player.kills += 1
                        for _ in range(12):
                            self.particles.append(Particle(z.x, z.y, z.color))
                        if z in self.zombies:
                            self.zombies.remove(z)
                        break

        # Wave completion check
        if len(self.zombies) == 0:
            if self.wave < self.max_waves:
                self.wave += 1
                self.spawn_wave(self.wave)
            else:
                if self.state != "VICTORY":
                    self.state = "VICTORY"
                    self.play_sfx(self.sound_victory)
                    self.confetti = [ConfettiParticle() for _ in range(80)]

    def draw_hud(self):
        p = self.player

        # Top Bar Background
        pygame.draw.rect(self.screen, COLOR_BLACK, (0, 0, SCREEN_WIDTH, 44))
        pygame.draw.line(self.screen, COLOR_DARK_GRAY, (0, 44), (SCREEN_WIDTH, 44), 2)

        # Wave & Score Counters
        wave_txt = self.font_hud.render(f"WAVE: {self.wave}/{self.max_waves}", True, COLOR_WHITE)
        score_txt = self.font_hud.render(f"SCORE: {p.score}", True, COLOR_BULLET)
        kills_txt = self.font_hud.render(f"KILLS: {p.kills}", True, COLOR_WHITE)
        self.screen.blit(wave_txt, (20, 12))
        self.screen.blit(score_txt, (180, 12))
        self.screen.blit(kills_txt, (340, 12))

        # Current Weapon Display
        weapon_names = {1: "1: M4A1 Assault Rifle (Rapid)", 2: "2: Shotgun (Buckshot)", 3: "3: Vector SMG (Hyper-Fire)"}
        w_txt = self.font_hud.render(f"WEAPON: {weapon_names[p.current_weapon]}", True, (80, 200, 255))
        self.screen.blit(w_txt, (SCREEN_WIDTH - 300, 12))

        # Bottom Left: Player Health & Stamina Bars
        bar_x, bar_y = 20, SCREEN_HEIGHT - 55
        bar_w, bar_h = 180, 16

        # Health Bar
        pygame.draw.rect(self.screen, COLOR_DARK_GRAY, (bar_x, bar_y, bar_w, bar_h))
        hp_pct = max(0.0, p.health / p.max_health)
        pygame.draw.rect(self.screen, COLOR_HEALTH_FILL, (bar_x, bar_y, int(bar_w * hp_pct), bar_h))
        pygame.draw.rect(self.screen, COLOR_WHITE, (bar_x, bar_y, bar_w, bar_h), 2)
        hp_txt = self.font_small.render(f"HEALTH: {int(p.health)}/{int(p.max_health)}", True, COLOR_WHITE)
        self.screen.blit(hp_txt, (bar_x + 6, bar_y + 1))

        # Stamina Bar
        stamina_y = bar_y + 24
        pygame.draw.rect(self.screen, COLOR_DARK_GRAY, (bar_x, stamina_y, bar_w, 10))
        stm_pct = max(0.0, p.stamina / p.max_stamina)
        stm_col = COLOR_STAMINA if p.stamina > 20 else COLOR_STAMINA_LOW
        pygame.draw.rect(self.screen, stm_col, (bar_x, stamina_y, int(bar_w * stm_pct), 10))
        pygame.draw.rect(self.screen, COLOR_WHITE, (bar_x, stamina_y, bar_w, 10), 1)

        # Developer Cheat Notice
        cheat_hint = self.font_small.render("[B] Boss Wave Shortcut (Dev Cheat)", True, COLOR_GRAY)
        self.screen.blit(cheat_hint, (SCREEN_WIDTH - 240, SCREEN_HEIGHT - 25))

        # If Boss Wave: Display Massive Boss Health Bar at Top
        if self.wave == 5:
            for z in self.zombies:
                if isinstance(z, BossZombie):
                    boss_bar_w = 400
                    boss_bar_h = 16
                    boss_bar_x = (SCREEN_WIDTH - boss_bar_w) // 2
                    boss_bar_y = 56
                    pygame.draw.rect(self.screen, COLOR_DARK_GRAY, (boss_bar_x, boss_bar_y, boss_bar_w, boss_bar_h))
                    b_pct = max(0.0, z.health / z.max_health)
                    b_col = COLOR_BOSS_ENRAGE if z.is_enraged else COLOR_BOSS
                    pygame.draw.rect(self.screen, b_col, (boss_bar_x, boss_bar_y, int(boss_bar_w * b_pct), boss_bar_h))
                    pygame.draw.rect(self.screen, COLOR_WHITE, (boss_bar_x, boss_bar_y, boss_bar_w, boss_bar_h), 2)
                    boss_label = self.font_small.render("GOLIATH BOSS" + (" (ENRAGED!)" if z.is_enraged else ""), True,
                                                        COLOR_WHITE)
                    self.screen.blit(boss_label, (boss_bar_x + 10, boss_bar_y - 18))

    def render(self):
        self.screen.fill(COLOR_BG)

        # Floor grid pattern
        grid_step = 64
        for x in range(0, SCREEN_WIDTH, grid_step):
            pygame.draw.line(self.screen, COLOR_GRID, (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, grid_step):
            pygame.draw.line(self.screen, COLOR_GRID, (0, y), (SCREEN_WIDTH, y))

        if self.state == "PLAYING":
            for part in self.particles: part.draw(self.screen)
            for b in self.bullets:      b.draw(self.screen)
            for z in self.zombies:      z.draw(self.screen)
            self.player.draw(self.screen)
            self.draw_hud()

        elif self.state == "MENU":
            t1 = self.font_title.render("2D ZOMBIE SURVIVAL: OUTBREAK", True, COLOR_WHITE)
            t2 = self.font_hud.render("CS201: Object-Oriented Programming Course Project", True, COLOR_BULLET)
            t3 = self.font_hud.render("Student: Piyush Thakur (Reg: 12516769) - CSE Dept, LPU", True, (80, 200, 255))
            t4 = self.font_large.render("PRESS ENTER OR SPACE TO START", True, COLOR_STAMINA)

            self.screen.blit(t1, ((SCREEN_WIDTH - t1.get_width()) // 2, 200))
            self.screen.blit(t2, ((SCREEN_WIDTH - t2.get_width()) // 2, 260))
            self.screen.blit(t3, ((SCREEN_WIDTH - t3.get_width()) // 2, 290))
            self.screen.blit(t4, ((SCREEN_WIDTH - t4.get_width()) // 2, 400))

            instr = [
                "Controls: WASD / Arrow Keys = Move  |  Hold SHIFT = Sprint",
                "Mouse Cursor = 360 Aim  |  Left Click = Fire Weapon (Hold for Auto-Fire)",
                "Number Keys [1, 2, 3] = Switch Weapon (M4A1 Assault Rifle, Shotgun, Vector SMG)",
                "Dev Shortcut: Press 'B' or [CTRL + SHIFT + ENTER] to trigger Boss Wave"
            ]
            for i, line in enumerate(instr):
                txt = self.font_small.render(line, True, COLOR_GRAY)
                self.screen.blit(txt, ((SCREEN_WIDTH - txt.get_width()) // 2, 500 + i * 24))

        elif self.state == "GAME_OVER":
            t1 = self.font_title.render("GAME OVER - YOU WERE OVERRUN", True, COLOR_FAST)
            t2 = self.font_large.render(f"Final Score: {self.player.score}  |  Kills: {self.player.kills}", True,
                                        COLOR_WHITE)
            t3 = self.font_hud.render("PRESS ENTER TO RETRY", True, COLOR_STAMINA)
            self.screen.blit(t1, ((SCREEN_WIDTH - t1.get_width()) // 2, 260))
            self.screen.blit(t2, ((SCREEN_WIDTH - t2.get_width()) // 2, 330))
            self.screen.blit(t3, ((SCREEN_WIDTH - t3.get_width()) // 2, 400))

        elif self.state == "VICTORY":
            # 1. Update and draw celebration confetti across the arena
            for c in self.confetti:
                c.update()
                c.draw(self.screen)

            # 2. Semi-transparent darkened arena backdrop
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((12, 16, 24, 215))
            self.screen.blit(overlay, (0, 0))

            # 3. Fancy Ornate Victory Card Panel
            card_w, card_h = 720, 520
            card_x = (SCREEN_WIDTH - card_w) // 2
            card_y = (SCREEN_HEIGHT - card_h) // 2

            # Metallic card body with gold trim
            pygame.draw.rect(self.screen, (22, 26, 36), (card_x, card_y, card_w, card_h), border_radius=16)
            pygame.draw.rect(self.screen, COLOR_BULLET, (card_x, card_y, card_w, card_h), width=3, border_radius=16)
            pygame.draw.rect(self.screen, (80, 160, 240), (card_x + 4, card_y + 4, card_w - 8, card_h - 8), width=1,
                             border_radius=14)

            # Top Decorative Ribbon & Stars
            stars_surf = self.font_hud.render("★ ★ ★  OUTBREAK ERADICATED  ★ ★ ★", True, COLOR_BULLET)
            self.screen.blit(stars_surf, stars_surf.get_rect(center=(SCREEN_WIDTH // 2, card_y + 36)))

            # Main Victory Headline
            vic_title = self.font_title.render("VICTORY - YOU SURVIVED!", True, COLOR_STAMINA)
            self.screen.blit(vic_title, vic_title.get_rect(center=(SCREEN_WIDTH // 2, card_y + 78)))

            vic_sub = self.font_small.render("THE GOLIATH OVERLORD HAS BEEN SLAIN - ALL 5 WAVES CLEARED!", True,
                                             COLOR_WHITE)
            self.screen.blit(vic_sub, vic_sub.get_rect(center=(SCREEN_WIDTH // 2, card_y + 112)))

            # Inner Stats Debriefing Box
            stats_box = pygame.Rect(card_x + 40, card_y + 136, card_w - 80, 250)
            pygame.draw.rect(self.screen, (15, 18, 25), stats_box, border_radius=10)
            pygame.draw.rect(self.screen, (55, 65, 80), stats_box, width=1, border_radius=10)

            # Stats Header
            box_title = self.font_hud.render("MISSION DEBRIEFING & EVALUATION", True, (80, 200, 255))
            self.screen.blit(box_title, (stats_box.x + 20, stats_box.y + 16))
            pygame.draw.line(self.screen, (50, 60, 75), (stats_box.x + 20, stats_box.y + 42),
                             (stats_box.right - 20, stats_box.y + 42), 1)

            # Stats Rows
            stats = [
                ("Final Combat Score", f"{self.player.score:,} PTS", COLOR_BULLET),
                ("Zombies Exterminated", f"{self.player.kills} Undead", COLOR_WHITE),
                ("Waves Completed", f"{self.wave} / {self.max_waves} (100% Cleared)", COLOR_STAMINA),
                ("Survivor Evaluation", "GRADE A+ (LEGENDARY SURVIVOR)", COLOR_BULLET),
                ("Evacuation Status", "Extraction Chopper Landed | Safe Zone Secured", (80, 220, 160)),
            ]

            sy = stats_box.y + 56
            for label, value, val_color in stats:
                lbl_surf = self.font_small.render(label, True, COLOR_GRAY)
                val_surf = self.font_hud.render(value, True, val_color)
                self.screen.blit(lbl_surf, (stats_box.x + 24, sy))
                self.screen.blit(val_surf, (stats_box.right - val_surf.get_width() - 24, sy - 2))
                sy += 36

            # Pulsing Animated Restart Prompt
            pulse = (math.sin(pygame.time.get_ticks() * 0.006) + 1.0) * 0.5
            prompt_color = (
                int(200 + 55 * pulse),
                int(180 + 75 * pulse),
                int(60 + 195 * pulse)
            )
            restart_surf = self.font_large.render("PRESS [ENTER] OR [SPACE] TO PLAY AGAIN", True, prompt_color)
            self.screen.blit(restart_surf, restart_surf.get_rect(center=(SCREEN_WIDTH // 2, card_y + 435)))

            esc_hint = self.font_small.render("Press ESC to Exit to Desktop", True, COLOR_GRAY)
            self.screen.blit(esc_hint, esc_hint.get_rect(center=(SCREEN_WIDTH // 2, card_y + 480)))

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            running = self.handle_events()
            self.update_physics()
            self.render()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()