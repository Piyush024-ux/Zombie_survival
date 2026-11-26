"""
=============================================================================
CS201: 2D TOP-DOWN ZOMBIE SURVIVAL SIMULATION
Architecture: Object-Oriented Programming (OOP) & Applied Game Physics
Author / Student: Computer Science & Engineering (2nd Year)
=============================================================================
Academic Highlights:
1. OOP Design: Base 'Entity' class inherited by Player and Zombie subclasses.
2. Vector Physics: Trigonometric mouse aiming (math.atan2) & vector normalization.
3. Audio Synthesis: Procedural sine-wave audio (zero external asset dependencies).
4. Finite State Machine: MENU -> PLAYING -> GAME_OVER / VICTORY states.
5. Developer Shortcut: Press 'B' or 'CTRL + SHIFT + ENTER' to jump to Boss Wave.
=============================================================================
"""

import pygame
import math
import random
import sys

# =============================================================================
# 1. CONSTANTS & SYSTEM CONFIGURATION
# =============================================================================
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "Zombie Survival: Outbreak (CS201 Project)"

# Color Palette (RGB)
COLOR_BG          = (28, 32, 40)
COLOR_GRID        = (36, 42, 54)
COLOR_WHITE       = (240, 240, 245)
COLOR_BLACK       = (15, 15, 20)
COLOR_GRAY        = (120, 125, 135)
COLOR_DARK_GRAY   = (50, 55, 65)

COLOR_PLAYER      = (52, 152, 219)   # Blue
COLOR_GUN         = (180, 190, 200)  # Gun barrel
COLOR_STAMINA     = (46, 204, 113)   # Green/Emerald
COLOR_STAMINA_LOW = (230, 126, 34)   # Warning Orange

COLOR_ZOMBIE      = (46, 180, 80)    # Standard Zombie
COLOR_FAST        = (231, 76, 60)    # Fast Runner
COLOR_TANK        = (30, 100, 50)    # Armored Tank
COLOR_BOSS        = (155, 89, 182)   # Boss Goliath
COLOR_BOSS_ENRAGE = (192, 57, 43)    # Enraged Boss

COLOR_BULLET      = (241, 196, 15)   # Gold/Yellow
COLOR_HEALTH_BAR  = (231, 76, 60)
COLOR_HEALTH_FILL = (46, 204, 113)

# =============================================================================
# 2. PROCEDURAL SOUND SYNTHESIZER (Zero Missing File Errors)
# =============================================================================
def generate_simple_tone(frequency, duration=0.08, volume=0.22):
    """
    Generates sound waves in-memory using math.sin(2 * pi * f * t).
    Guarantees the project runs on any computer without missing audio files.
    """
    try:
        sample_rate = 22050
        num_samples = int(sample_rate * duration)
        samples = bytearray()
        for i in range(num_samples):
            t = i / sample_rate
            raw_val = math.sin(2 * math.pi * frequency * t)
            decay = 1.0 - (i / num_samples)  # Smooth decay to prevent click pops
            sample_val = int(raw_val * decay * volume * 32767)
            samples += int.to_bytes(sample_val if sample_val >= 0 else 65536 + sample_val, 2, 'little')
        return pygame.mixer.Sound(buffer=bytes(samples))
    except Exception:
        return None

# =============================================================================
# 3. BASE CLASS: Entity (OOP Inheritance Demonstration)
# =============================================================================
class Entity:
    """
    Abstract base class representing any living entity in the world.
    Demonstrates Encapsulation of coordinates, physics bounds, and health.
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
        """Reduces health safely without dropping below 0."""
        self.health = max(0.0, self.health - amount)

    def is_alive(self):
        """Returns boolean status of entity vitality."""
        return self.health > 0.0

    def draw_health_bar(self, screen, x, y, width=40, height=5):
        """Renders an entity health bar."""
        if self.health < self.max_health:
            pct = max(0.0, self.health / self.max_health)
            pygame.draw.rect(screen, COLOR_HEALTH_BAR, (x - width // 2, y, width, height))
            pygame.draw.rect(screen, COLOR_HEALTH_FILL, (x - width // 2, y, int(width * pct), height))

# =============================================================================
# 4. PLAYER CLASS (Vector Physics, Sprinting, Aiming)
# =============================================================================
class Player(Entity):
    """
    Survivor controlled by player.
    Demonstrates:
    - 360-degree trigonometric mouse aiming via math.atan2()
    - Vector normalization to eliminate the diagonal speed exploit
    - Sprint stamina consumption & regeneration
    """
    def __init__(self, x, y):
        super().__init__(x, y, radius=18, speed=3.6, health=100, color=COLOR_PLAYER)
        self.base_speed = 3.6
        self.sprint_speed = 6.2
        self.stamina = 100.0
        self.max_stamina = 100.0
        self.is_sprinting = False

        self.angle = 0.0  # Radians towards crosshair
        self.current_weapon = 1  # 1: Pistol, 2: Shotgun, 3: Machine Gun
        self.shoot_cooldown = 0

    def handle_input(self, keys):
        """Processes keyboard input with vector normalization."""
        dx, dy = 0.0, 0.0
        if keys[pygame.K_w] or keys[pygame.K_UP]:    dy -= 1.0
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy += 1.0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx -= 1.0
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1.0

        is_moving = (dx != 0.0 or dy != 0.0)
        sprint_intent = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]

        # Stamina mechanics
        if sprint_intent and is_moving and self.stamina > 0.0:
            self.is_sprinting = True
            current_speed = self.sprint_speed
            self.stamina = max(0.0, self.stamina - 0.75)
        else:
            self.is_sprinting = False
            current_speed = self.base_speed
            self.stamina = min(self.max_stamina, self.stamina + 0.40)

        # Vector Normalization: ||v|| = sqrt(dx^2 + dy^2)
        dist = math.hypot(dx, dy)
        if dist > 0.0:
            self.x += (dx / dist) * current_speed
            self.y += (dy / dist) * current_speed

        # Screen boundaries clamping
        self.x = max(self.radius, min(SCREEN_WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(SCREEN_HEIGHT - self.radius, self.y))

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

    def update_aim(self, mouse_pos):
        """Computes aim angle in radians: theta = atan2(dy, dx)."""
        mx, my = mouse_pos
        self.angle = math.atan2(my - self.y, mx - self.x)

    def draw(self, screen):
        """Draws player body and aimed gun barrel."""
        # Body
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, COLOR_WHITE, (int(self.x), int(self.y)), self.radius, 2)

        # Gun Barrel
        barrel_length = 26
        bx = self.x + math.cos(self.angle) * barrel_length
        by = self.y + math.sin(self.angle) * barrel_length
        pygame.draw.line(screen, COLOR_GUN, (self.x, self.y), (bx, by), 5)

# =============================================================================
# 5. ZOMBIE CLASS HIERARCHY (Polymorphism)
# =============================================================================
class Zombie(Entity):
    """
    Standard zombie with tracking AI.
    Specialized via subclasses for Fast, Tank, and Boss types.
    """
    def __init__(self, x, y, radius=16, speed=1.8, health=30, color=COLOR_ZOMBIE, damage=12):
        super().__init__(x, y, radius, speed, health, color)
        self.damage = damage
        self.score_value = 10

    def update(self, player_x, player_y):
        """Navigates directly towards player coordinates."""
        dx = player_x - self.x
        dy = player_y - self.y
        dist = math.hypot(dx, dy)
        if dist > 0.0:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        self.draw_health_bar(screen, self.x, self.y - self.radius - 8, width=self.radius * 2)

class FastZombie(Zombie):
    """Polymorphic Variant: High speed, fragile HP."""
    def __init__(self, x, y):
        super().__init__(x, y, radius=13, speed=3.2, health=18, color=COLOR_FAST, damage=8)
        self.score_value = 15

class TankZombie(Zombie):
    """Polymorphic Variant: Heavy armor and HP, slow speed."""
    def __init__(self, x, y):
        super().__init__(x, y, radius=24, speed=1.1, health=85, color=COLOR_TANK, damage=22)
        self.score_value = 30

class BossZombie(Zombie):
    """
    Boss Entity: High HP pool and enrages (speed doubles) below 40% health.
    """
    def __init__(self, x, y):
        super().__init__(x, y, radius=42, speed=1.4, health=350, color=COLOR_BOSS, damage=35)
        self.score_value = 250
        self.is_enraged = False

    def update(self, player_x, player_y):
        # Enrage Mechanic: speed boost when low on health
        if self.health < (self.max_health * 0.40) and not self.is_enraged:
            self.is_enraged = True
            self.speed *= 1.6
            self.color = COLOR_BOSS_ENRAGE

        super().update(player_x, player_y)

    def draw(self, screen):
        super().draw(screen)
        # Decorative spikes
        for i in range(8):
            spike_angle = (i * math.pi / 4)
            sx = self.x + math.cos(spike_angle) * (self.radius + 6)
            sy = self.y + math.sin(spike_angle) * (self.radius + 6)
            pygame.draw.circle(screen, COLOR_WHITE, (int(sx), int(sy)), 3)

# =============================================================================
# 6. BULLET & PARTICLE PROJECTILES
# =============================================================================
class Bullet:
    """High-velocity ballistic projectile."""
    def __init__(self, x, y, angle, speed=14.0, damage=25.0):
        self.x = float(x)
        self.y = float(y)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.radius = 4
        self.damage = damage
        self.alive = True

    def update(self):
        self.x += self.vx
        self.y += self.vy
        # Remove if off-screen
        if self.x < -20 or self.x > SCREEN_WIDTH + 20 or self.y < -20 or self.y > SCREEN_HEIGHT + 20:
            self.alive = False

    def draw(self, screen):
        pygame.draw.circle(screen, COLOR_BULLET, (int(self.x), int(self.y)), self.radius)

class Particle:
    """Procedural visual particle for blood & impact effects."""
    def __init__(self, x, y, color):
        self.x = float(x)
        self.y = float(y)
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(1.5, 4.5)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.lifetime = random.randint(12, 22)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1

    def draw(self, screen):
        if self.lifetime > 0:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), 2)

# =============================================================================
# 7. MASTER GAME ENGINE (State Machine & Management)
# =============================================================================
class Game:
    """
    Finite State Machine:
    MENU -> PLAYING -> GAME_OVER / VICTORY
    """
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        # Fonts
        self.font_large = pygame.font.SysFont("consolas", 48, bold=True)
        self.font_medium = pygame.font.SysFont("consolas", 24, bold=True)
        self.font_small = pygame.font.SysFont("consolas", 18)

        # In-Memory Synthesized Audio
        self.sound_shoot = generate_simple_tone(640, duration=0.06, volume=0.25)
        self.sound_hit   = generate_simple_tone(220, duration=0.07, volume=0.30)
        self.sound_die   = generate_simple_tone(130, duration=0.18, volume=0.40)

        # Game State
        self.state = "MENU"
        self.reset_game()

    def reset_game(self):
        """Re-initializes all gameplay variables."""
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.zombies = []
        self.bullets = []
        self.particles = []
        self.score = 0
        self.wave = 1
        self.spawn_wave(self.wave)

    def play_sfx(self, sound):
        if sound:
            try: sound.play()
            except Exception: pass

    def spawn_zombie_at_edge(self, zombie_type="normal"):
        """Spawns an enemy just outside the screen boundaries."""
        side = random.choice(["top", "bottom", "left", "right"])
        if side == "top":    x, y = random.randint(0, SCREEN_WIDTH), -40
        elif side == "bottom": x, y = random.randint(0, SCREEN_WIDTH), SCREEN_HEIGHT + 40
        elif side == "left":   x, y = -40, random.randint(0, SCREEN_HEIGHT)
        else:                  x, y = SCREEN_WIDTH + 40, random.randint(0, SCREEN_HEIGHT)

        if zombie_type == "fast":   return FastZombie(x, y)
        if zombie_type == "tank":   return TankZombie(x, y)
        if zombie_type == "boss":   return BossZombie(x, y)
        return Zombie(x, y)

    def spawn_wave(self, wave_num):
        """Spawns an escalating wave composition."""
        self.zombies.clear()
        if wave_num == 1:
            for _ in range(6): self.zombies.append(self.spawn_zombie_at_edge("normal"))
        elif wave_num == 2:
            for _ in range(8): self.zombies.append(self.spawn_zombie_at_edge("normal"))
            for _ in range(3): self.zombies.append(self.spawn_zombie_at_edge("fast"))
        elif wave_num == 3:
            for _ in range(10): self.zombies.append(self.spawn_zombie_at_edge("normal"))
            for _ in range(4):  self.zombies.append(self.spawn_zombie_at_edge("fast"))
            for _ in range(1):  self.zombies.append(self.spawn_zombie_at_edge("tank"))
        elif wave_num == 4:
            for _ in range(12): self.zombies.append(self.spawn_zombie_at_edge("normal"))
            for _ in range(6):  self.zombies.append(self.spawn_zombie_at_edge("fast"))
            for _ in range(2):  self.zombies.append(self.spawn_zombie_at_edge("tank"))
        elif wave_num == 5:
            # BOSS LEVEL: Goliath Boss + Runners
            self.zombies.append(self.spawn_zombie_at_edge("boss"))
            for _ in range(4): self.zombies.append(self.spawn_zombie_at_edge("fast"))

    def trigger_boss_cheat(self):
        """Developer Shortcut: 'B' to jump directly to Boss Wave for testing."""
        self.wave = 5
        self.player.health = self.player.max_health
        self.player.stamina = self.player.max_stamina
        self.spawn_wave(5)

    def shoot_weapon(self):
        """Discharges projectiles based on equipped weapon archetype."""
        if self.player.shoot_cooldown > 0:
            return

        p = self.player
        base_angle = p.angle

        if p.current_weapon == 1:
            # 1: Pistol (Precise, steady fire)
            self.bullets.append(Bullet(p.x, p.y, base_angle, speed=15.0, damage=28.0))
            p.shoot_cooldown = 14
            self.play_sfx(self.sound_shoot)

        elif p.current_weapon == 2:
            # 2: Shotgun (5-pellet radial spread)
            spread_angles = [-0.22, -0.11, 0.0, 0.11, 0.22]
            for offset in spread_angles:
                self.bullets.append(Bullet(p.x, p.y, base_angle + offset, speed=12.5, damage=16.0))
            p.shoot_cooldown = 36
            self.play_sfx(self.sound_shoot)

        elif p.current_weapon == 3:
            # 3: Machine Gun (Rapid automatic spray with slight jitter)
            jitter = random.uniform(-0.06, 0.06)
            self.bullets.append(Bullet(p.x, p.y, base_angle + jitter, speed=17.0, damage=19.0))
            p.shoot_cooldown = 6
            self.play_sfx(self.sound_shoot)

    def handle_events(self):
        """Processes input events and state transitions."""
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
                    # Weapon Switching: 1, 2, 3
                    if event.key == pygame.K_1:   self.player.current_weapon = 1
                    elif event.key == pygame.K_2: self.player.current_weapon = 2
                    elif event.key == pygame.K_3: self.player.current_weapon = 3

                    # Developer Boss Cheat Check: 'B' or 'Ctrl+Shift+Enter'
                    mods = pygame.key.get_mods()
                    if (event.key == pygame.K_b) or ((mods & pygame.KMOD_CTRL) and (mods & pygame.KMOD_SHIFT) and event.key == pygame.K_RETURN):
                        self.trigger_boss_cheat()

        return True

    def update_physics(self):
        """Updates physics and performs decoupled collision detection."""
        if self.state != "PLAYING":
            return

        keys = pygame.key.get_pressed()
        self.player.handle_input(keys)
        self.player.update_aim(pygame.mouse.get_pos())

        # Continuous automatic fire on holding Left Mouse Button
        if pygame.mouse.get_pressed()[0]:
            self.shoot_weapon()

        # Update bullets
        for b in self.bullets:
            b.update()

        # Update zombies
        for z in self.zombies:
            z.update(self.player.x, self.player.y)

        # Update particles
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.lifetime > 0]

        # ---------------------------------------------------------------------
        # 1. Bullet vs Zombie Collision (Circle-Circle Detection)
        # ---------------------------------------------------------------------
        for b in self.bullets:
            if not b.alive:
                continue
            for z in self.zombies:
                if not z.is_alive():
                    continue
                # Euclidean distance check: d^2 <= (r1 + r2)^2
                dx = b.x - z.x
                dy = b.y - z.y
                if (dx * dx + dy * dy) <= (b.radius + z.radius) ** 2:
                    b.alive = False
                    z.take_damage(b.damage)
                    self.play_sfx(self.sound_hit)

                    # Spawn blood splatter particles
                    for _ in range(6):
                        self.particles.append(Particle(b.x, b.y, COLOR_FAST))

                    if not z.is_alive():
                        self.score += z.score_value
                        self.play_sfx(self.sound_die)
                    break

        # Safe removal of dead bullets
        self.bullets = [b for b in self.bullets if b.alive]

        # ---------------------------------------------------------------------
        # 2. Zombie vs Player Damage Collision
        # ---------------------------------------------------------------------
        for z in self.zombies:
            if not z.is_alive():
                continue
            dx = self.player.x - z.x
            dy = self.player.y - z.y
            if (dx * dx + dy * dy) <= (self.player.radius + z.radius) ** 2:
                self.player.take_damage(z.damage * 0.05)
                if not self.player.is_alive():
                    self.state = "GAME_OVER"

        # Safe removal of eliminated zombies
        self.zombies = [z for z in self.zombies if z.is_alive()]

        # ---------------------------------------------------------------------
        # 3. Wave Progression
        # ---------------------------------------------------------------------
        if len(self.zombies) == 0:
            if self.wave < 5:
                self.wave += 1
                self.spawn_wave(self.wave)
                self.player.health = min(self.player.max_health, self.player.health + 25)
            else:
                self.state = "VICTORY"

    def draw_hud(self):
        """Renders heads-up display: Health, Stamina, Weapon, Wave."""
        # 1. Health Bar
        p = self.player
        pygame.draw.rect(self.screen, COLOR_HEALTH_BAR, (20, 20, 200, 18))
        hp_pct = max(0.0, p.health / p.max_health)
        pygame.draw.rect(self.screen, COLOR_HEALTH_FILL, (20, 20, int(200 * hp_pct), 18))
        hp_label = self.font_small.render(f"HP: {int(p.health)}/{int(p.max_health)}", True, COLOR_WHITE)
        self.screen.blit(hp_label, (25, 21))

        # 2. Stamina Bar
        pygame.draw.rect(self.screen, COLOR_DARK_GRAY, (20, 44, 200, 10))
        stamina_pct = max(0.0, p.stamina / p.max_stamina)
        bar_col = COLOR_STAMINA if p.stamina > 25.0 else COLOR_STAMINA_LOW
        pygame.draw.rect(self.screen, bar_col, (20, 44, int(200 * stamina_pct), 10))

        # 3. Wave & Score Display
        wave_txt = self.font_medium.render(f"WAVE: {self.wave} / 5", True, COLOR_WHITE)
        score_txt = self.font_medium.render(f"SCORE: {self.score}", True, COLOR_BULLET)
        zombie_txt = self.font_small.render(f"Zombies Left: {len(self.zombies)}", True, COLOR_GRAY)

        self.screen.blit(wave_txt, (SCREEN_WIDTH - 200, 20))
        self.screen.blit(score_txt, (SCREEN_WIDTH - 200, 50))
        self.screen.blit(zombie_txt, (SCREEN_WIDTH - 200, 80))

        # 4. Weapon Selection Guide
        w_names = {1: "1: M9 Pistol", 2: "2: Shotgun", 3: "3: Machine Gun"}
        w_txt = self.font_small.render(f"Weapon: {w_names[p.current_weapon]}", True, COLOR_WHITE)
        self.screen.blit(w_txt, (20, 62))

        # 5. Boss Health Bar (if active)
        for z in self.zombies:
            if isinstance(z, BossZombie):
                bar_w, bar_h = 500, 22
                bar_x = (SCREEN_WIDTH - bar_w) // 2
                bar_y = 30
                pygame.draw.rect(self.screen, COLOR_BLACK, (bar_x - 2, bar_y - 2, bar_w + 4, bar_h + 4))
                pygame.draw.rect(self.screen, COLOR_HEALTH_BAR, (bar_x, bar_y, bar_w, bar_h))
                boss_pct = max(0.0, z.health / z.max_health)
                fill_color = COLOR_BOSS_ENRAGE if z.is_enraged else COLOR_BOSS
                pygame.draw.rect(self.screen, fill_color, (bar_x, bar_y, int(bar_w * boss_pct), bar_h))
                b_name = self.font_small.render("GOLIATH BOSS" + (" [ENRAGED!]" if z.is_enraged else ""), True, COLOR_WHITE)
                self.screen.blit(b_name, (bar_x + 10, bar_y + 3))

    def render(self):
        """Draws current frame based on active state."""
        self.screen.fill(COLOR_BG)

        # Draw Arena Grid
        for x in range(0, SCREEN_WIDTH, 64):
            pygame.draw.line(self.screen, COLOR_GRID, (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, 64):
            pygame.draw.line(self.screen, COLOR_GRID, (0, y), (SCREEN_WIDTH, y))

        if self.state == "MENU":
            title = self.font_large.render("ZOMBIE SURVIVAL: OUTBREAK", True, COLOR_WHITE)
            sub = self.font_medium.render("Press ENTER to Begin Quarantine Defense", True, COLOR_HEALTH_FILL)
            inst1 = self.font_small.render("WASD: Move | SHIFT: Sprint | MOUSE: Aim & Shoot", True, COLOR_GRAY)
            inst2 = self.font_small.render("Keys 1, 2, 3: Switch Weapons (Pistol, Shotgun, MG)", True, COLOR_GRAY)
            cheat = self.font_small.render("[Dev Key: Press 'B' for Boss Wave]", True, COLOR_BULLET)

            self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 220))
            self.screen.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, 300))
            self.screen.blit(inst1, (SCREEN_WIDTH // 2 - inst1.get_width() // 2, 420))
            self.screen.blit(inst2, (SCREEN_WIDTH // 2 - inst2.get_width() // 2, 450))
            self.screen.blit(cheat, (SCREEN_WIDTH // 2 - cheat.get_width() // 2, 490))

        elif self.state == "PLAYING":
            for p in self.particles: p.draw(self.screen)
            for b in self.bullets:   b.draw(self.screen)
            for z in self.zombies:   z.draw(self.screen)
            self.player.draw(self.screen)
            self.draw_hud()

        elif self.state == "GAME_OVER":
            over_txt = self.font_large.render("MISSION FAILED - YOU DIED", True, COLOR_HEALTH_BAR)
            score_txt = self.font_medium.render(f"Final Score: {self.score} | Waves Survived: {self.wave - 1}", True, COLOR_WHITE)
            retry_txt = self.font_small.render("Press ENTER or SPACE to Restart", True, COLOR_GRAY)

            self.screen.blit(over_txt, (SCREEN_WIDTH // 2 - over_txt.get_width() // 2, 260))
            self.screen.blit(score_txt, (SCREEN_WIDTH // 2 - score_txt.get_width() // 2, 330))
            self.screen.blit(retry_txt, (SCREEN_WIDTH // 2 - retry_txt.get_width() // 2, 380))

        elif self.state == "VICTORY":
            win_txt = self.font_large.render("OUTBREAK CONTAINED - VICTORY!", True, COLOR_HEALTH_FILL)
            score_txt = self.font_medium.render(f"Elite Survivor Score: {self.score}", True, COLOR_BULLET)
            retry_txt = self.font_small.render("Press ENTER to Play Again", True, COLOR_WHITE)

            self.screen.blit(win_txt, (SCREEN_WIDTH // 2 - win_txt.get_width() // 2, 260))
            self.screen.blit(score_txt, (SCREEN_WIDTH // 2 - score_txt.get_width() // 2, 330))
            self.screen.blit(retry_txt, (SCREEN_WIDTH // 2 - retry_txt.get_width() // 2, 380))

        pygame.display.flip()

    def run(self):
        """Main non-blocking execution loop."""
        running = True
        while running:
            running = self.handle_events()
            self.update_physics()
            self.render()
            self.clock.tick(FPS)
        pygame.quit()
        sys.exit()

# =============================================================================
# 8. EXECUTION ENTRY POINT
# =============================================================================
if __name__ == "__main__":
    game = Game()
    game.run()