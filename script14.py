import math
import random
import os
import sys
import json
import struct
import io
import pygame

# =============================================================================
# 1. SETTINGS & CONFIGURATION
# =============================================================================
WIDTH = 1024
HEIGHT = 768
FPS = 60
TITLE = "Zombie Survival: Outbreak"

BLACK = (15, 15, 20)
DARK_GRAY = (35, 35, 42)
GRAY = (80, 80, 90)
LIGHT_GRAY = (180, 180, 190)
WHITE = (245, 245, 250)
RED = (230, 45, 45)
GREEN = (45, 210, 75)
BLUE = (50, 140, 245)
CYAN = (60, 220, 240)
YELLOW = (250, 210, 40)
ORANGE = (255, 125, 30)
PURPLE = (180, 70, 230)
GOLD = (255, 200, 30)
TOXIC_GREEN = (90, 240, 60)

SAMPLE_RATE = 22050
PLAYER_SPEED = 4.0
PLAYER_MAX_HEALTH = 100
PLAYER_RADIUS = 22
PLAYER_DASH_SPEED = 10.0
PLAYER_DASH_DURATION = 12
PLAYER_DASH_COOLDOWN = 90

WEAPONS_CONFIG = {
    "pistol": {
        "name": "M9 Pistol", "damage": 25, "fire_rate": 15, "spread": 0.05,
        "bullet_speed": 14, "bullets_per_shot": 1, "ammo_capacity": -1,
        "reload_time": 0, "piercing": 1, "explosive": False, "blast_radius": 0,
        "unlock_cost": 0, "color": YELLOW, "desc": "Reliable sidearm with infinite ammo."
    },
    "shotgun": {
        "name": "Remington 870", "damage": 18, "fire_rate": 42, "spread": 0.28,
        "bullet_speed": 12, "bullets_per_shot": 7, "ammo_capacity": 40,
        "reload_time": 60, "piercing": 1, "explosive": False, "blast_radius": 0,
        "unlock_cost": 60, "color": ORANGE, "desc": "Heavy buckshot spread. Lethal close range."
    },
    "smg": {
        "name": "Vector SMG", "damage": 16, "fire_rate": 6, "spread": 0.12,
        "bullet_speed": 16, "bullets_per_shot": 1, "ammo_capacity": 150,
        "reload_time": 45, "piercing": 1, "explosive": False, "blast_radius": 0,
        "unlock_cost": 120, "color": CYAN, "desc": "High cyclic rate of fire. Full-auto spray."
    },
    "sniper": {
        "name": "Barrett .50 Cal", "damage": 160, "fire_rate": 55, "spread": 0.01,
        "bullet_speed": 24, "bullets_per_shot": 1, "ammo_capacity": 25,
        "reload_time": 75, "piercing": 4, "explosive": False, "blast_radius": 0,
        "unlock_cost": 200, "color": BLUE, "desc": "Armor-piercing rounds pierce 4 targets."
    },
    "rpg": {
        "name": "RPG-7 Rocket", "damage": 220, "fire_rate": 70, "spread": 0.03,
        "bullet_speed": 10, "bullets_per_shot": 1, "ammo_capacity": 15,
        "reload_time": 90, "piercing": 1, "explosive": True, "blast_radius": 110,
        "unlock_cost": 320, "color": RED, "desc": "High explosive with massive blast radius."
    }
}

ZOMBIE_TYPES = {
    "walker": {"health": 40, "speed": 1.8, "damage": 8, "size": 20, "score": 10, "coin_min": 1, "coin_max": 3, "xp": 15},
    "runner": {"health": 25, "speed": 3.4, "damage": 6, "size": 17, "score": 20, "coin_min": 2, "coin_max": 4, "xp": 25},
    "tank": {"health": 180, "speed": 1.2, "damage": 18, "size": 32, "score": 50, "coin_min": 6, "coin_max": 12, "xp": 60},
    "spitter": {"health": 55, "speed": 2.0, "damage": 12, "size": 22, "score": 35, "coin_min": 3, "coin_max": 6, "xp": 40},
    "boss": {"health": 850, "speed": 2.2, "damage": 25, "size": 48, "score": 500, "coin_min": 40, "coin_max": 80, "xp": 350}
}

SHOP_UPGRADES = {
    "health": {"name": "Body Armor (+25 Max HP)", "base_cost": 30, "cost_mult": 1.5, "max_level": 5, "desc": "Boosts maximum health and heals."},
    "speed": {"name": "Combat Boots (+0.4 Speed)", "base_cost": 35, "cost_mult": 1.6, "max_level": 5, "desc": "Increases movement agility."},
    "damage": {"name": "Hollow Point (+15% Damage)", "base_cost": 45, "cost_mult": 1.7, "max_level": 5, "desc": "Increases firepower across all guns."},
    "firerate": {"name": "Rapid Trigger (-15% Delay)", "base_cost": 40, "cost_mult": 1.6, "max_level": 5, "desc": "Decreases time between shots."},
    "dash": {"name": "Dash Cooldown (-20%)", "base_cost": 50, "cost_mult": 1.8, "max_level": 3, "desc": "Reduces tactical dash cooldown."}
}

# =============================================================================
# 2. PROCEDURAL SOUND SYNTHESIS
# =============================================================================
def _generate_wav(samples, sample_rate=SAMPLE_RATE):
    buf = io.BytesIO()
    n = len(samples)
    buf.write(b'RIFF' + struct.pack('<I', 36 + n * 2) + b'WAVEfmt ')
    buf.write(struct.pack('<IHHIIHH', 16, 1, 1, sample_rate, sample_rate * 2, 2, 16))
    buf.write(b'data' + struct.pack('<I', n * 2))
    for s in samples:
        buf.write(struct.pack('<h', int(max(-1.0, min(1.0, s)) * 32767)))
    buf.seek(0)
    return buf.read()

def _synth_sfx(name):
    if name == "pistol":
        n = int(SAMPLE_RATE * 0.12)
        return _generate_wav([((0.5 * math.sin(2 * math.pi * 420 * math.exp(-i/SAMPLE_RATE * 28) * i/SAMPLE_RATE)) +
                                (0.5 * (random.random() * 2 - 1))) * math.exp(-i/SAMPLE_RATE * 35) for i in range(n)])
    elif name == "shotgun":
        n = int(SAMPLE_RATE * 0.28)
        return _generate_wav([((0.45 * math.sin(2 * math.pi * 160 * math.exp(-i/SAMPLE_RATE * 12) * i/SAMPLE_RATE)) +
                                (0.55 * (random.random() * 2 - 1))) * math.exp(-i/SAMPLE_RATE * 14) * 1.1 for i in range(n)])
    elif name == "smg":
        n = int(SAMPLE_RATE * 0.08)
        return _generate_wav([((0.35 * math.sin(2 * math.pi * 600 * math.exp(-i/SAMPLE_RATE * 30) * i/SAMPLE_RATE)) +
                                (0.65 * (random.random() * 2 - 1))) * math.exp(-i/SAMPLE_RATE * 45) for i in range(n)])
    elif name == "sniper":
        n = int(SAMPLE_RATE * 0.35)
        return _generate_wav([((0.4 * math.sin(2 * math.pi * (900 * math.exp(-i/SAMPLE_RATE * 20) + 120) * i/SAMPLE_RATE)) +
                                (0.6 * (random.random() * 2 - 1))) * math.exp(-i/SAMPLE_RATE * 11) * 1.2 for i in range(n)])
    elif name == "rpg":
        n = int(SAMPLE_RATE * 0.25)
        return _generate_wav([((0.4 * math.sin(2 * math.pi * (110 + 90 * math.sin(i/SAMPLE_RATE * 40)) * i/SAMPLE_RATE)) +
                                (0.6 * (random.random() * 2 - 1))) * min(1.0, i/SAMPLE_RATE * 15) * math.exp(-i/SAMPLE_RATE * 6) for i in range(n)])
    elif name == "explosion":
        n = int(SAMPLE_RATE * 0.6)
        return _generate_wav([((0.5 * math.sin(2 * math.pi * (80 * math.exp(-i/SAMPLE_RATE * 3)) * i/SAMPLE_RATE)) +
                                (0.5 * (random.random() * 2 - 1))) * math.exp(-i/SAMPLE_RATE * 5) * 1.3 for i in range(n)])
    elif name == "zombie_hit":
        n = int(SAMPLE_RATE * 0.1)
        return _generate_wav([(math.sin(2 * math.pi * (180 * math.exp(-i/SAMPLE_RATE * 20) + 70) * i/SAMPLE_RATE) * 0.6 +
                                (random.random() * 2 - 1) * 0.4) * math.exp(-i/SAMPLE_RATE * 30) for i in range(n)])
    elif name == "zombie_die":
        n = int(SAMPLE_RATE * 0.22)
        return _generate_wav([(math.sin(2 * math.pi * (140 - 90 * (i/n)) * i/SAMPLE_RATE) * 0.7 +
                                (random.random() * 2 - 1) * 0.3) * math.exp(-i/SAMPLE_RATE * 12) for i in range(n)])
    elif name == "player_hurt":
        n = int(SAMPLE_RATE * 0.18)
        return _generate_wav([(math.sin(2 * math.pi * (220 - 120 * (i/n)) * i/SAMPLE_RATE) * 0.5 +
                                (random.random() * 2 - 1) * 0.5) * math.exp(-i/SAMPLE_RATE * 18) for i in range(n)])
    elif name == "coin":
        n = int(SAMPLE_RATE * 0.15)
        return _generate_wav([(math.sin(2 * math.pi * (987.77 if i/SAMPLE_RATE < 0.07 else 1318.51) * i/SAMPLE_RATE) +
                                0.3 * math.sin(4 * math.pi * (987.77 if i/SAMPLE_RATE < 0.07 else 1318.51) * i/SAMPLE_RATE)) * 0.5 * math.exp(-i/SAMPLE_RATE * 20) for i in range(n)])
    elif name == "heal":
        n = int(SAMPLE_RATE * 0.3)
        freqs = [523.25, 659.25, 783.99, 1046.50]
        return _generate_wav([math.sin(2 * math.pi * freqs[min(3, int(i/SAMPLE_RATE / 0.075))] * i/SAMPLE_RATE) * 0.6 * math.sin(math.pi * (i / n)) for i in range(n)])
    elif name == "dash":
        n = int(SAMPLE_RATE * 0.14)
        return _generate_wav([(random.random() * 2 - 1) * 0.5 * math.sin(math.pi * (i / n)) for i in range(n)])
    elif name == "wave_start":
        n = int(SAMPLE_RATE * 0.6)
        return _generate_wav([(0.5 * math.sin(2 * math.pi * (220 if i/SAMPLE_RATE < 0.25 else 330) * i/SAMPLE_RATE) +
                                0.5 * (2 * (((220 if i/SAMPLE_RATE < 0.25 else 330) * i/SAMPLE_RATE) % 1) - 1)) * 0.6 * (math.sin(math.pi * (i / n)) ** 0.5) for i in range(n)])
    elif name == "click":
        n = int(SAMPLE_RATE * 0.03)
        return _generate_wav([math.sin(2 * math.pi * 1800 * i/SAMPLE_RATE) * 0.5 * math.exp(-i/SAMPLE_RATE * 120) for i in range(n)])
    elif name == "reload":
        n = int(SAMPLE_RATE * 0.16)
        return _generate_wav([(math.sin(2 * math.pi * 1200 * i/SAMPLE_RATE) * math.exp(-abs(i/SAMPLE_RATE - 0.03) * 60) +
                                math.sin(2 * math.pi * 900 * i/SAMPLE_RATE) * math.exp(-abs(i/SAMPLE_RATE - 0.10) * 60)) * 0.6 for i in range(n)])
    return None

class SoundManager:
    def __init__(self):
        self.muted = False
        self.volume = 0.7
        self.sounds = {}
        self.enabled = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.pre_init(SAMPLE_RATE, -16, 1, 512)
                pygame.mixer.init()
            for sname in ["pistol", "shotgun", "smg", "sniper", "rpg", "explosion", "zombie_hit", "zombie_die", "player_hurt", "coin", "heal", "dash", "wave_start", "click", "reload"]:
                wb = _synth_sfx(sname)
                if wb:
                    snd = pygame.mixer.Sound(io.BytesIO(wb))
                    snd.set_volume(self.volume)
                    self.sounds[sname] = snd
            self.enabled = True
        except Exception:
            pass

    def play(self, name, scale=1.0):
        if not self.enabled or self.muted:
            return
        snd = self.sounds.get(name)
        if snd:
            snd.set_volume(max(0.0, min(1.0, self.volume * scale)))
            snd.play()

    def toggle_mute(self):
        self.muted = not self.muted
        return self.muted

# =============================================================================
# 3. PROCEDURAL SPRITES & BACKGROUND
# =============================================================================
class SpriteManager:
    def __init__(self):
        self.cache = {}
        self.bg = None

    def get_background(self):
        if self.bg:
            return self.bg
        surf = pygame.Surface((WIDTH, HEIGHT))
        surf.fill((28, 30, 36))
        for x in range(0, WIDTH, 64):
            for y in range(0, HEIGHT, 64):
                pygame.draw.rect(surf, (30, 32, 38), (x, y, 64, 64))
                pygame.draw.rect(surf, (20, 22, 26), (x, y, 64, 64), 1)

        random.seed(42)
        for _ in range(30):
            cx, cy = random.randint(40, WIDTH - 40), random.randint(40, HEIGHT - 40)
            pts = [(cx, cy)]
            for _ in range(4):
                cx += random.randint(-20, 20)
                cy += random.randint(-20, 20)
                pts.append((cx, cy))
            pygame.draw.lines(surf, (18, 18, 22), False, pts, 1)
        random.seed()

        # Vignette
        vig = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        cx, cy = WIDTH / 2, HEIGHT / 2
        max_dist = math.hypot(cx, cy)
        for r in range(int(max_dist * 0.45), int(max_dist), 28):
            alpha = int(((r - max_dist * 0.45) / (max_dist * 0.55)) * 140)
            rs = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.rect(rs, (0, 0, 0, min(140, alpha)), (0, 0, WIDTH, HEIGHT))
            mask = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.circle(mask, (255, 255, 255, 255), (int(cx), int(cy)), r)
            rs.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
            vig.blit(rs, (0, 0))
        surf.blit(vig, (0, 0))
        self.bg = surf
        return self.bg

    def get_player_sprite(self, weapon="pistol"):
        key = f"player_{weapon}"
        if key in self.cache:
            return self.cache[key]
        surf = pygame.Surface((64, 64), pygame.SRCALPHA)
        cx, cy = 32, 32
        pygame.draw.polygon(surf, (255, 255, 220, 25), [(cx, cy), (62, cy - 14), (62, cy + 14)])
        pygame.draw.ellipse(surf, (40, 50, 65), (cx - 14, cy - 12, 28, 24))
        pygame.draw.ellipse(surf, (65, 75, 55), (cx - 11, cy - 10, 22, 20))
        pygame.draw.circle(surf, (215, 175, 140), (cx - 2, cy), 8)
        pygame.draw.circle(surf, (50, 55, 45), (cx - 2, cy), 7)

        hcol = (215, 175, 140)
        if weapon == "shotgun":
            pygame.draw.circle(surf, hcol, (cx + 10, cy - 7), 4)
            pygame.draw.circle(surf, hcol, (cx + 18, cy + 4), 4)
            pygame.draw.rect(surf, (90, 55, 30), (cx + 4, cy - 2, 14, 5))
            pygame.draw.rect(surf, (40, 42, 45), (cx + 14, cy - 2, 16, 4))
        elif weapon == "smg":
            pygame.draw.circle(surf, hcol, (cx + 8, cy - 6), 4)
            pygame.draw.circle(surf, hcol, (cx + 14, cy + 2), 4)
            pygame.draw.rect(surf, (35, 38, 42), (cx + 6, cy - 2, 16, 5))
            pygame.draw.rect(surf, (20, 20, 20), (cx + 10, cy + 3, 4, 7))
        elif weapon == "sniper":
            pygame.draw.circle(surf, hcol, (cx + 8, cy - 6), 4)
            pygame.draw.circle(surf, hcol, (cx + 16, cy + 3), 4)
            pygame.draw.rect(surf, (50, 52, 55), (cx + 4, cy - 2, 26, 4))
            pygame.draw.rect(surf, (20, 20, 20), (cx + 10, cy - 5, 10, 3))
        elif weapon == "rpg":
            pygame.draw.circle(surf, hcol, (cx + 6, cy - 8), 4)
            pygame.draw.circle(surf, hcol, (cx + 14, cy + 6), 4)
            pygame.draw.rect(surf, (55, 70, 45), (cx - 8, cy - 3, 34, 7))
            pygame.draw.polygon(surf, (180, 40, 30), [(cx + 26, cy), (cx + 20, cy - 5), (cx + 20, cy + 5)])
        else:
            pygame.draw.circle(surf, hcol, (cx + 10, cy - 5), 4)
            pygame.draw.circle(surf, hcol, (cx + 12, cy + 4), 4)
            pygame.draw.rect(surf, (35, 35, 40), (cx + 8, cy - 2, 12, 4))

        self.cache[key] = surf
        return surf

    def get_zombie_sprite(self, ztype="walker"):
        if ztype in self.cache:
            return self.cache[ztype]
        cfg = ZOMBIE_TYPES[ztype]
        r = cfg["size"]
        sz = r * 2 + 16
        cx, cy = sz // 2, sz // 2
        surf = pygame.Surface((sz, sz), pygame.SRCALPHA)

        if ztype == "walker":
            pygame.draw.ellipse(surf, (50, 60, 45), (cx - r * 0.7, cy - r * 0.6, r * 1.4, r * 1.2))
            pygame.draw.circle(surf, (90, 135, 80), (cx - 2, cy), int(r * 0.55))
            pygame.draw.line(surf, (80, 125, 75), (cx + 2, cy - 6), (cx + r + 4, cy - 4), 3)
            pygame.draw.line(surf, (80, 125, 75), (cx + 2, cy + 6), (cx + r + 3, cy + 5), 3)
            pygame.draw.circle(surf, (220, 30, 30), (cx + 4, cy - 3), 2)
            pygame.draw.circle(surf, (220, 30, 30), (cx + 4, cy + 3), 2)
        elif ztype == "runner":
            pygame.draw.ellipse(surf, (90, 35, 30), (cx - r * 0.6, cy - r * 0.5, r * 1.2, r * 1.0))
            pygame.draw.circle(surf, (190, 65, 55), (cx, cy), int(r * 0.52))
            pygame.draw.line(surf, (170, 55, 45), (cx + 4, cy - 7), (cx + r + 6, cy - 7), 3)
            pygame.draw.line(surf, (170, 55, 45), (cx + 4, cy + 7), (cx + r + 6, cy + 7), 3)
            pygame.draw.circle(surf, (255, 180, 20), (cx + 5, cy - 3), 2)
            pygame.draw.circle(surf, (255, 180, 20), (cx + 5, cy + 3), 2)
        elif ztype == "tank":
            pygame.draw.ellipse(surf, (60, 55, 70), (cx - r * 0.8, cy - r * 0.7, r * 1.6, r * 1.4))
            pygame.draw.circle(surf, (75, 80, 75), (cx - 4, cy), int(r * 0.5))
            pygame.draw.rect(surf, (110, 115, 125), (cx - 10, cy - r * 0.7, 18, 6))
            pygame.draw.rect(surf, (110, 115, 125), (cx - 10, cy + r * 0.7 - 6, 18, 6))
            pygame.draw.circle(surf, (65, 70, 65), (cx + int(r * 0.7), cy - int(r * 0.4)), 8)
            pygame.draw.circle(surf, (65, 70, 65), (cx + int(r * 0.7), cy + int(r * 0.4)), 8)
            pygame.draw.circle(surf, (255, 230, 40), (cx + 4, cy - 4), 3)
            pygame.draw.circle(surf, (255, 230, 40), (cx + 4, cy + 4), 3)
        elif ztype == "spitter":
            pygame.draw.ellipse(surf, (50, 90, 40), (cx - r * 0.7, cy - r * 0.6, r * 1.4, r * 1.2))
            pygame.draw.circle(surf, (80, 140, 60), (cx - 2, cy), int(r * 0.55))
            pygame.draw.circle(surf, (130, 255, 40), (cx - int(r * 0.5), cy), int(r * 0.4))
            pygame.draw.line(surf, (70, 130, 55), (cx + 2, cy - 6), (cx + r + 4, cy - 3), 3)
            pygame.draw.line(surf, (70, 130, 55), (cx + 2, cy + 6), (cx + r + 4, cy + 3), 3)
            pygame.draw.circle(surf, (180, 255, 60), (cx + 4, cy - 3), 2)
            pygame.draw.circle(surf, (180, 255, 60), (cx + 4, cy + 3), 2)
        elif ztype == "boss":
            pygame.draw.circle(surf, (160, 20, 20, 60), (cx, cy), r + 6)
            pygame.draw.ellipse(surf, (70, 20, 25), (cx - r * 0.9, cy - r * 0.8, r * 1.8, r * 1.6))
            pygame.draw.circle(surf, (120, 25, 30), (cx - 4, cy), int(r * 0.55))
            pygame.draw.circle(surf, (90, 20, 25), (cx + int(r * 0.7), cy - int(r * 0.5)), 12)
            pygame.draw.circle(surf, (90, 20, 25), (cx + int(r * 0.7), cy + int(r * 0.5)), 12)
            pygame.draw.circle(surf, (255, 60, 60), (cx + 8, cy - 6), 4)
            pygame.draw.circle(surf, (255, 60, 60), (cx + 8, cy + 6), 4)

        self.cache[ztype] = surf
        return surf

    def get_pickup_sprite(self, ptype="health"):
        if ptype in self.cache:
            return self.cache[ptype]
        surf = pygame.Surface((28, 28), pygame.SRCALPHA)
        cx, cy = 14, 14
        if ptype == "health":
            pygame.draw.rect(surf, (240, 240, 245), (2, 2, 24, 24), border_radius=4)
            pygame.draw.rect(surf, RED, (cx - 3, cy - 8, 6, 16))
            pygame.draw.rect(surf, RED, (cx - 8, cy - 3, 16, 6))
        elif ptype == "ammo":
            pygame.draw.rect(surf, (55, 75, 45), (2, 2, 24, 24), border_radius=3)
            pygame.draw.rect(surf, YELLOW, (cx - 5, cy - 5, 4, 10))
            pygame.draw.rect(surf, YELLOW, (cx + 1, cy - 5, 4, 10))
        elif ptype == "coin":
            pygame.draw.circle(surf, GOLD, (cx, cy), 11)
            pygame.draw.circle(surf, (255, 235, 120), (cx, cy), 9)
        elif ptype == "nuke":
            pygame.draw.circle(surf, RED, (cx, cy), 12)
            pygame.draw.circle(surf, YELLOW, (cx, cy), 10, 2)
            pygame.draw.circle(surf, YELLOW, (cx, cy), 4)
        self.cache[ptype] = surf
        return surf

    def get_crosshair(self):
        if "crosshair" in self.cache:
            return self.cache["crosshair"]
        surf = pygame.Surface((32, 32), pygame.SRCALPHA)
        cx, cy = 16, 16
        pygame.draw.circle(surf, (255, 60, 60, 220), (cx, cy), 9, 1)
        pygame.draw.circle(surf, (255, 255, 255, 240), (cx, cy), 2)
        pygame.draw.line(surf, (255, 60, 60, 240), (cx, cy - 13), (cx, cy - 5), 2)
        pygame.draw.line(surf, (255, 60, 60, 240), (cx, cy + 5), (cx, cy + 13), 2)
        pygame.draw.line(surf, (255, 60, 60, 240), (cx - 13, cy), (cx - 5, cy), 2)
        pygame.draw.line(surf, (255, 60, 60, 240), (cx + 5, cy), (cx + 13, cy), 2)
        self.cache["crosshair"] = surf
        return surf

# =============================================================================
# 4. PARTICLES & COMBAT TEXT
# =============================================================================
class FloatingText:
    def __init__(self, x, y, text, color=YELLOW, size=22, duration=45):
        self.x, self.y = float(x), float(y)
        self.text = text
        self.color = color
        self.duration = duration
        self.max_dur = duration
        self.font = pygame.font.SysFont("Arial", size, bold=True)

    def update(self):
        self.y -= 1.4
        self.duration -= 1
        return self.duration > 0

    def draw(self, screen):
        alpha = int((self.duration / self.max_dur) * 255)
        surf = self.font.render(self.text, True, self.color)
        surf.set_alpha(max(0, min(255, alpha)))
        screen.blit(surf, surf.get_rect(center=(int(self.x), int(self.y))))

class Particle:
    def __init__(self, x, y, vx, vy, color, radius, duration, shrink=True, gravity=0.0):
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = vx, vy
        self.color = color
        self.radius = radius
        self.duration = duration
        self.max_dur = duration
        self.shrink = shrink
        self.gravity = gravity

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.duration -= 1
        return self.duration > 0

    def draw(self, screen):
        r = max(1, int(self.radius * (self.duration / self.max_dur if self.shrink else 1.0)))
        alpha = int((self.duration / self.max_dur) * 255)
        ps = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(ps, (self.color[0], self.color[1], self.color[2], max(0, min(255, alpha))), (r, r), r)
        screen.blit(ps, (int(self.x - r), int(self.y - r)))

class ParticleManager:
    def __init__(self):
        self.particles = []
        self.texts = []
        self.floor = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.shake = 0.0

    def add_screen_shake(self, val):
        self.shake = min(30.0, self.shake + val)

    def get_shake_offset(self):
        if self.shake > 0.5:
            ox = random.uniform(-self.shake, self.shake)
            oy = random.uniform(-self.shake, self.shake)
            self.shake *= 0.88
            return int(ox), int(oy)
        self.shake = 0.0
        return 0, 0

    def add_floating_text(self, x, y, text, color=YELLOW, size=22, duration=45):
        self.texts.append(FloatingText(x, y, text, color, size, duration))

    def add_blood(self, x, y, angle=None, count=8):
        for _ in range(count):
            p_ang = (angle + random.uniform(-0.6, 0.6)) if angle is not None else random.uniform(0, math.tau)
            spd = random.uniform(2.0, 7.0)
            self.particles.append(Particle(x, y, math.cos(p_ang) * spd, math.sin(p_ang) * spd, (160, 20, 30), random.randint(2, 5), random.randint(12, 22), shrink=False))
        # Floor stamp
        pygame.draw.circle(self.floor, (110, 15, 20, 150), (int(x), int(y)), random.randint(5, 12))

    def add_muzzle(self, x, y, angle):
        for _ in range(5):
            p_ang = angle + random.uniform(-0.35, 0.35)
            spd = random.uniform(4.0, 8.0)
            self.particles.append(Particle(x, y, math.cos(p_ang) * spd, math.sin(p_ang) * spd, (255, 220, 100), random.randint(2, 4), random.randint(4, 8)))

    def add_explosion(self, x, y, radius=80):
        self.add_screen_shake(12.0)
        for _ in range(35):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(3.0, 8.0)
            col = random.choice([(255, 220, 80), (255, 100, 30), (220, 40, 20)])
            self.particles.append(Particle(x, y, math.cos(ang) * spd, math.sin(ang) * spd, col, random.randint(4, 8), random.randint(18, 28)))
        pygame.draw.circle(self.floor, (20, 20, 25, 180), (int(x), int(y)), int(radius * 0.5))

    def update(self):
        self.particles = [p for p in self.particles if p.update()]
        self.texts = [t for t in self.texts if t.update()]

    def draw_floor(self, screen):
        screen.blit(self.floor, (0, 0))

    def draw_effects(self, screen):
        for p in self.particles:
            p.draw(screen)
        for t in self.texts:
            t.draw(screen)

# =============================================================================
# 5. PROJECTILES & WEAPONS
# =============================================================================
class Bullet:
    def __init__(self, x, y, angle, damage, speed, piercing=1, explosive=False, blast_radius=0, color=YELLOW, radius=3):
        self.x, self.y = float(x), float(y)
        self.angle = angle
        self.damage = damage
        self.speed = speed
        self.piercing = piercing
        self.hits_left = piercing
        self.explosive = explosive
        self.blast_radius = blast_radius
        self.color = color
        self.radius = radius
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.hit_zombies = set()
        self.alive = True

    def update(self):
        self.x += self.vx
        self.y += self.vy
        if self.x < -60 or self.x > WIDTH + 60 or self.y < -60 or self.y > HEIGHT + 60:
            self.alive = False

    def draw(self, screen):
        if not self.alive:
            return
        if self.explosive:
            tx = self.x - math.cos(self.angle) * 14
            ty = self.y - math.sin(self.angle) * 14
            pygame.draw.line(screen, (80, 90, 70), (int(tx), int(ty)), (int(self.x), int(self.y)), 4)
            pygame.draw.circle(screen, RED, (int(self.x), int(self.y)), 4)
        elif self.piercing > 1:
            tx = self.x - math.cos(self.angle) * 20
            ty = self.y - math.sin(self.angle) * 20
            pygame.draw.line(screen, CYAN, (int(tx), int(ty)), (int(self.x), int(self.y)), 3)
        else:
            tx = self.x - math.cos(self.angle) * 10
            ty = self.y - math.sin(self.angle) * 10
            pygame.draw.line(screen, self.color, (int(tx), int(ty)), (int(self.x), int(self.y)), self.radius)

class Weapon:
    def __init__(self, wid, cfg):
        self.id = wid
        self.name = cfg["name"]
        self.base_damage = cfg["damage"]
        self.base_fire_rate = cfg["fire_rate"]
        self.spread = cfg["spread"]
        self.bullet_speed = cfg["bullet_speed"]
        self.bullets_per_shot = cfg["bullets_per_shot"]
        self.ammo_cap = cfg["ammo_capacity"]
        self.ammo = self.ammo_cap
        self.reload_time = cfg["reload_time"]
        self.piercing = cfg["piercing"]
        self.explosive = cfg["explosive"]
        self.blast_radius = cfg["blast_radius"]
        self.unlock_cost = cfg["unlock_cost"]
        self.color = cfg["color"]
        self.desc = cfg["desc"]
        self.unlocked = (self.unlock_cost == 0)
        self.cooldown = 0
        self.reload_timer = 0
        self.reloading = False
        self.dmg_mult = 1.0
        self.rate_mult = 1.0

    @property
    def damage(self):
        return int(self.base_damage * self.dmg_mult)

    @property
    def fire_rate(self):
        return max(3, int(self.base_fire_rate * self.rate_mult))

    def update(self):
        if self.cooldown > 0:
            self.cooldown -= 1
        if self.reloading:
            self.reload_timer -= 1
            if self.reload_timer <= 0:
                self.reloading = False
                self.ammo = self.ammo_cap

    def fire(self, sx, sy, tx, ty, snd=None, pm=None):
        if self.reloading or self.cooldown > 0:
            return []
        if self.ammo == 0:
            if not self.reloading and self.ammo_cap > 0:
                self.reloading = True
                self.reload_timer = self.reload_time
                if snd: snd.play("reload")
            return []

        base_ang = math.atan2(ty - sy, tx - sx)
        bullets = []
        for _ in range(self.bullets_per_shot):
            ang = base_ang + random.uniform(-self.spread, self.spread)
            b = Bullet(sx, sy, ang, self.damage, self.bullet_speed, self.piercing, self.explosive, self.blast_radius, self.color)
            bullets.append(b)

        if self.ammo > 0:
            self.ammo -= 1
        self.cooldown = self.fire_rate

        if snd: snd.play(self.id)
        if pm: pm.add_muzzle(sx, sy, base_ang)
        return bullets

class WeaponInventory:
    def __init__(self):
        self.weapons = {wid: Weapon(wid, cfg) for wid, cfg in WEAPONS_CONFIG.items()}
        self.order = ["pistol", "shotgun", "smg", "sniper", "rpg"]
        self.active_idx = 0

    @property
    def current(self):
        return self.weapons[self.order[self.active_idx]]

    def switch(self, idx, snd=None):
        if 0 <= idx < len(self.order) and self.weapons[self.order[idx]].unlocked:
            if self.active_idx != idx:
                self.active_idx = idx
                if snd: snd.play("click")
            return True
        return False

    def next(self, snd=None):
        for step in range(1, len(self.order)):
            cand = (self.active_idx + step) % len(self.order)
            if self.weapons[self.order[cand]].unlocked:
                self.active_idx = cand
                if snd: snd.play("click")
                break

    def prev(self, snd=None):
        for step in range(1, len(self.order)):
            cand = (self.active_idx - step) % len(self.order)
            if self.weapons[self.order[cand]].unlocked:
                self.active_idx = cand
                if snd: snd.play("click")
                break

# =============================================================================
# 6. DROPS & ZOMBIES
# =============================================================================
class DropItem:
    def __init__(self, x, y, itype, val=1):
        self.x, self.y = float(x), float(y)
        self.itype = itype
        self.val = val
        self.alive = True
        self.dur = 1800
        self.offset = random.uniform(0, math.tau)

    def update(self, px, py):
        self.dur -= 1
        if self.dur <= 0:
            self.alive = False
            return
        self.offset += 0.08
        dx, dy = px - self.x, py - self.y
        dist = math.hypot(dx, dy)
        mag = 90 if self.itype == "coin" else 55
        if 0.1 < dist < mag:
            spd = 4.5 * (1.0 - dist / mag) + 1.5
            self.x += (dx / dist) * spd
            self.y += (dy / dist) * spd

    def draw(self, screen, sm):
        if not self.alive: return
        bob = math.sin(self.offset) * 3
        spr = sm.get_pickup_sprite(self.itype)
        screen.blit(spr, spr.get_rect(center=(int(self.x), int(self.y + bob))))

class DropManager:
    def __init__(self):
        self.drops = []

    def spawn(self, z):
        coin_amt = random.randint(z.coin_min, z.coin_max)
        self.drops.append(DropItem(z.x, z.y, "coin", coin_amt))
        roll = random.random()
        if z.is_boss:
            self.drops.append(DropItem(z.x - 15, z.y, "health", 50))
            self.drops.append(DropItem(z.x + 15, z.y, "ammo", 1))
        elif roll < 0.14:
            self.drops.append(DropItem(z.x, z.y, "health", 25))
        elif roll < 0.28:
            self.drops.append(DropItem(z.x, z.y, "ammo", 1))
        elif roll < 0.31:
            self.drops.append(DropItem(z.x, z.y, "nuke", 1))

    def update(self, px, py):
        for d in self.drops:
            d.update(px, py)
        self.drops = [d for d in self.drops if d.alive]

class AcidSpit:
    def __init__(self, x, y, tx, ty):
        self.x, self.y = float(x), float(y)
        self.speed = 5.0
        self.damage = 14
        dx, dy = tx - x, ty - y
        d = math.hypot(dx, dy)
        self.vx = (dx / d) * self.speed if d > 0 else 0
        self.vy = (dy / d) * self.speed if d > 0 else 0
        self.alive = True
        self.dur = 160

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.dur -= 1
        if self.dur <= 0: self.alive = False

    def draw(self, screen):
        pygame.draw.circle(screen, TOXIC_GREEN, (int(self.x), int(self.y)), 6)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 2)

class Zombie:
    def __init__(self, x, y, ztype="walker", mult=1.0):
        cfg = ZOMBIE_TYPES[ztype]
        self.ztype = ztype
        self.x, self.y = float(x), float(y)
        self.max_health = int(cfg["health"] * mult)
        self.health = self.max_health
        self.speed = cfg["speed"] * min(1.6, 1.0 + (mult - 1) * 0.1)
        self.damage = int(cfg["damage"] * min(2.0, 1.0 + (mult - 1) * 0.15))
        self.size = cfg["size"]
        self.score = cfg["score"]
        self.coin_min = cfg["coin_min"]
        self.coin_max = cfg["coin_max"]
        self.xp = cfg["xp"]
        self.angle = 0.0
        self.kb_x, self.kb_y = 0.0, 0.0
        self.cooldown = 0
        self.is_boss = (ztype == "boss")
        self.is_tank = (ztype == "tank")
        self.is_spitter = (ztype == "spitter")
        self.spit_timer = random.randint(80, 140)
        self.alive = True

    def apply_knockback(self, angle, force):
        f = force * (0.3 if self.is_tank else (0.15 if self.is_boss else 1.0))
        self.kb_x += math.cos(angle) * f
        self.kb_y += math.sin(angle) * f

    def update(self, px, py, others):
        if not self.alive: return None
        if self.cooldown > 0: self.cooldown -= 1
        dx, dy = px - self.x, py - self.y
        dist = math.hypot(dx, dy)
        self.angle = math.atan2(dy, dx)

        mv_x, mv_y = (dx / dist) * self.speed, (dy / dist) * self.speed
        sep_x, sep_y = 0.0, 0.0
        for o in others:
            if o is not self and o.alive:
                odx, ody = self.x - o.x, self.y - o.y
                md = self.size + o.size
                ad = math.hypot(odx, ody)
                if 0.1 < ad < md:
                    push = (md - ad) / md
                    sep_x += (odx / ad) * push * 2.0
                    sep_y += (ody / ad) * push * 2.0

        self.x += mv_x + sep_x + self.kb_x
        self.y += mv_y + sep_y + self.kb_y
        self.kb_x *= 0.82
        self.kb_y *= 0.82

        spit = None
        if self.is_spitter and dist < 320:
            self.spit_timer -= 1
            if self.spit_timer <= 0:
                self.spit_timer = random.randint(110, 170)
                spit = AcidSpit(self.x, self.y, px, py)
        return spit

    def check_attack(self, player):
        d = math.hypot(player.x - self.x, player.y - self.y)
        if d < (self.size + player.radius) and self.cooldown <= 0:
            self.cooldown = 35
            player.take_damage(self.damage)
            return True
        return False

    def take_damage(self, amt):
        if self.is_tank: amt = max(1, int(amt * 0.85))
        self.health -= amt
        if self.health <= 0:
            self.alive = False
            return True
        return False

    def draw(self, screen, sm):
        if not self.alive: return
        spr = sm.get_zombie_sprite(self.ztype)
        rot = pygame.transform.rotate(spr, -math.degrees(self.angle))
        screen.blit(rot, rot.get_rect(center=(int(self.x), int(self.y))))

        if self.health < self.max_health and not self.is_boss:
            bw, bh = int(self.size * 1.6), 4
            bx, by = int(self.x - bw / 2), int(self.y - self.size - 8)
            pct = max(0.0, min(1.0, self.health / self.max_health))
            pygame.draw.rect(screen, (40, 40, 40), (bx, by, bw, bh))
            pygame.draw.rect(screen, RED if pct < 0.3 else (YELLOW if pct < 0.6 else GREEN), (bx, by, int(bw * pct), bh))

# =============================================================================
# 7. PLAYER CONTROLLER
# =============================================================================
class Player:
    def __init__(self, x=WIDTH // 2, y=HEIGHT // 2):
        self.x, self.y = float(x), float(y)
        self.radius = PLAYER_RADIUS
        self.speed = PLAYER_SPEED
        self.max_health = PLAYER_MAX_HEALTH
        self.health = self.max_health
        self.coins = 0
        self.xp = 0
        self.level = 1
        self.angle = 0.0
        self.is_dashing = False
        self.dash_timer = 0
        self.dash_cooldown = 0
        self.dash_cooldown_max = PLAYER_DASH_COOLDOWN
        self.dash_vx, self.dash_vy = 0.0, 0.0
        self.invincible_timer = 0
        self.inventory = WeaponInventory()
        self.upgrades = {"health": 0, "speed": 0, "damage": 0, "firerate": 0, "dash": 0}

    @property
    def current_weapon(self):
        return self.inventory.current

    def move(self, keys):
        dx, dy = 0.0, 0.0
        if keys[pygame.K_w] or keys[pygame.K_UP]: dy -= 1.0
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: dy += 1.0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: dx -= 1.0
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1.0

        if self.is_dashing:
            self.x += self.dash_vx
            self.y += self.dash_vy
            self.dash_timer -= 1
            if self.dash_timer <= 0:
                self.is_dashing = False
        else:
            d = math.hypot(dx, dy)
            if d > 0:
                self.x += (dx / d) * self.speed
                self.y += (dy / d) * self.speed

        self.x = max(self.radius + 8, min(WIDTH - self.radius - 8, self.x))
        self.y = max(self.radius + 8, min(HEIGHT - self.radius - 8, self.y))

        if self.dash_cooldown > 0: self.dash_cooldown -= 1
        if self.invincible_timer > 0: self.invincible_timer -= 1
        for w in self.inventory.weapons.values():
            w.update()

    def try_dash(self, keys, snd=None):
        if self.dash_cooldown > 0 or self.is_dashing: return False
        dx, dy = 0.0, 0.0
        if keys[pygame.K_w] or keys[pygame.K_UP]: dy -= 1.0
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: dy += 1.0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: dx -= 1.0
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1.0
        d = math.hypot(dx, dy)
        if d == 0:
            self.dash_vx = math.cos(self.angle) * PLAYER_DASH_SPEED
            self.dash_vy = math.sin(self.angle) * PLAYER_DASH_SPEED
        else:
            self.dash_vx = (dx / d) * PLAYER_DASH_SPEED
            self.dash_vy = (dy / d) * PLAYER_DASH_SPEED
        self.is_dashing = True
        self.dash_timer = PLAYER_DASH_DURATION
        self.dash_cooldown = self.dash_cooldown_max
        if snd: snd.play("dash")
        return True

    def shoot(self, tx, ty, snd=None, pm=None):
        sx = self.x + math.cos(self.angle) * 26
        sy = self.y + math.sin(self.angle) * 26
        return self.current_weapon.fire(sx, sy, tx, ty, snd, pm)

    def take_damage(self, amt, snd=None, pm=None):
        if self.is_dashing or self.invincible_timer > 0:
            return False
        self.health -= amt
        self.invincible_timer = 20
        if snd: snd.play("player_hurt")
        if pm:
            pm.add_screen_shake(7.0)
            pm.add_floating_text(self.x, self.y - 20, f"-{amt}", RED, 20)
        return True

    def add_xp(self, amt, snd=None, pm=None):
        self.xp += amt
        req = self.level * 100
        if self.xp >= req:
            self.xp -= req
            self.level += 1
            self.max_health += 15
            self.health = min(self.max_health, self.health + 30)
            self.coins += 20
            if snd: snd.play("heal")
            if pm: pm.add_floating_text(self.x, self.y - 35, f"LEVEL UP! (LVL {self.level})", CYAN, 26, 70)

    def draw(self, screen, sm):
        if self.invincible_timer > 0 and (self.invincible_timer // 3) % 2 == 0:
            return
        spr = sm.get_player_sprite(self.current_weapon.id)
        rot = pygame.transform.rotate(spr, -math.degrees(self.angle))
        screen.blit(rot, rot.get_rect(center=(int(self.x), int(self.y))))

# =============================================================================
# 8. USER INTERFACE & BUTTONS
# =============================================================================
class Button:
    def __init__(self, x, y, w, h, text, font, bg=DARK_GRAY, text_col=WHITE):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font
        self.bg = bg
        self.text_col = text_col
        self.hovered = False

    def update(self, pos):
        self.hovered = self.rect.collidepoint(pos)
        return self.hovered

    def draw(self, screen):
        col = (55, 60, 75) if self.hovered else self.bg
        pygame.draw.rect(screen, col, self.rect, border_radius=6)
        pygame.draw.rect(screen, YELLOW if self.hovered else GRAY, self.rect, 2 if self.hovered else 1, border_radius=6)
        txt = self.font.render(self.text, True, YELLOW if self.hovered else self.text_col)
        screen.blit(txt, txt.get_rect(center=self.rect.center))

class UIManager:
    def __init__(self):
        self.f_tiny = pygame.font.SysFont("Arial", 14)
        self.f_small = pygame.font.SysFont("Arial", 18)
        self.f_med = pygame.font.SysFont("Arial", 22, bold=True)
        self.f_large = pygame.font.SysFont("Arial", 36, bold=True)
        self.f_title = pygame.font.SysFont("Impact", 54)
        self.smooth_hp = PLAYER_MAX_HEALTH

    def draw_hud(self, screen, p, wave, left, score, boss):
        self.smooth_hp += (p.health - self.smooth_hp) * 0.15
        # Health bar
        bx, by, bw, bh = 24, 20, 240, 22
        pygame.draw.rect(screen, (30, 32, 38), (bx - 2, by - 2, bw + 4, bh + 4), border_radius=4)
        pygame.draw.rect(screen, (220, 140, 40), (bx, by, int(bw * max(0.0, min(1.0, self.smooth_hp / p.max_health))), bh), border_radius=3)
        hp_pct = max(0.0, min(1.0, p.health / p.max_health))
        pygame.draw.rect(screen, GREEN if hp_pct > 0.5 else (YELLOW if hp_pct > 0.25 else RED), (bx, by, int(bw * hp_pct), bh), border_radius=3)
        screen.blit(self.f_tiny.render(f"HP: {int(p.health)} / {p.max_health}", True, WHITE), (bx + 8, by + 3))

        # Dash Cooldown
        dy = by + bh + 6
        pygame.draw.rect(screen, (30, 32, 38), (bx, dy, bw, 6), border_radius=2)
        if p.dash_cooldown <= 0:
            pygame.draw.rect(screen, CYAN, (bx, dy, bw, 6), border_radius=2)
            screen.blit(self.f_tiny.render("DASH READY [SPACE]", True, CYAN), (bx + bw + 10, dy - 4))
        else:
            pct = 1.0 - (p.dash_cooldown / p.dash_cooldown_max)
            pygame.draw.rect(screen, (60, 110, 150), (bx, dy, int(bw * pct), 6), border_radius=2)

        # XP Bar
        xy = dy + 16
        needed = p.level * 100
        pygame.draw.rect(screen, (30, 32, 38), (bx, xy, bw, 8), border_radius=3)
        pygame.draw.rect(screen, PURPLE, (bx, xy, int(bw * max(0.0, min(1.0, p.xp / needed))), 8), border_radius=3)
        screen.blit(self.f_tiny.render(f"LVL {p.level} ({p.xp}/{needed} XP)", True, (210, 160, 245)), (bx, xy + 11))

        # Wave & Zombies
        wp = pygame.Rect(WIDTH // 2 - 110, 14, 220, 48)
        pygame.draw.rect(screen, (24, 26, 32, 200), wp, border_radius=6)
        pygame.draw.rect(screen, (60, 65, 75), wp, 1, border_radius=6)
        wt = self.f_med.render(f"WAVE {wave}", True, YELLOW)
        screen.blit(wt, wt.get_rect(center=(WIDTH // 2, 28)))
        zt = self.f_tiny.render(f"Zombies Remaining: {left}", True, LIGHT_GRAY)
        screen.blit(zt, zt.get_rect(center=(WIDTH // 2, 48)))

        # Score & Coins
        screen.blit(self.f_med.render(f"$ {p.coins}", True, GOLD), (WIDTH - 150, 20))
        screen.blit(self.f_small.render(f"SCORE: {score}", True, WHITE), (WIDTH - 150, 46))
        screen.blit(self.f_tiny.render("[B] Open Shop", True, YELLOW), (WIDTH - 150, 72))

        # Weapon Card
        w = p.current_weapon
        cw, ch = 220, 64
        cx, cy = WIDTH - cw - 24, HEIGHT - ch - 20
        pygame.draw.rect(screen, (24, 26, 32), (cx, cy, cw, ch), border_radius=6)
        pygame.draw.rect(screen, w.color, (cx, cy, cw, ch), 2, border_radius=6)
        screen.blit(self.f_small.render(w.name, True, WHITE), (cx + 12, cy + 8))
        if w.reloading:
            ammo_str = f"RELOADING... {int((1.0 - w.reload_timer / w.reload_time) * 100)}%"
            col = YELLOW
        elif w.ammo_cap == -1:
            ammo_str = "AMMO: ∞"
            col = GREEN
        else:
            ammo_str = f"AMMO: {w.ammo} / {w.ammo_cap}"
            col = RED if w.ammo < w.ammo_cap * 0.25 else WHITE
        screen.blit(self.f_med.render(ammo_str, True, col), (cx + 12, cy + 32))

        # Quick selector
        for idx, wid in enumerate(p.inventory.order):
            wobj = p.inventory.weapons[wid]
            rx = 24 + idx * 48
            rect = pygame.Rect(rx, HEIGHT - 46, 40, 40)
            is_active = (idx == p.inventory.active_idx)
            pygame.draw.rect(screen, (50, 55, 65) if is_active else (28, 30, 36), rect, border_radius=4)
            pygame.draw.rect(screen, wobj.color if is_active else (80, 85, 95), rect, 2 if is_active else 1, border_radius=4)
            screen.blit(self.f_tiny.render(str(idx + 1), True, WHITE if wobj.unlocked else GRAY), (rx + 4, HEIGHT - 44))
            screen.blit(self.f_tiny.render(wid[:3].upper(), True, wobj.color if wobj.unlocked else GRAY), (rx + 8, HEIGHT - 28))

        # Boss bar
        if boss and boss.alive:
            boss_w, boss_h = 600, 24
            boss_x = WIDTH // 2 - boss_w // 2
            pygame.draw.rect(screen, (30, 20, 20), (boss_x - 2, 68, boss_w + 4, boss_h + 4), border_radius=4)
            pygame.draw.rect(screen, RED, (boss_x, 70, int(boss_w * max(0.0, min(1.0, boss.health / boss.max_health))), boss_h), border_radius=3)
            bt = self.f_small.render("GOLIATH OVERLORD", True, WHITE)
            screen.blit(bt, bt.get_rect(center=(WIDTH // 2, 82)))

# =============================================================================
# 9. MASTER GAME CONTROLLER
# =============================================================================
class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        self.sound = SoundManager()
        self.sprites = SpriteManager()
        self.particles = ParticleManager()
        self.drops = DropManager()
        self.ui = UIManager()

        self.state = "MENU"
        self.high_score = 0
        self.player = None
        self.bullets = []
        self.zombies = []
        self.spits = []
        self.boss = None
        self.wave = 1
        self.score = 0
        self.kills = 0
        self.spawn_queue = []
        self.spawn_timer = 0
        self.mouse_held = False
        self.mouse_just_pressed = False

    def reset_game(self):
        self.player = Player()
        self.bullets.clear()
        self.zombies.clear()
        self.spits.clear()
        self.drops = DropManager()
        self.particles = ParticleManager()
        self.boss = None
        self.wave = 1
        self.score = 0
        self.kills = 0
        self.start_wave(self.wave)
        self.state = "PLAYING"

    def start_wave(self, wnum):
        self.spawn_queue.clear()
        self.sound.play("wave_start")
        mult = 1.0 + (wnum - 1) * 0.12
        count = 6 + wnum * 4

        if wnum % 5 == 0:
            boss = self._spawn_zombie("boss", mult * 1.2)
            self.spawn_queue.append(boss)
            self.particles.add_floating_text(WIDTH // 2, HEIGHT // 2, f"BOSS INCOMING: WAVE {wnum}!", RED, 36, 120)
            count = 6 + wnum * 2

        for _ in range(count):
            roll = random.random()
            if wnum >= 6 and roll < 0.20: zt = "spitter"
            elif wnum >= 4 and roll < 0.35: zt = "tank"
            elif wnum >= 2 and roll < 0.55: zt = "runner"
            else: zt = "walker"
            self.spawn_queue.append(self._spawn_zombie(zt, mult))

    def _spawn_zombie(self, ztype, mult):
        side = random.randint(1, 4)
        if side == 1: x, y = random.randint(0, WIDTH), -50
        elif side == 2: x, y = random.randint(0, WIDTH), HEIGHT + 50
        elif side == 3: x, y = -50, random.randint(0, HEIGHT)
        else: x, y = WIDTH + 50, random.randint(0, HEIGHT)
        return Zombie(x, y, ztype, mult)

    def handle_events(self):
        self.mouse_just_pressed = False
        scroll = 0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.running = False
            elif ev.type == pygame.MOUSEBUTTONDOWN:
                if ev.button == 1:
                    self.mouse_held = True
                    self.mouse_just_pressed = True
                elif ev.button == 4: scroll = 1
                elif ev.button == 5: scroll = -1
            elif ev.type == pygame.MOUSEBUTTONUP:
                if ev.button == 1:
                    self.mouse_held = False
            elif ev.type == pygame.KEYDOWN:
                if self.state == "PLAYING":
                    if ev.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5]:
                        self.player.inventory.switch(ev.key - pygame.K_1, self.sound)
                    elif ev.key == pygame.K_b:
                        self.state = "SHOP"
                        self.sound.play("click")
                    elif ev.key == pygame.K_SPACE:
                        self.player.try_dash(pygame.key.get_pressed(), self.sound)
                    elif ev.key in (pygame.K_ESCAPE, pygame.K_p):
                        self.state = "PAUSED"
                        self.sound.play("click")
                elif self.state in ("SHOP", "PAUSED"):
                    if ev.key in (pygame.K_b, pygame.K_ESCAPE, pygame.K_p):
                        self.state = "PLAYING"
                        self.sound.play("click")

        if self.state == "PLAYING" and scroll != 0:
            if scroll > 0: self.player.inventory.prev(self.sound)
            else: self.player.inventory.next(self.sound)

    def update_playing(self):
        mx, my = pygame.mouse.get_pos()
        keys = pygame.key.get_pressed()
        self.player.angle = math.atan2(my - self.player.y, mx - self.player.x)
        self.player.move(keys)

        can_auto = self.player.current_weapon.id == "smg"
        if (can_auto and self.mouse_held) or self.mouse_just_pressed:
            nb = self.player.shoot(mx, my, self.sound, self.particles)
            self.bullets.extend(nb)

        for b in self.bullets: b.update()
        self.bullets = [b for b in self.bullets if b.alive]

        if self.spawn_queue:
            self.spawn_timer += 1
            if self.spawn_timer >= 40:
                self.spawn_timer = 0
                z = self.spawn_queue.pop(0)
                if z.is_boss: self.boss = z
                self.zombies.append(z)

        for z in self.zombies:
            sp = z.update(self.player.x, self.player.y, self.zombies)
            if sp: self.spits.append(sp)
            z.check_attack(self.player)

        for sp in self.spits:
            sp.update()
            if math.hypot(self.player.x - sp.x, self.player.y - sp.y) < (self.player.radius + 6):
                self.player.take_damage(sp.damage, self.sound, self.particles)
                sp.alive = False
        self.spits = [s for s in self.spits if s.alive]

        # Collisions
        for b in self.bullets:
            if not b.alive: continue
            for z in self.zombies:
                if not z.alive or id(z) in b.hit_zombies: continue
                if math.hypot(b.x - z.x, b.y - z.y) < (z.size + b.radius):
                    b.hit_zombies.add(id(z))
                    b.hits_left -= 1
                    self.particles.add_blood(z.x, z.y, b.angle, count=6)
                    dmg = b.damage
                    z.apply_knockback(b.angle, 6.0)
                    if random.random() < 0.15:
                        dmg = int(dmg * 1.5)
                        self.particles.add_floating_text(z.x, z.y - 10, f"{dmg} CRIT!", RED, 22)
                    else:
                        self.particles.add_floating_text(z.x, z.y - 10, str(dmg), YELLOW, 18)
                    z.take_damage(dmg)
                    self.sound.play("zombie_hit", 0.7)

                    if b.explosive:
                        self.sound.play("explosion")
                        self.particles.add_explosion(b.x, b.y, b.blast_radius)
                        for oz in self.zombies:
                            if oz.alive:
                                d = math.hypot(b.x - oz.x, b.y - oz.y)
                                if d < b.blast_radius:
                                    oz.take_damage(int(b.damage * (1.0 - d / b.blast_radius)))
                        b.alive = False
                        break
                    if b.hits_left <= 0:
                        b.alive = False
                        break

        for z in self.zombies:
            if not z.alive:
                self.kills += 1
                self.score += z.score
                self.sound.play("zombie_die")
                self.player.add_xp(z.xp, self.sound, self.particles)
                self.drops.spawn(z)
                self.particles.add_blood(z.x, z.y, count=14)
        self.zombies = [z for z in self.zombies if z.alive]

        self.drops.update(self.player.x, self.player.y)
        # Pickups
        for d in self.drops.drops[:]:
            if math.hypot(self.player.x - d.x, self.player.y - d.y) < (self.player.radius + 14):
                if d.itype == "coin":
                    self.player.coins += d.val
                    self.sound.play("coin", 0.6)
                    self.particles.add_floating_text(d.x, d.y, f"+{d.val}$", GOLD, 18)
                    d.alive = False
                elif d.itype == "health" and self.player.health < self.player.max_health:
                    self.player.health = min(self.player.max_health, self.player.health + d.val)
                    self.sound.play("heal")
                    self.particles.add_floating_text(self.player.x, self.player.y - 15, f"+{d.val} HP", GREEN, 22)
                    d.alive = False
                elif d.itype == "ammo":
                    for w in self.player.inventory.weapons.values():
                        if w.ammo_cap > 0: w.ammo = min(w.ammo_cap, w.ammo + int(w.ammo_cap * 0.6))
                    self.sound.play("reload")
                    self.particles.add_floating_text(self.player.x, self.player.y - 15, "+AMMO REFILL", CYAN, 20)
                    d.alive = False
                elif d.itype == "nuke":
                    self.sound.play("explosion")
                    self.particles.add_explosion(WIDTH // 2, HEIGHT // 2, 200)
                    for z in self.zombies: z.take_damage(400 if z.is_boss else 9999)
                    d.alive = False

        if len(self.zombies) == 0 and len(self.spawn_queue) == 0:
            self.wave += 1
            self.player.coins += 15 + self.wave * 5
            self.particles.add_floating_text(WIDTH // 2, HEIGHT // 2, f"WAVE {self.wave} INCOMING!", YELLOW, 32, 90)
            self.start_wave(self.wave)

        self.particles.update()
        if self.player.health <= 0:
            self.sound.play("player_hurt")
            self.state = "GAMEOVER"
            if self.score > self.high_score: self.high_score = self.score

    def draw_gameplay(self):
        ox, oy = self.particles.get_shake_offset()
        surf = pygame.Surface((WIDTH, HEIGHT))
        surf.blit(self.sprites.get_background(), (0, 0))
        self.particles.draw_floor(surf)
        for d in self.drops.drops: d.draw(surf, self.sprites)
        for sp in self.spits: sp.draw(surf)
        for z in self.zombies: z.draw(surf, self.sprites)
        for b in self.bullets: b.draw(surf)
        self.player.draw(surf, self.sprites)
        self.particles.draw_effects(surf)
        self.screen.blit(surf, (ox, oy))
        self.ui.draw_hud(self.screen, self.player, self.wave, len(self.zombies) + len(self.spawn_queue), self.score, self.boss)

    def run(self):
        pygame.mouse.set_visible(False)
        while self.running:
            self.clock.tick(FPS)
            mpos = pygame.mouse.get_pos()
            self.handle_events()

            if self.state == "PLAYING":
                self.update_playing()
                self.draw_gameplay()
            elif self.state == "SHOP":
                self.draw_gameplay()
                # Draw shop modal
                ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                ov.fill((10, 12, 16, 220))
                self.screen.blit(ov, (0, 0))
                sr = pygame.Rect(120, 100, 784, 560)
                pygame.draw.rect(self.screen, (26, 28, 34), sr, border_radius=10)
                pygame.draw.rect(self.screen, GOLD, sr, 2, border_radius=10)
                t = self.ui.f_large.render("SURVIVOR ARMORY & UPGRADES", True, GOLD)
                self.screen.blit(t, t.get_rect(center=(WIDTH // 2, 140)))
                self.screen.blit(self.ui.f_med.render(f"Funds: ${self.player.coins}", True, YELLOW), (160, 175))

                btns = []
                # Weapon unlocks
                wy = 220
                for wid in ["shotgun", "smg", "sniper", "rpg"]:
                    w = self.player.inventory.weapons[wid]
                    lbl = f"{w.name} [OWNED]" if w.unlocked else f"{w.name} (${w.unlock_cost})"
                    b = Button(160, wy, 340, 42, lbl, self.ui.f_small, bg=(40, 70, 45) if w.unlocked else ((50, 55, 65) if self.player.coins >= w.unlock_cost else (35, 35, 40)))
                    b.update(mpos)
                    b.draw(self.screen)
                    btns.append(("w", wid, b))
                    wy += 70

                # Stat upgrades
                uy = 220
                for uid, cfg in SHOP_UPGRADES.items():
                    lvl = self.player.upgrades[uid]
                    cost = int(cfg["base_cost"] * (cfg["cost_mult"] ** lvl))
                    is_max = lvl >= cfg["max_level"]
                    lbl = f"{cfg['name']} [MAX]" if is_max else f"{cfg['name']} (${cost})"
                    b = Button(520, uy, 340, 42, lbl, self.ui.f_tiny, bg=(40, 70, 45) if is_max else ((50, 55, 65) if self.player.coins >= cost else (35, 35, 40)))
                    b.update(mpos)
                    b.draw(self.screen)
                    btns.append(("u", uid, b))
                    uy += 70

                cbtn = Button(WIDTH // 2 - 100, 600, 200, 40, "Resume [B / ESC]", self.ui.f_small)
                cbtn.update(mpos)
                cbtn.draw(self.screen)
                btns.append(("close", "", cbtn))

                if self.mouse_just_pressed:
                    for btype, bid, btn in btns:
                        if btn.hovered:
                            if btype == "w":
                                w = self.player.inventory.weapons[bid]
                                if not w.unlocked and self.player.coins >= w.unlock_cost:
                                    self.player.coins -= w.unlock_cost
                                    w.unlocked = True
                                    self.sound.play("coin")
                            elif btype == "u":
                                cfg = SHOP_UPGRADES[bid]
                                lvl = self.player.upgrades[bid]
                                cost = int(cfg["base_cost"] * (cfg["cost_mult"] ** lvl))
                                if lvl < cfg["max_level"] and self.player.coins >= cost:
                                    self.player.coins -= cost
                                    self.player.upgrades[bid] += 1
                                    self.sound.play("coin")
                                    if bid == "health":
                                        self.player.max_health += 25
                                        self.player.health += 25
                                    elif bid == "speed": self.player.speed += 0.4
                                    elif bid == "damage":
                                        for w in self.player.inventory.weapons.values(): w.dmg_mult += 0.15
                                    elif bid == "firerate":
                                        for w in self.player.inventory.weapons.values(): w.rate_mult -= 0.12
                                    elif bid == "dash": self.player.dash_cooldown_max = int(PLAYER_DASH_COOLDOWN * (0.8 ** self.player.upgrades[bid]))
                            elif btype == "close":
                                self.state = "PLAYING"
                                self.sound.play("click")

            elif self.state == "PAUSED":
                self.draw_gameplay()
                ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                ov.fill((10, 12, 16, 200))
                self.screen.blit(ov, (0, 0))
                pt = self.ui.f_large.render("GAME PAUSED", True, WHITE)
                self.screen.blit(pt, pt.get_rect(center=(WIDTH // 2, 240)))
                rbtn = Button(WIDTH // 2 - 120, 320, 240, 44, "RESUME", self.ui.f_small)
                mbtn = Button(WIDTH // 2 - 120, 380, 240, 44, f"AUDIO: {'MUTED' if self.sound.muted else 'ON'}", self.ui.f_small)
                qbtn = Button(WIDTH // 2 - 120, 440, 240, 44, "MAIN MENU", self.ui.f_small)
                for b in [rbtn, mbtn, qbtn]:
                    b.update(mpos)
                    b.draw(self.screen)
                if self.mouse_just_pressed:
                    if rbtn.hovered:
                        self.state = "PLAYING"
                        self.sound.play("click")
                    elif mbtn.hovered:
                        self.sound.toggle_mute()
                    elif qbtn.hovered:
                        self.state = "MENU"
                        self.sound.play("click")

            elif self.state == "MENU":
                self.screen.blit(self.sprites.get_background(), (0, 0))
                t1 = self.ui.f_title.render("ZOMBIE SURVIVAL", True, RED)
                t2 = self.ui.f_med.render("OUTBREAK: THE FINAL STAND", True, YELLOW)
                hs = self.ui.f_small.render(f"High Score: {self.high_score}", True, GOLD)
                self.screen.blit(t1, t1.get_rect(center=(WIDTH // 2, 220)))
                self.screen.blit(t2, t2.get_rect(center=(WIDTH // 2, 275)))
                self.screen.blit(hs, hs.get_rect(center=(WIDTH // 2, 315)))

                sbtn = Button(WIDTH // 2 - 140, 370, 280, 48, "START GAME", self.ui.f_med, bg=(40, 80, 50))
                qbtn = Button(WIDTH // 2 - 140, 435, 280, 48, "QUIT", self.ui.f_small)
                sbtn.update(mpos); sbtn.draw(self.screen)
                qbtn.update(mpos); qbtn.draw(self.screen)
                if self.mouse_just_pressed:
                    if sbtn.hovered:
                        self.reset_game()
                        self.sound.play("click")
                    elif qbtn.hovered: self.running = False

            elif self.state == "GAMEOVER":
                self.draw_gameplay()
                ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                ov.fill((20, 10, 12, 230))
                self.screen.blit(ov, (0, 0))
                got = self.ui.f_large.render("YOU WERE OVERWHELMED", True, RED)
                self.screen.blit(got, got.get_rect(center=(WIDTH // 2, 240)))
                stat_txt = self.ui.f_med.render(f"Wave: {self.wave}  |  Score: {self.score}  |  Kills: {self.kills}", True, WHITE)
                self.screen.blit(stat_txt, stat_txt.get_rect(center=(WIDTH // 2, 300)))
                rbtn = Button(WIDTH // 2 - 110, 370, 220, 44, "PLAY AGAIN", self.ui.f_med, bg=(40, 80, 50))
                mbtn = Button(WIDTH // 2 - 110, 430, 220, 44, "MAIN MENU", self.ui.f_small)
                rbtn.update(mpos); rbtn.draw(self.screen)
                mbtn.update(mpos); mbtn.draw(self.screen)
                if self.mouse_just_pressed:
                    if rbtn.hovered: self.reset_game()
                    elif mbtn.hovered: self.state = "MENU"

            ch = self.sprites.get_crosshair()
            self.screen.blit(ch, ch.get_rect(center=mpos))
            pygame.display.flip()

        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()