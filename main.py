"""
=============================================================================
COURSE PROJECT: 2D TOP-DOWN ZOMBIE SURVIVAL GAME
Course: CS201 - Object-Oriented Programming & Game Architecture (2nd Year CS)
Language: Python 3 (Pygame / Pygame-CE)
=============================================================================
Project Overview:
-----------------
An arcade-style 2D top-down zombie defense game demonstrating:
1. Object-Oriented Programming (OOP):
   - Base class 'Entity' inherited by 'Player' and 'Zombie'.
   - Polymorphic zombie variants ('FastZombie', 'TankZombie', 'BossZombie').
2. Physics & Mathematics:
   - 360° mouse aiming using inverse tangent (math.atan2).
   - Diagonal movement vector normalization (dx / dist, dy / dist).
   - Circle-based Euclidean distance collision detection.
3. Player Sprint & Stamina Mechanics:
   - Hold SHIFT to sprint (boosts speed from 4.0 to 6.8).
   - Dynamic stamina meter that depletes and regenerates automatically.
4. Weapon Ballistics:
   - 5 distinct firearms: Pistol, Shotgun, SMG, Sniper Rifle, RPG.
5. Developer Cheat Shortcut:
   - Press CTRL + SHIFT + ENTER anytime to directly jump to the Boss Level!
6. Zero External Asset Dependencies:
   - Fully procedural in-memory graphics and 16-bit PCM WAV sound synthesis.
=============================================================================
"""

import math
import random
import os
import sys
import struct
import io
import pygame

# =============================================================================
# 1. GLOBAL SETTINGS & CONFIGURATION
# =============================================================================
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
TARGET_FPS = 60
GAME_TITLE = "Zombie Survival: Outbreak (CS201 Project)"

# Color Palette (RGB Tuples)
COLOR_BACKGROUND = (26, 28, 34)
COLOR_DARK_GRAY  = (38, 40, 48)
COLOR_GRAY       = (80, 85, 95)
COLOR_LIGHT_GRAY = (180, 185, 195)
COLOR_WHITE      = (245, 245, 250)
COLOR_RED        = (230, 45, 45)
COLOR_GREEN      = (45, 210, 80)
COLOR_CYAN       = (50, 215, 240)
COLOR_BLUE       = (60, 140, 245)
COLOR_YELLOW     = (250, 210, 40)
COLOR_ORANGE     = (255, 130, 30)
COLOR_PURPLE     = (180, 75, 230)
COLOR_GOLD       = (255, 205, 35)

AUDIO_SAMPLE_RATE = 22050

# Player Movement & Stamina Settings
PLAYER_BASE_SPEED    = 4.0   # Normal walking speed (pixels/frame)
PLAYER_SPRINT_SPEED  = 6.8   # Speed while sprinting
PLAYER_MAX_STAMINA   = 100.0 # Maximum stamina capacity
STAMINA_DRAIN_RATE   = 0.75  # Stamina drained per frame when sprinting
STAMINA_REGEN_RATE   = 0.45  # Stamina regenerated per frame when walking/idle
STAMINA_RECOVERY_MIN = 20.0  # Minimum stamina to re-enable sprint after exhaustion

# Weapons Ballistics Configuration
WEAPONS_CONFIG = {
    "pistol": {
        "name": "M9 Sidearm",
        "damage": 25,
        "fire_rate": 15,       # Delay in frames between consecutive shots
        "spread": 0.04,        # Random spread in radians
        "speed": 14,
        "bullets_per_shot": 1,
        "ammo_capacity": -1,   # -1 indicates infinite reserve ammo
        "reload_time": 0,
        "piercing": 1,
        "explosive": False,
        "blast_radius": 0,
        "unlock_cost": 0,
        "color": COLOR_YELLOW,
        "desc": "Standard military sidearm with infinite ammunition.",
    },
    "shotgun": {
        "name": "Remington 870",
        "damage": 18,          # Per pellet (18 x 7 = 126 max damage)
        "fire_rate": 42,
        "spread": 0.26,
        "speed": 12,
        "bullets_per_shot": 7,
        "ammo_capacity": 35,
        "reload_time": 60,
        "piercing": 1,
        "explosive": False,
        "blast_radius": 0,
        "unlock_cost": 60,
        "color": COLOR_ORANGE,
        "desc": "7-pellet buckshot spread. Devastating at close range.",
    },
    "smg": {
        "name": "Vector SMG",
        "damage": 16,
        "fire_rate": 6,        # 10 rounds per second
        "spread": 0.12,
        "speed": 16,
        "bullets_per_shot": 1,
        "ammo_capacity": 140,
        "reload_time": 45,
        "piercing": 1,
        "explosive": False,
        "blast_radius": 0,
        "unlock_cost": 120,
        "color": COLOR_CYAN,
        "desc": "High cyclic rate of fire. Hold left-click to spray hordes.",
    },
    "sniper": {
        "name": "Barrett .50 Cal",
        "damage": 160,
        "fire_rate": 55,
        "spread": 0.01,
        "speed": 24,
        "bullets_per_shot": 1,
        "ammo_capacity": 20,
        "reload_time": 75,
        "piercing": 4,         # Pierces through up to 4 targets in a line
        "explosive": False,
        "blast_radius": 0,
        "unlock_cost": 200,
        "color": COLOR_BLUE,
        "desc": "Hyper-velocity armor piercer. Penetrates multiple targets.",
    },
    "rpg": {
        "name": "RPG-7 Rocket",
        "damage": 220,
        "fire_rate": 70,
        "spread": 0.03,
        "speed": 10,
        "bullets_per_shot": 1,
        "ammo_capacity": 12,
        "reload_time": 90,
        "piercing": 1,
        "explosive": True,
        "blast_radius": 110,
        "unlock_cost": 320,
        "color": COLOR_RED,
        "desc": "High-explosive ordnance with massive area-of-effect blast.",
    }
}

# Shop Stat Upgrade Definitions
SHOP_UPGRADES = {
    "health": {
        "name": "Kevlar Vest (+25 Max HP)",
        "base_cost": 30,
        "cost_multiplier": 1.5,
        "max_level": 5,
        "desc": "Increases player maximum health and restores 25 HP.",
    },
    "speed": {
        "name": "Tactical Boots (+0.4 Speed)",
        "base_cost": 35,
        "cost_multiplier": 1.6,
        "max_level": 5,
        "desc": "Improves base walking speed and sprinting agility.",
    },
    "damage": {
        "name": "Hollow Point Rounds (+15% Damage)",
        "base_cost": 45,
        "cost_multiplier": 1.7,
        "max_level": 5,
        "desc": "Boosts bullet damage output across all weapons.",
    }
}

# =============================================================================
# 2. PROCEDURAL SOUND SYNTHESIZER
# =============================================================================
def _create_wav_stream(samples, sample_rate=AUDIO_SAMPLE_RATE):
    """Encodes a list of float audio samples (-1.0 to 1.0) into standard WAV bytes."""
    buf = io.BytesIO()
    n = len(samples)
    buf.write(b'RIFF' + struct.pack('<I', 36 + n * 2) + b'WAVEfmt ')
    buf.write(struct.pack('<IHHIIHH', 16, 1, 1, sample_rate, sample_rate * 2, 2, 16))
    buf.write(b'data' + struct.pack('<I', n * 2))
    for s in samples:
        buf.write(struct.pack('<h', int(max(-1.0, min(1.0, s)) * 32767)))
    buf.seek(0)
    return buf.read()

def _synthesize_sound(name):
    """Generates synthetic audio waveform profiles for weapons and impacts."""
    if name == "pistol":
        n = int(AUDIO_SAMPLE_RATE * 0.12)
        return _create_wav_stream([
            ((0.5 * math.sin(2 * math.pi * 420 * math.exp(-t * 28) * t)) +
             (0.5 * (random.random() * 2 - 1))) * math.exp(-t * 35)
            for t in [i / AUDIO_SAMPLE_RATE for i in range(n)]
        ])
    elif name == "shotgun":
        n = int(AUDIO_SAMPLE_RATE * 0.28)
        return _create_wav_stream([
            ((0.45 * math.sin(2 * math.pi * 160 * math.exp(-t * 12) * t)) +
             (0.55 * (random.random() * 2 - 1))) * math.exp(-t * 14) * 1.1
            for t in [i / AUDIO_SAMPLE_RATE for i in range(n)]
        ])
    elif name == "smg":
        n = int(AUDIO_SAMPLE_RATE * 0.08)
        return _create_wav_stream([
            ((0.35 * math.sin(2 * math.pi * 600 * math.exp(-t * 30) * t)) +
             (0.65 * (random.random() * 2 - 1))) * math.exp(-t * 45)
            for t in [i / AUDIO_SAMPLE_RATE for i in range(n)]
        ])
    elif name == "sniper":
        n = int(AUDIO_SAMPLE_RATE * 0.35)
        return _create_wav_stream([
            ((0.4 * math.sin(2 * math.pi * (900 * math.exp(-t * 20) + 120) * t)) +
             (0.6 * (random.random() * 2 - 1))) * math.exp(-t * 11) * 1.2
            for t in [i / AUDIO_SAMPLE_RATE for i in range(n)]
        ])
    elif name == "rpg":
        n = int(AUDIO_SAMPLE_RATE * 0.25)
        return _create_wav_stream([
            ((0.4 * math.sin(2 * math.pi * (110 + 90 * math.sin(t * 40)) * t)) +
             (0.6 * (random.random() * 2 - 1))) * min(1.0, t * 15) * math.exp(-t * 6)
            for t in [i / AUDIO_SAMPLE_RATE for i in range(n)]
        ])
    elif name == "explosion":
        n = int(AUDIO_SAMPLE_RATE * 0.6)
        return _create_wav_stream([
            ((0.5 * math.sin(2 * math.pi * (80 * math.exp(-t * 3)) * t)) +
             (0.5 * (random.random() * 2 - 1))) * math.exp(-t * 5) * 1.3
            for t in [i / AUDIO_SAMPLE_RATE for i in range(n)]
        ])
    elif name == "zombie_hit":
        n = int(AUDIO_SAMPLE_RATE * 0.1)
        return _create_wav_stream([
            (math.sin(2 * math.pi * (180 * math.exp(-t * 20) + 70) * t) * 0.6 +
             (random.random() * 2 - 1) * 0.4) * math.exp(-t * 30)
            for t in [i / AUDIO_SAMPLE_RATE for i in range(n)]
        ])
    elif name == "zombie_die":
        n = int(AUDIO_SAMPLE_RATE * 0.22)
        return _create_wav_stream([
            (math.sin(2 * math.pi * (140 - 90 * (i / n)) * t) * 0.7 +
             (random.random() * 2 - 1) * 0.3) * math.exp(-t * 12)
            for i, t in enumerate([j / AUDIO_SAMPLE_RATE for j in range(n)])
        ])
    elif name == "player_hurt":
        n = int(AUDIO_SAMPLE_RATE * 0.18)
        return _create_wav_stream([
            (math.sin(2 * math.pi * (220 - 120 * (i / n)) * t) * 0.5 +
             (random.random() * 2 - 1) * 0.5) * math.exp(-t * 18)
            for i, t in enumerate([j / AUDIO_SAMPLE_RATE for j in range(n)])
        ])
    elif name == "coin":
        n = int(AUDIO_SAMPLE_RATE * 0.15)
        return _create_wav_stream([
            (math.sin(2 * math.pi * (987.77 if t < 0.07 else 1318.51) * t) +
             0.3 * math.sin(4 * math.pi * (987.77 if t < 0.07 else 1318.51) * t)) * 0.5 * math.exp(-t * 20)
            for t in [i / AUDIO_SAMPLE_RATE for i in range(n)]
        ])
    elif name == "heal":
        n = int(AUDIO_SAMPLE_RATE * 0.3)
        freqs = [523.25, 659.25, 783.99, 1046.50]
        return _create_wav_stream([
            math.sin(2 * math.pi * freqs[min(3, int(t / 0.075))] * t) * 0.6 * math.sin(math.pi * (i / n))
            for i, t in enumerate([j / AUDIO_SAMPLE_RATE for j in range(n)])
        ])
    elif name == "wave_start":
        n = int(AUDIO_SAMPLE_RATE * 0.6)
        return _create_wav_stream([
            (0.5 * math.sin(2 * math.pi * (220 if t < 0.25 else 330) * t) +
             0.5 * (2 * (((220 if t < 0.25 else 330) * t) % 1) - 1)) * 0.6 * (math.sin(math.pi * (i / n)) ** 0.5)
            for i, t in enumerate([j / AUDIO_SAMPLE_RATE for j in range(n)])
        ])
    elif name == "click":
        n = int(AUDIO_SAMPLE_RATE * 0.03)
        return _create_wav_stream([
            math.sin(2 * math.pi * 1800 * t) * 0.5 * math.exp(-t * 120)
            for t in [i / AUDIO_SAMPLE_RATE for i in range(n)]
        ])
    elif name == "reload":
        n = int(AUDIO_SAMPLE_RATE * 0.16)
        return _create_wav_stream([
            (math.sin(2 * math.pi * 1200 * t) * math.exp(-abs(t - 0.03) * 60) +
             math.sin(2 * math.pi * 900 * t) * math.exp(-abs(t - 0.10) * 60)) * 0.6
            for t in [i / AUDIO_SAMPLE_RATE for i in range(n)]
        ])
    return None

class SoundManager:
    """Manages sound effect playback, volume scaling, and muting."""
    def __init__(self):
        self.muted = False
        self.volume = 0.7
        self.sounds = {}
        self.enabled = False

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.pre_init(AUDIO_SAMPLE_RATE, -16, 1, 512)
                pygame.mixer.init()
            sfx_names = [
                "pistol", "shotgun", "smg", "sniper", "rpg",
                "explosion", "zombie_hit", "zombie_die", "player_hurt",
                "coin", "heal", "wave_start", "click", "reload"
            ]
            for sname in sfx_names:
                stream = _synthesize_sound(sname)
                if stream:
                    snd = pygame.mixer.Sound(io.BytesIO(stream))
                    snd.set_volume(self.volume)
                    self.sounds[sname] = snd
            self.enabled = True
        except Exception as err:
            print(f"[SoundManager] Audio initialization notice: {err}")

    def play(self, sound_name, volume_scale=1.0):
        if not self.enabled or self.muted:
            return
        snd = self.sounds.get(sound_name)
        if snd:
            snd.set_volume(max(0.0, min(1.0, self.volume * volume_scale)))
            snd.play()

    def toggle_mute(self):
        self.muted = not self.muted
        return self.muted

# =============================================================================
# 3. PROCEDURAL SPRITES & TEXTURE GENERATOR
# =============================================================================
class SpriteManager:
    """Renders and caches 2D surfaces for player, weapons, zombies, and terrain."""
    def __init__(self):
        self.cache = {}
        self.cached_bg = None

    def get_background(self):
        """Builds a tiled apocalyptic pavement background with subtle wear and vignette."""
        if self.cached_bg:
            return self.cached_bg

        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        surf.fill((28, 30, 36))

        for x in range(0, SCREEN_WIDTH, 64):
            for y in range(0, SCREEN_HEIGHT, 64):
                pygame.draw.rect(surf, (30, 32, 38), (x, y, 64, 64))
                pygame.draw.rect(surf, (20, 22, 26), (x, y, 64, 64), 1)

        random.seed(101)
        for _ in range(25):
            cx, cy = random.randint(40, SCREEN_WIDTH - 40), random.randint(40, SCREEN_HEIGHT - 40)
            points = [(cx, cy)]
            for _ in range(4):5tf6vg 6
                cx += random.randint(-22, 22)
                cy += random.randint(-22, 22)
                points.append((cx, cy))
            pygame.draw.lines(surf, (18, 18, 22), False, points, 1)
        random.seed()

        vignette = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        center_x, center_y = SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2
        max_dist = math.hypot(center_x, center_y)
        for r in range(int(max_dist * 0.45), int(max_dist), 28):
            alpha = int(((r - max_dist * 0.45) / (max_dist * 0.55)) * 140)
            ring = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            pygame.draw.rect(ring, (0, 0, 0, min(140, alpha)), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
            mask = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            pygame.draw.circle(mask, (255, 255, 255, 255), (int(center_x), int(center_y)), r)
            ring.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
            vignette.blit(ring, (0, 0))

        surf.blit(vignette, (0, 0))
        self.cached_bg = surf
        return self.cached_bg

    def get_player_sprite(self, weapon_type="pistol"):
        """Draws top-down survivor with weapon, flashlight cone, and hands."""
        key = f"player_{weapon_type}"
        if key in self.cache:
            return self.cache[key]

        size = 64
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        cx, cy = 32, 32

        pygame.draw.polygon(surf, (255, 255, 220, 25), [(cx, cy), (62, cy - 14), (62, cy + 14)])

        pygame.draw.ellipse(surf, (40, 50, 65), (cx - 14, cy - 12, 28, 24))
        pygame.draw.ellipse(surf, (65, 75, 55), (cx - 11, cy - 10, 22, 20))
        pygame.draw.circle(surf, (215, 175, 140), (cx - 2, cy), 8)
        pygame.draw.circle(surf, (50, 55, 45), (cx - 2, cy), 7)

        hand_color = (215, 175, 140)
        if weapon_type == "shotgun":
            pygame.draw.circle(surf, hand_color, (cx + 10, cy - 7), 4)
            pygame.draw.circle(surf, hand_color, (cx + 18, cy + 4), 4)
            pygame.draw.rect(surf, (90, 55, 30), (cx + 4, cy - 2, 14, 5))
            pygame.draw.rect(surf, (40, 42, 45), (cx + 14, cy - 2, 16, 4))
        elif weapon_type == "smg":
            pygame.draw.circle(surf, hand_color, (cx + 8, cy - 6), 4)
            pygame.draw.circle(surf, hand_color, (cx + 14, cy + 2), 4)
            pygame.draw.rect(surf, (35, 38, 42), (cx + 6, cy - 2, 16, 5))
            pygame.draw.rect(surf, (20, 20, 20), (cx + 10, cy + 3, 4, 7))
        elif weapon_type == "sniper":
            pygame.draw.circle(surf, hand_color, (cx + 8, cy - 6), 4)
            pygame.draw.circle(surf, hand_color, (cx + 16, cy + 3), 4)
            pygame.draw.rect(surf, (50, 52, 55), (cx + 4, cy - 2, 26, 4))
            pygame.draw.rect(surf, (20, 20, 20), (cx + 10, cy - 5, 10, 3))
        elif weapon_type == "rpg":
            pygame.draw.circle(surf, hand_color, (cx + 6, cy - 8), 4)
            pygame.draw.circle(surf, hand_color, (cx + 14, cy + 6), 4)
            pygame.draw.rect(surf, (55, 70, 45), (cx - 8, cy - 3, 34, 7))
            pygame.draw.polygon(surf, (180, 40, 30), [(cx + 26, cy), (cx + 20, cy - 5), (cx + 20, cy + 5)])
        else:
            pygame.draw.circle(surf, hand_color, (cx + 10, cy - 5), 4)
            pygame.draw.circle(surf, hand_color, (cx + 12, cy + 4), 4)
            pygame.draw.rect(surf, (35, 35, 40), (cx + 8, cy - 2, 12, 4))

        self.cache[key] = surf
        return surf

    def get_zombie_sprite(self, ztype="normal", radius=20):
        """Draws distinct visual variants for each zombie archetype."""
        key = f"zombie_{ztype}_{radius}"
        if key in self.cache:
            return self.cache[key]

        size = radius * 2 + 16
        cx, cy = size // 2, size // 2
        surf = pygame.Surface((size, size), pygame.SRCALPHA)

        if ztype == "fast":
            pygame.draw.ellipse(surf, (90, 35, 30), (cx - radius * 0.6, cy - radius * 0.5, radius * 1.2, radius * 1.0))
            pygame.draw.circle(surf, (190, 65, 55), (cx, cy), int(radius * 0.52))
            pygame.draw.line(surf, (170, 55, 45), (cx + 4, cy - 7), (cx + radius + 6, cy - 7), 3)
            pygame.draw.line(surf, (170, 55, 45), (cx + 4, cy + 7), (cx + radius + 6, cy + 7), 3)
            pygame.draw.circle(surf, (255, 180, 20), (cx + 5, cy - 3), 2)
            pygame.draw.circle(surf, (255, 180, 20), (cx + 5, cy + 3), 2)
        elif ztype == "tank":
            pygame.draw.ellipse(surf, (60, 55, 70), (cx - radius * 0.8, cy - radius * 0.7, radius * 1.6, radius * 1.4))
            pygame.draw.circle(surf, (75, 80, 75), (cx - 4, cy), int(radius * 0.5))
            pygame.draw.rect(surf, (110, 115, 125), (cx - 10, cy - radius * 0.7, 18, 6))
            pygame.draw.rect(surf, (110, 115, 125), (cx - 10, cy + radius * 0.7 - 6, 18, 6))
            pygame.draw.circle(surf, (65, 70, 65), (cx + int(radius * 0.7), cy - int(radius * 0.4)), 8)
            pygame.draw.circle(surf, (65, 70, 65), (cx + int(radius * 0.7), cy + int(radius * 0.4)), 8)
            pygame.draw.circle(surf, (255, 230, 40), (cx + 4, cy - 4), 3)
            pygame.draw.circle(surf, (255, 230, 40), (cx + 4, cy + 4), 3)
        elif ztype == "boss":
            pygame.draw.circle(surf, (160, 20, 20, 60), (cx, cy), radius + 6)
            pygame.draw.ellipse(surf, (70, 20, 25), (cx - radius * 0.9, cy - radius * 0.8, radius * 1.8, radius * 1.6))
            pygame.draw.circle(surf, (120, 25, 30), (cx - 4, cy), int(radius * 0.55))
            pygame.draw.circle(surf, (90, 20, 25), (cx + int(radius * 0.7), cy - int(radius * 0.5)), 12)
            pygame.draw.circle(surf, (90, 20, 25), (cx + int(radius * 0.7), cy + int(radius * 0.5)), 12)
            pygame.draw.circle(surf, (255, 60, 60), (cx + 8, cy - 6), 4)
            pygame.draw.circle(surf, (255, 60, 60), (cx + 8, cy + 6), 4)
        else:
            pygame.draw.ellipse(surf, (50, 60, 45), (cx - radius * 0.7, cy - radius * 0.6, radius * 1.4, radius * 1.2))
            pygame.draw.circle(surf, (90, 135, 80), (cx - 2, cy), int(radius * 0.55))
            pygame.draw.line(surf, (80, 125, 75), (cx + 2, cy - 6), (cx + radius + 4, cy - 4), 3)
            pygame.draw.line(surf, (80, 125, 75), (cx + 2, cy + 6), (cx + radius + 3, cy + 5), 3)
            pygame.draw.circle(surf, (220, 30, 30), (cx + 4, cy - 3), 2)
            pygame.draw.circle(surf, (220, 30, 30), (cx + 4, cy + 3), 2)

        self.cache[key] = surf
        return surf

    def get_pickup_sprite(self, ptype="health"):
        if ptype in self.cache:
            return self.cache[ptype]

        size = 28
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        cx, cy = 14, 14
        if ptype == "health":
            pygame.draw.rect(surf, (240, 240, 245), (2, 2, 24, 24), border_radius=4)
            pygame.draw.rect(surf, COLOR_RED, (cx - 3, cy - 8, 6, 16))
            pygame.draw.rect(surf, COLOR_RED, (cx - 8, cy - 3, 16, 6))
        elif ptype == "ammo":
            pygame.draw.rect(surf, (55, 75, 45), (2, 2, 24, 24), border_radius=3)
            pygame.draw.rect(surf, COLOR_YELLOW, (cx - 5, cy - 5, 4, 10))
            pygame.draw.rect(surf, COLOR_YELLOW, (cx + 1, cy - 5, 4, 10))
        elif ptype == "coin":
            pygame.draw.circle(surf, COLOR_GOLD, (cx, cy), 11)
            pygame.draw.circle(surf, (255, 235, 120), (cx, cy), 9)

        self.cache[ptype] = surf
        return surf

    def get_crosshair(self):
        if "crosshair" in self.cache:
            return self.cache["crosshair"]

        size = 32
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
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
# 4. PARTICLE ENGINE & COMBAT JUICE
# =============================================================================
class FloatingCombatText:
    """Floating and fading numerical text for damage values and coin rewards."""
    def __init__(self, x, y, text, color=COLOR_YELLOW, font_size=20, duration=45):
        self.x = float(x)
        self.y = float(y)
        self.text = text
        self.color = color
        self.duration = duration
        self.max_duration = duration
        self.font = pygame.font.SysFont("Arial", font_size, bold=True)

    def update(self):
        self.y -= 1.4
        self.duration -= 1
        return self.duration > 0

    def draw(self, screen):
        alpha = int((self.duration / self.max_duration) * 255)
        surf = self.font.render(self.text, True, self.color)
        surf.set_alpha(max(0, min(255, alpha)))
        screen.blit(surf, surf.get_rect(center=(int(self.x), int(self.y))))

class VisualParticle:
    def __init__(self, x, y, vx, vy, color, radius, duration, shrink=True):
        self.x = float(x)
        self.y = float(y)
        self.vx = vx
        self.vy = vy
        self.color = color
        self.radius = radius
        self.duration = duration
        self.max_duration = duration
        self.shrink = shrink

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.duration -= 1
        return self.duration > 0

    def draw(self, screen):
        life_ratio = self.duration / self.max_duration
        r = max(1, int(self.radius * (life_ratio if self.shrink else 1.0)))
        alpha = int(life_ratio * 255)
        p_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        c = (self.color[0], self.color[1], self.color[2], max(0, min(255, alpha)))
        pygame.draw.circle(p_surf, c, (r, r), r)
        screen.blit(p_surf, (int(self.x - r), int(self.y - r)))

class ParticleManager:
    def __init__(self):
        self.particles = []
        self.texts = []
        self.floor_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self.screen_shake = 0.0

    def add_screen_shake(self, amount):
        self.screen_shake = min(30.0, self.screen_shake + amount)

    def get_shake_offset(self):
        if self.screen_shake > 0.5:
            ox = random.uniform(-self.screen_shake, self.screen_shake)
            oy = random.uniform(-self.screen_shake, self.screen_shake)
            self.screen_shake *= 0.88
            return int(ox), int(oy)
        self.screen_shake = 0.0
        return 0, 0

    def add_floating_text(self, x, y, text, color=COLOR_YELLOW, font_size=20, duration=45):
        self.texts.append(FloatingCombatText(x, y, text, color, font_size, duration))

    def add_blood_splatter(self, x, y, angle=None, count=8):
        for _ in range(count):
            p_ang = (angle + random.uniform(-0.6, 0.6)) if angle is not None else random.uniform(0, math.tau)
            speed = random.uniform(2.0, 7.0)
            self.particles.append(VisualParticle(
                x, y, math.cos(p_ang) * speed, math.sin(p_ang) * speed,
                (160, 20, 30), random.randint(2, 5), random.randint(12, 22), shrink=False
            ))
        pygame.draw.circle(self.floor_surface, (110, 15, 20, 140), (int(x), int(y)), random.randint(5, 12))

    def add_muzzle_flash(self, x, y, angle):
        for _ in range(5):
            p_ang = angle + random.uniform(-0.35, 0.35)
            speed = random.uniform(4.0, 8.0)
            self.particles.append(VisualParticle(
                x, y, math.cos(p_ang) * speed, math.sin(p_ang) * speed,
                (255, 220, 100), random.randint(2, 4), random.randint(4, 8)
            ))

    def add_explosion(self, x, y, radius=80):
        self.add_screen_shake(12.0)
        for _ in range(35):
            ang = random.uniform(0, math.tau)
            speed = random.uniform(3.0, 8.0)
            col = random.choice([(255, 220, 80), (255, 100, 30), (220, 40, 20)])
            self.particles.append(VisualParticle(
                x, y, math.cos(ang) * speed, math.sin(ang) * speed,
                col, random.randint(4, 8), random.randint(18, 28)
            ))
        pygame.draw.circle(self.floor_surface, (20, 20, 25, 180), (int(x), int(y)), int(radius * 0.5))

    def update(self):
        self.particles = [p for p in self.particles if p.update()]
        self.texts = [t for t in self.texts if t.update()]

    def draw_floor(self, screen):
        screen.blit(self.floor_surface, (0, 0))

    def draw_effects(self, screen):
        for p in self.particles:
            p.draw(screen)
        for t in self.texts:
            t.draw(screen)

# =============================================================================
# 5. PROJECTILES & WEAPONS SYSTEM
# =============================================================================
class Bullet:
    def __init__(self, x, y, angle, damage, speed, piercing=1, explosive=False, blast_radius=0, color=COLOR_YELLOW):
        self.x = float(x)
        self.y = float(y)
        self.angle = angle
        self.damage = damage
        self.speed = speed
        self.piercing = piercing
        self.hits_left = piercing
        self.explosive = explosive
        self.blast_radius = blast_radius
        self.color = color
        self.radius = 4 if explosive else (3 if piercing > 1 else 2)

        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.hit_zombies = set()
        self.alive = True

    def update(self):
        self.x += self.vx
        self.y += self.vy

        margin = 60
        if (self.x < -margin or self.x > SCREEN_WIDTH + margin or
            self.y < -margin or self.y > SCREEN_HEIGHT + margin):
            self.alive = False

    def draw(self, screen):
        if not self.alive:
            return

        if self.explosive:
            tail_x = self.x - math.cos(self.angle) * 14
            tail_y = self.y - math.sin(self.angle) * 14
            pygame.draw.line(screen, (80, 90, 70), (int(tail_x), int(tail_y)), (int(self.x), int(self.y)), 4)
            pygame.draw.circle(screen, COLOR_RED, (int(self.x), int(self.y)), 4)
        elif self.piercing > 1:
            tail_x = self.x - math.cos(self.angle) * 20
            tail_y = self.y - math.sin(self.angle) * 20
            pygame.draw.line(screen, COLOR_CYAN, (int(tail_x), int(tail_y)), (int(self.x), int(self.y)), 3)
        else:
            tail_x = self.x - math.cos(self.angle) * 10
            tail_y = self.y - math.sin(self.angle) * 10
            pygame.draw.line(screen, self.color, (int(tail_x), int(tail_y)), (int(self.x), int(self.y)), self.radius)

class Weapon:
    def __init__(self, weapon_id, config):
        self.id = weapon_id
        self.name = config["name"]
        self.base_damage = config["damage"]
        self.base_fire_rate = config["fire_rate"]
        self.spread = config["spread"]
        self.speed = config["speed"]
        self.bullets_per_shot = config["bullets_per_shot"]
        self.ammo_capacity = config["ammo_capacity"]
        self.current_ammo = self.ammo_capacity
        self.reload_time = config["reload_time"]
        self.piercing = config["piercing"]
        self.explosive = config["explosive"]
        self.blast_radius = config["blast_radius"]
        self.unlock_cost = config["unlock_cost"]
        self.color = config["color"]
        self.desc = config["desc"]

        self.unlocked = (self.unlock_cost == 0)
        self.cooldown_timer = 0
        self.reload_timer = 0
        self.is_reloading = False
        self.damage_multiplier = 1.0

    @property
    def damage(self):
        return int(self.base_damage * self.damage_multiplier)

    def update(self):
        if self.cooldown_timer > 0:
            self.cooldown_timer -= 1
        if self.is_reloading:
            self.reload_timer -= 1
            if self.reload_timer <= 0:
                self.is_reloading = False
                self.current_ammo = self.ammo_capacity

    def fire(self, spawn_x, spawn_y, target_x, target_y, sound_manager=None, particle_manager=None):
        if self.is_reloading or self.cooldown_timer > 0:
            return []

        if self.current_ammo == 0:
            if not self.is_reloading and self.ammo_capacity > 0:
                self.is_reloading = True
                self.reload_timer = self.reload_time
                if sound_manager:
                    sound_manager.play("reload")
            return []

        base_angle = math.atan2(target_y - spawn_y, target_x - spawn_x)

        spawned_bullets = []
        for _ in range(self.bullets_per_shot):
            spread_offset = random.uniform(-self.spread, self.spread)
            bullet = Bullet(
                spawn_x, spawn_y, base_angle + spread_offset,
                self.damage, self.speed, self.piercing,
                self.explosive, self.blast_radius, self.color
            )
            spawned_bullets.append(bullet)

        if self.current_ammo > 0:
            self.current_ammo -= 1

        self.cooldown_timer = self.base_fire_rate

        if sound_manager:
            sound_manager.play(self.id)
        if particle_manager:
            particle_manager.add_muzzle_flash(spawn_x, spawn_y, base_angle)

        return spawned_bullets

class WeaponInventory:
    def __init__(self):
        self.weapons = {wid: Weapon(wid, cfg) for wid, cfg in WEAPONS_CONFIG.items()}
        self.order = ["pistol", "shotgun", "smg", "sniper", "rpg"]
        self.active_index = 0

    @property
    def current_weapon(self):
        return self.weapons[self.order[self.active_index]]

    def switch_to(self, slot_index, sound_manager=None):
        if 0 <= slot_index < len(self.order):
            target_id = self.order[slot_index]
            if self.weapons[target_id].unlocked:
                if self.active_index != slot_index:
                    self.active_index = slot_index
                    if sound_manager:
                        sound_manager.play("click")
                return True
        return False

    def next_weapon(self, sound_manager=None):
        for step in range(1, len(self.order)):
            candidate = (self.active_index + step) % len(self.order)
            if self.weapons[self.order[candidate]].unlocked:
                self.active_index = candidate
                if sound_manager:
                    sound_manager.play("click")
                break

    def prev_weapon(self, sound_manager=None):
        for step in range(1, len(self.order)):
            candidate = (self.active_index - step) % len(self.order)
            if self.weapons[self.order[candidate]].unlocked:
                self.active_index = candidate
                if sound_manager:
                    sound_manager.play("click")
                break

    def replenish_all_ammo(self, percent=0.6):
        for w in self.weapons.values():
            if w.ammo_capacity > 0:
                w.current_ammo = min(w.ammo_capacity, w.current_ammo + int(w.ammo_capacity * percent))

# =============================================================================
# 6. COLLECTIBLES & DROPS
# =============================================================================
class DropItem:
    def __init__(self, x, y, item_type, value=1):
        self.x = float(x)
        self.y = float(y)
        self.item_type = item_type
        self.value = value
        self.alive = True
        self.lifespan = 1800
        self.float_offset = random.uniform(0, math.tau)

    def update(self, player_x, player_y):
        self.lifespan -= 1
        if self.lifespan <= 0:
            self.alive = False
            return

        self.float_offset += 0.08
        dx = player_x - self.x
        dy = player_y - self.y
        dist = math.hypot(dx, dy)

        magnet_range = 90 if self.item_type == "coin" else 55
        if 0.1 < dist < magnet_range:
            pull_speed = 4.5 * (1.0 - dist / magnet_range) + 1.5
            self.x += (dx / dist) * pull_speed
            self.y += (dy / dist) * pull_speed

    def draw(self, screen, sprite_manager):
        if not self.alive:
            return
        bob_y = math.sin(self.float_offset) * 3
        sprite = sprite_manager.get_pickup_sprite(self.item_type)
        screen.blit(sprite, sprite.get_rect(center=(int(self.x), int(self.y + bob_y))))

class DropManager:
    def __init__(self):
        self.drops = []

    def spawn_from_zombie(self, zombie):
        coins = random.randint(zombie.coin_min, zombie.coin_max)
        self.drops.append(DropItem(zombie.x, zombie.y, "coin", coins))

        roll = random.random()
        if zombie.is_boss:
            self.drops.append(DropItem(zombie.x - 15, zombie.y - 15, "health", 50))
            self.drops.append(DropItem(zombie.x + 15, zombie.y + 15, "ammo", 1))
        elif roll < 0.15:
            self.drops.append(DropItem(zombie.x, zombie.y, "health", 25))
        elif roll < 0.30:
            self.drops.append(DropItem(zombie.x, zombie.y, "ammo", 1))

    def update(self, player_x, player_y):
        for drop in self.drops:
            drop.update(player_x, player_y)
        self.drops = [d for d in self.drops if d.alive]

    def check_collection(self, player, sound_manager, particle_manager):
        for d in self.drops[:]:
            dist = math.hypot(player.x - d.x, player.y - d.y)
            if dist < (player.radius + 14):
                if d.item_type == "coin":
                    player.coins += d.value
                    sound_manager.play("coin", 0.6)
                    particle_manager.add_floating_text(d.x, d.y, f"+${d.value}", COLOR_GOLD, 18)
                    d.alive = False
                elif d.item_type == "health" and player.health < player.max_health:
                    player.health = min(player.max_health, player.health + d.value)
                    sound_manager.play("heal")
                    particle_manager.add_floating_text(player.x, player.y - 15, f"+{d.value} HP", COLOR_GREEN, 20)
                    d.alive = False
                elif d.item_type == "ammo":
                    player.inventory.replenish_all_ammo(0.6)
                    sound_manager.play("reload")
                    particle_manager.add_floating_text(player.x, player.y - 15, "+AMMO REFILL", COLOR_CYAN, 20)
                    d.alive = False

# =============================================================================
# 7. OOP ENTITY HIERARCHY
# =============================================================================
class Entity:
    """
    Abstract Base Class for mobile physical objects in the game world.
    """
    def __init__(self, x, y, radius, max_health, speed):
        self.x = float(x)
        self.y = float(y)
        self.radius = radius
        self.max_health = max_health
        self.health = max_health
        self.speed = speed
        self.angle = 0.0
        self.alive = True

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.alive = False
            return True
        return False

class Player(Entity):
    """
    Human-controlled Survivor Entity.
    Demonstrates Sprinting with Stamina, Aiming, Shooting, and Inventory.
    """
    def __init__(self, x=SCREEN_WIDTH // 2, y=SCREEN_HEIGHT // 2):
        super().__init__(x, y, radius=22, max_health=100, speed=PLAYER_BASE_SPEED)

        # Stamina & Sprint Mechanics (Holding Shift)
        self.stamina = PLAYER_MAX_STAMINA
        self.max_stamina = PLAYER_MAX_STAMINA
        self.is_sprinting = False
        self.is_exhausted = False

        self.coins = 0
        self.xp = 0
        self.level = 1

        self.inventory = WeaponInventory()
        self.invincible_timer = 0
        self.upgrades = {"health": 0, "speed": 0, "damage": 0}

    @property
    def current_weapon(self):
        return self.inventory.current_weapon

    def move(self, keys):
        dx, dy = 0.0, 0.0
        if keys[pygame.K_w] or keys[pygame.K_UP]:    dy -= 1.0
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy += 1.0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx -= 1.0
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1.0

        is_moving = (dx != 0.0 or dy != 0.0)

        # Sprint logic (Shift key)
        shift_held = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]

        if self.is_exhausted and self.stamina >= STAMINA_RECOVERY_MIN:
            self.is_exhausted = False

        if shift_held and is_moving and not self.is_exhausted and self.stamina > 0:
            self.is_sprinting = True
            current_speed = self.speed * (PLAYER_SPRINT_SPEED / PLAYER_BASE_SPEED)
            self.stamina = max(0.0, self.stamina - STAMINA_DRAIN_RATE)
            if self.stamina == 0.0:
                self.is_exhausted = True
        else:
            self.is_sprinting = False
            current_speed = self.speed
            self.stamina = min(self.max_stamina, self.stamina + STAMINA_REGEN_RATE)

        dist = math.hypot(dx, dy)
        if dist > 0:
            self.x += (dx / dist) * current_speed
            self.y += (dy / dist) * current_speed

        margin = self.radius + 8
        self.x = max(margin, min(SCREEN_WIDTH - margin, self.x))
        self.y = max(margin, min(SCREEN_HEIGHT - margin, self.y))

        if self.invincible_timer > 0:
            self.invincible_timer -= 1

        for weapon in self.inventory.weapons.values():
            weapon.update()

    def aim_at(self, mouse_x, mouse_y):
        dx = mouse_x - self.x
        dy = mouse_y - self.y
        self.angle = math.atan2(dy, dx)

    def shoot(self, target_x, target_y, sound_manager=None, particle_manager=None):
        barrel_offset = 26
        spawn_x = self.x + math.cos(self.angle) * barrel_offset
        spawn_y = self.y + math.sin(self.angle) * barrel_offset
        return self.current_weapon.fire(spawn_x, spawn_y, target_x, target_y, sound_manager, particle_manager)

    def take_damage(self, amount, sound_manager=None, particle_manager=None):
        if self.invincible_timer > 0:
            return False

        self.health -= amount
        self.invincible_timer = 22
        if sound_manager:
            sound_manager.play("player_hurt")
        if particle_manager:
            particle_manager.add_screen_shake(7.0)
            particle_manager.add_floating_text(self.x, self.y - 20, f"-{amount}", COLOR_RED, 20)
        return True

    def add_xp(self, amount, sound_manager=None, particle_manager=None):
        self.xp += amount
        needed_xp = self.level * 100
        if self.xp >= needed_xp:
            self.xp -= needed_xp
            self.level += 1
            self.max_health += 15
            self.health = min(self.max_health, self.health + 30)
            self.coins += 20
            if sound_manager:
                sound_manager.play("heal")
            if particle_manager:
                particle_manager.add_floating_text(
                    self.x, self.y - 35, f"LEVEL UP! (LVL {self.level})", COLOR_CYAN, 26, 70
                )

    def draw(self, screen, sprite_manager):
        if self.invincible_timer > 0 and (self.invincible_timer // 3) % 2 == 0:
            return

        base_sprite = sprite_manager.get_player_sprite(self.current_weapon.id)
        rotated = pygame.transform.rotate(base_sprite, -math.degrees(self.angle))
        screen.blit(rotated, rotated.get_rect(center=(int(self.x), int(self.y))))

class Zombie(Entity):
    def __init__(self, x, y, radius=20, health=40, speed=1.8, damage=8, score=10, coin_min=1, coin_max=3, xp=15, ztype="normal"):
        super().__init__(x, y, radius, health, speed)
        self.damage = damage
        self.score = score
        self.coin_min = coin_min
        self.coin_max = coin_max
        self.xp = xp
        self.ztype = ztype
        self.attack_cooldown = 0
        self.knockback_vx = 0.0
        self.knockback_vy = 0.0
        self.is_boss = (ztype == "boss")
        self.is_tank = (ztype == "tank")

    def apply_knockback(self, angle, force):
        kb = force if not self.is_tank else force * 0.35
        if self.is_boss:
            kb *= 0.12
        self.knockback_vx += math.cos(angle) * kb
        self.knockback_vy += math.sin(angle) * kb

    def update(self, player_x, player_y, other_zombies):
        if not self.alive:
            return

        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1

        dx = player_x - self.x
        dy = player_y - self.y
        dist = math.hypot(dx, dy)
        self.angle = math.atan2(dy, dx)

        move_vx = (dx / dist) * self.speed if dist > 0 else 0
        move_vy = (dy / dist) * self.speed if dist > 0 else 0

        sep_x, sep_y = 0.0, 0.0
        for other in other_zombies:
            if other is not self and other.alive:
                odx = self.x - other.x
                ody = self.y - other.y
                min_dist = self.radius + other.radius
                actual_dist = math.hypot(odx, ody)
                if 0.1 < actual_dist < min_dist:
                    push = (min_dist - actual_dist) / min_dist
                    sep_x += (odx / actual_dist) * push * 2.0
                    sep_y += (ody / actual_dist) * push * 2.0

        self.x += move_vx + sep_x + self.knockback_vx
        self.y += move_vy + sep_y + self.knockback_vy
        self.knockback_vx *= 0.82
        self.knockback_vy *= 0.82

    def check_attack(self, player):
        dist = math.hypot(player.x - self.x, player.y - self.y)
        if dist < (self.radius + player.radius) and self.attack_cooldown <= 0:
            self.attack_cooldown = 35
            player.take_damage(self.damage)
            return True
        return False

    def take_damage(self, amount):
        if self.is_tank:
            amount = max(1, int(amount * 0.85))
        return super().take_damage(amount)

    def draw(self, screen, sprite_manager):
        if not self.alive:
            return
        base_sprite = sprite_manager.get_zombie_sprite(self.ztype, self.radius)
        rotated = pygame.transform.rotate(base_sprite, -math.degrees(self.angle))
        screen.blit(rotated, rotated.get_rect(center=(int(self.x), int(self.y))))

        if self.health < self.max_health and not self.is_boss:
            bar_w = int(self.radius * 1.6)
            bar_h = 4
            bar_x = int(self.x - bar_w / 2)
            bar_y = int(self.y - self.radius - 8)
            pct = max(0.0, min(1.0, self.health / self.max_health))
            pygame.draw.rect(screen, (40, 40, 40), (bar_x, bar_y, bar_w, bar_h))
            pygame.draw.rect(screen, COLOR_RED if pct < 0.3 else COLOR_GREEN, (bar_x, bar_y, int(bar_w * pct), bar_h))

class FastZombie(Zombie):
    def __init__(self, x, y, wave_mult=1.0):
        super().__init__(
            x, y, radius=17,
            health=int(25 * wave_mult),
            speed=3.4 * min(1.5, 1.0 + (wave_mult - 1) * 0.08),
            damage=6, score=20, coin_min=2, coin_max=4, xp=25,
            ztype="fast"
        )

class TankZombie(Zombie):
    def __init__(self, x, y, wave_mult=1.0):
        super().__init__(
            x, y, radius=30,
            health=int(180 * wave_mult),
            speed=1.2,
            damage=18, score=50, coin_min=6, coin_max=12, xp=60,
            ztype="tank"
        )

class BossZombie(Zombie):
    def __init__(self, x, y, wave_mult=1.0):
        super().__init__(
            x, y, radius=48,
            health=int(800 * wave_mult),
            speed=2.2,
            damage=25, score=500, coin_min=40, coin_max=80, xp=350,
            ztype="boss"
        )

# =============================================================================
# 8. USER INTERFACE & MENU SYSTEM
# =============================================================================
class Button:
    def __init__(self, x, y, width, height, text, font, bg_color=COLOR_DARK_GRAY, text_color=COLOR_WHITE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.bg_color = bg_color
        self.text_color = text_color
        self.is_hovered = False

    def update(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        return self.is_hovered

    def draw(self, screen):
        color = (55, 60, 75) if self.is_hovered else self.bg_color
        border_col = COLOR_YELLOW if self.is_hovered else COLOR_GRAY
        pygame.draw.rect(screen, color, self.rect, border_radius=6)
        pygame.draw.rect(screen, border_col, self.rect, 2 if self.is_hovered else 1, border_radius=6)

        txt_surf = self.font.render(self.text, True, COLOR_YELLOW if self.is_hovered else self.text_color)
        screen.blit(txt_surf, txt_surf.get_rect(center=self.rect.center))

class UIManager:
    def __init__(self):
        self.font_tiny = pygame.font.SysFont("Arial", 14)
        self.font_small = pygame.font.SysFont("Arial", 18)
        self.font_medium = pygame.font.SysFont("Arial", 22, bold=True)
        self.font_large = pygame.font.SysFont("Arial", 36, bold=True)
        self.font_title = pygame.font.SysFont("Impact", 54)
        self.smooth_health = 100.0

    def draw_hud(self, screen, player, wave, zombies_left, score, boss_entity=None):
        # 1. Health Bar
        self.smooth_health += (player.health - self.smooth_health) * 0.15
        bx, by, bw, bh = 24, 20, 240, 20
        pygame.draw.rect(screen, (30, 32, 38), (bx - 2, by - 2, bw + 4, bh + 4), border_radius=4)
        pygame.draw.rect(screen, COLOR_ORANGE, (bx, by, int(bw * max(0.0, min(1.0, self.smooth_health / player.max_health))), bh), border_radius=3)
        hp_pct = max(0.0, min(1.0, player.health / player.max_health))
        pygame.draw.rect(screen, COLOR_GREEN if hp_pct > 0.5 else (COLOR_YELLOW if hp_pct > 0.25 else COLOR_RED), (bx, by, int(bw * hp_pct), bh), border_radius=3)
        screen.blit(self.font_tiny.render(f"HP: {int(player.health)} / {player.max_health}", True, COLOR_WHITE), (bx + 8, by + 2))

        # 2. SPRINT STAMINA BAR
        sy = by + bh + 6
        sh = 10
        pygame.draw.rect(screen, (30, 32, 38), (bx - 2, sy - 2, bw + 4, sh + 4), border_radius=3)
        stamina_pct = max(0.0, min(1.0, player.stamina / player.max_stamina))
        stamina_col = COLOR_RED if player.is_exhausted else (COLOR_YELLOW if player.is_sprinting else COLOR_CYAN)
        pygame.draw.rect(screen, stamina_col, (bx, sy, int(bw * stamina_pct), sh), border_radius=2)

        stamina_label = "EXHAUSTED" if player.is_exhausted else ("SPRINTING [SHIFT]" if player.is_sprinting else "STAMINA [HOLD SHIFT]")
        screen.blit(self.font_tiny.render(stamina_label, True, stamina_col), (bx + bw + 10, sy - 3))

        # 3. XP Progress Bar
        xy = sy + 18
        needed_xp = player.level * 100
        xp_pct = max(0.0, min(1.0, player.xp / needed_xp))
        pygame.draw.rect(screen, (30, 32, 38), (bx, xy, bw, 8), border_radius=3)
        pygame.draw.rect(screen, COLOR_PURPLE, (bx, xy, int(bw * xp_pct), 8), border_radius=3)
        screen.blit(self.font_tiny.render(f"LEVEL {player.level} ({player.xp}/{needed_xp} XP)", True, (215, 170, 245)), (bx, xy + 11))

        # 4. Wave & Zombie Counter
        wave_panel = pygame.Rect(SCREEN_WIDTH // 2 - 110, 14, 220, 48)
        pygame.draw.rect(screen, (24, 26, 32, 200), wave_panel, border_radius=6)
        pygame.draw.rect(screen, (60, 65, 75), wave_panel, 1, border_radius=6)
        wave_txt = self.font_medium.render(f"WAVE {wave}", True, COLOR_YELLOW)
        screen.blit(wave_txt, wave_txt.get_rect(center=(SCREEN_WIDTH // 2, 28)))
        zomb_txt = self.font_tiny.render(f"Zombies Remaining: {zombies_left}", True, COLOR_LIGHT_GRAY)
        screen.blit(zomb_txt, zomb_txt.get_rect(center=(SCREEN_WIDTH // 2, 48)))

        # 5. Score & Funds
        screen.blit(self.font_medium.render(f"${player.coins}", True, COLOR_GOLD), (SCREEN_WIDTH - 150, 20))
        screen.blit(self.font_small.render(f"SCORE: {score}", True, COLOR_WHITE), (SCREEN_WIDTH - 150, 46))
        screen.blit(self.font_tiny.render("[B] Open Shop", True, COLOR_YELLOW), (SCREEN_WIDTH - 150, 72))

        # 6. Active Weapon Display Card
        w = player.current_weapon
        cw, ch = 220, 64
        cx, cy = SCREEN_WIDTH - cw - 24, SCREEN_HEIGHT - ch - 20
        pygame.draw.rect(screen, (24, 26, 32), (cx, cy, cw, ch), border_radius=6)
        pygame.draw.rect(screen, w.color, (cx, cy, cw, ch), 2, border_radius=6)
        screen.blit(self.font_small.render(w.name, True, COLOR_WHITE), (cx + 12, cy + 8))

        if w.is_reloading:
            reload_pct = int((1.0 - w.reload_timer / w.reload_time) * 100)
            ammo_str = f"RELOADING... {reload_pct}%"
            ammo_col = COLOR_YELLOW
        elif w.ammo_capacity == -1:
            ammo_str = "AMMO: ∞"
            ammo_col = COLOR_GREEN
        else:
            ammo_str = f"AMMO: {w.current_ammo} / {w.ammo_capacity}"
            ammo_col = COLOR_RED if w.current_ammo < w.ammo_capacity * 0.25 else COLOR_WHITE
        screen.blit(self.font_medium.render(ammo_str, True, ammo_col), (cx + 12, cy + 32))

        # 7. Quick Weapon Selection Bar (1-5)
        for idx, wid in enumerate(player.inventory.order):
            wobj = player.inventory.weapons[wid]
            rx = 24 + idx * 48
            rect = pygame.Rect(rx, SCREEN_HEIGHT - 46, 40, 40)
            is_active = (idx == player.inventory.active_index)
            pygame.draw.rect(screen, (50, 55, 65) if is_active else (28, 30, 36), rect, border_radius=4)
            pygame.draw.rect(screen, wobj.color if is_active else (80, 85, 95), rect, 2 if is_active else 1, border_radius=4)
            screen.blit(self.font_tiny.render(str(idx + 1), True, COLOR_WHITE if wobj.unlocked else COLOR_GRAY), (rx + 4, SCREEN_HEIGHT - 44))
            screen.blit(self.font_tiny.render(wid[:3].upper(), True, wobj.color if wobj.unlocked else COLOR_GRAY), (rx + 8, SCREEN_HEIGHT - 28))

        # 8. Boss Health Bar (Wave 5+)
        if boss_entity and boss_entity.alive:
            boss_w, boss_h = 600, 24
            boss_x = SCREEN_WIDTH // 2 - boss_w // 2
            pygame.draw.rect(screen, (30, 20, 20), (boss_x - 2, 68, boss_w + 4, boss_h + 4), border_radius=4)
            pct = max(0.0, min(1.0, boss_entity.health / boss_entity.max_health))
            pygame.draw.rect(screen, COLOR_RED, (boss_x, 70, int(boss_w * pct), boss_h), border_radius=3)
            boss_lbl = self.font_small.render("GOLIATH OVERLORD", True, COLOR_WHITE)
            screen.blit(boss_lbl, boss_lbl.get_rect(center=(SCREEN_WIDTH // 2, 82)))

# =============================================================================
# 9. MASTER GAME ENGINE (STATE MACHINE)
# =============================================================================
class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(GAME_TITLE)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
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
        self.active_boss = None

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
        self.drops = DropManager()
        self.particles = ParticleManager()
        self.active_boss = None
        self.wave = 1
        self.score = 0
        self.kills = 0
        self.start_wave(self.wave)
        self.state = "PLAYING"

    # =========================================================================
    # DEVELOPER / CHEAT FUNCTION: DIRECT JUMP TO BOSS LEVEL (CTRL+SHIFT+ENTER)
    # =========================================================================
    def jump_to_boss_level(self):
        """
        Instantly jumps the game to the Goliath Boss Level (Wave 5).
        Triggered anywhere by pressing: CTRL + SHIFT + ENTER.
        Unlocks weapons and restores player health for the encounter.
        """
        if self.player is None:
            self.player = Player()

        self.wave = 5
        self.zombies.clear()
        self.spawn_queue.clear()
        self.bullets.clear()
        self.drops.drops.clear()
        self.active_boss = None

        # Restore health, stamina, and arm the player for the boss fight
        self.player.health = self.player.max_health
        self.player.stamina = self.player.max_stamina
        self.player.is_exhausted = False
        for weapon in self.player.inventory.weapons.values():
            weapon.unlocked = True
            if weapon.ammo_capacity > 0:
                weapon.current_ammo = weapon.ammo_capacity

        self.start_wave(5)
        self.state = "PLAYING"

        self.particles.add_floating_text(
            SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50,
            "CHEAT ACTIVATED: JUMPED TO BOSS BATTLE!", COLOR_GOLD, 30, 120
        )
        self.sound.play("explosion")
        print("[DEV CHEAT] Directly jumped to Boss Level (Wave 5)!")

    def start_wave(self, wave_num):
        self.spawn_queue.clear()
        self.sound.play("wave_start")
        wave_multiplier = 1.0 + (wave_num - 1) * 0.12
        enemy_count = 6 + wave_num * 4

        if wave_num % 5 == 0:
            boss = BossZombie(SCREEN_WIDTH // 2, -60, wave_multiplier * 1.2)
            self.spawn_queue.append(boss)
            self.particles.add_floating_text(
                SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, f"BOSS INCOMING: WAVE {wave_num}!", COLOR_RED, 36, 120
            )
            enemy_count = 6 + wave_num * 2

        for _ in range(enemy_count):
            roll = random.random()
            side = random.randint(1, 4)
            if side == 1:   x, y = random.randint(0, SCREEN_WIDTH), -50
            elif side == 2: x, y = random.randint(0, SCREEN_WIDTH), SCREEN_HEIGHT + 50
            elif side == 3: x, y = -50, random.randint(0, SCREEN_HEIGHT)
            else:           x, y = SCREEN_WIDTH + 50, random.randint(0, SCREEN_HEIGHT)

            if wave_num >= 4 and roll < 0.35:
                zombie = TankZombie(x, y, wave_multiplier)
            elif wave_num >= 2 and roll < 0.60:
                zombie = FastZombie(x, y, wave_multiplier)
            else:
                zombie = Zombie(x, y, health=int(40 * wave_multiplier), speed=1.8, damage=8)

            self.spawn_queue.append(zombie)

    def handle_events(self):
        self.mouse_just_pressed = False
        scroll_delta = 0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.mouse_held = True
                    self.mouse_just_pressed = True
                elif event.button == 4: scroll_delta = 1
                elif event.button == 5: scroll_delta = -1
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    self.mouse_held = False
            elif event.type == pygame.KEYDOWN:
                # -------------------------------------------------------------
                # SHORTCUT CHECK: CTRL + SHIFT + ENTER -> JUMP TO BOSS
                # -------------------------------------------------------------
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    mods = pygame.key.get_mods()
                    if (mods & pygame.KMOD_CTRL) and (mods & pygame.KMOD_SHIFT):
                        self.jump_to_boss_level()
                        return

                if self.state == "PLAYING":
                    if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5]:
                        self.player.inventory.switch_to(event.key - pygame.K_1, self.sound)
                    elif event.key == pygame.K_b:
                        self.state = "SHOP"
                        self.sound.play("click")
                    elif event.key in (pygame.K_ESCAPE, pygame.K_p):
                        self.state = "PAUSED"
                        self.sound.play("click")
                elif self.state in ("SHOP", "PAUSED"):
                    if event.key in (pygame.K_b, pygame.K_ESCAPE, pygame.K_p):
                        self.state = "PLAYING"
                        self.sound.play("click")

        if self.state == "PLAYING" and scroll_delta != 0:
            if scroll_delta > 0: self.player.inventory.prev_weapon(self.sound)
            else:                self.player.inventory.next_weapon(self.sound)

    def update_gameplay(self):
        mouse_x, mouse_y = pygame.mouse.get_pos()
        keys = pygame.key.get_pressed()

        # 1. Aim and Movement with Shift Sprinting
        self.player.aim_at(mouse_x, mouse_y)
        self.player.move(keys)

        # 2. Firearm Shooting
        can_auto_fire = (self.player.current_weapon.id == "smg")
        if (can_auto_fire and self.mouse_held) or self.mouse_just_pressed:
            new_bullets = self.player.shoot(mouse_x, mouse_y, self.sound, self.particles)
            self.bullets.extend(new_bullets)

        # 3. Bullets Physics
        for bullet in self.bullets:
            bullet.update()
        self.bullets = [b for b in self.bullets if b.alive]

        # 4. Spawner Queue
        if self.spawn_queue:
            self.spawn_timer += 1
            if self.spawn_timer >= 38:
                self.spawn_timer = 0
                z = self.spawn_queue.pop(0)
                if z.is_boss:
                    self.active_boss = z
                self.zombies.append(z)

        # 5. Zombie AI & Attack
        for z in self.zombies:
            z.update(self.player.x, self.player.y, self.zombies)
            z.check_attack(self.player)

        # 6. Bullet - Zombie Collisions
        for bullet in self.bullets:
            if not bullet.alive:
                continue

            for z in self.zombies:
                if not z.alive or id(z) in bullet.hit_zombies:
                    continue

                dist = math.hypot(bullet.x - z.x, bullet.y - z.y)
                if dist < (z.radius + bullet.radius):
                    bullet.hit_zombies.add(id(z))
                    bullet.hits_left -= 1
                    self.particles.add_blood_splatter(z.x, z.y, bullet.angle, count=6)

                    dmg = bullet.damage
                    z.apply_knockback(bullet.angle, 6.0)

                    is_crit = (random.random() < 0.15)
                    if is_crit:
                        dmg = int(dmg * 1.5)
                        self.particles.add_floating_text(z.x, z.y - 10, f"{dmg} CRIT!", COLOR_RED, 22)
                    else:
                        self.particles.add_floating_text(z.x, z.y - 10, str(dmg), COLOR_YELLOW, 18)

                    z.take_damage(dmg)
                    self.sound.play("zombie_hit", 0.7)

                    if bullet.explosive:
                        self.sound.play("explosion")
                        self.particles.add_explosion(bullet.x, bullet.y, bullet.blast_radius)
                        for oz in self.zombies:
                            if oz.alive:
                                d = math.hypot(bullet.x - oz.x, bullet.y - oz.y)
                                if d < bullet.blast_radius:
                                    falloff = 1.0 - (d / bullet.blast_radius)
                                    oz.take_damage(int(bullet.damage * falloff))
                        bullet.alive = False
                        break

                    if bullet.hits_left <= 0:
                        bullet.alive = False
                        break

        # 7. Slayed Zombie Rewards
        for z in self.zombies:
            if not z.alive:
                self.kills += 1
                self.score += z.score
                self.sound.play("zombie_die")
                self.player.add_xp(z.xp, self.sound, self.particles)
                self.drops.spawn_from_zombie(z)
                self.particles.add_blood_splatter(z.x, z.y, count=14)
        self.zombies = [z for z in self.zombies if z.alive]

        # 8. Drops Collection
        self.drops.update(self.player.x, self.player.y)
        self.drops.check_collection(self.player, self.sound, self.particles)

        # 9. Wave Progression Check
        if len(self.zombies) == 0 and len(self.spawn_queue) == 0:
            self.wave += 1
            reward = 15 + self.wave * 5
            self.player.coins += reward
            self.particles.add_floating_text(
                SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, f"WAVE {self.wave} INCOMING! +${reward}", COLOR_YELLOW, 32, 90
            )
            self.start_wave(self.wave)

        self.particles.update()

        # 10. Check Game Over
        if self.player.health <= 0:
            self.sound.play("player_hurt")
            self.state = "GAMEOVER"
            if self.score > self.high_score:
                self.high_score = self.score

    def draw_gameplay(self):
        shake_x, shake_y = self.particles.get_shake_offset()
        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

        surf.blit(self.sprites.get_background(), (0, 0))
        self.particles.draw_floor(surf)

        for d in self.drops.drops:
            d.draw(surf, self.sprites)

        for z in self.zombies:
            z.draw(surf, self.sprites)

        for b in self.bullets:
            b.draw(surf)

        self.player.draw(surf, self.sprites)
        self.particles.draw_effects(surf)

        self.screen.blit(surf, (shake_x, shake_y))

        zombies_left = len(self.zombies) + len(self.spawn_queue)
        self.ui.draw_hud(self.screen, self.player, self.wave, zombies_left, self.score, self.active_boss)

    def run(self):
        pygame.mouse.set_visible(False)

        while self.running:
            self.clock.tick(TARGET_FPS)
            mouse_pos = pygame.mouse.get_pos()
            self.handle_events()

            if self.state == "PLAYING":
                self.update_gameplay()
                self.draw_gameplay()

            elif self.state == "SHOP":
                self.draw_gameplay()
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                overlay.fill((10, 12, 16, 220))
                self.screen.blit(overlay, (0, 0))

                shop_rect = pygame.Rect(120, 100, 784, 560)
                pygame.draw.rect(self.screen, (26, 28, 34), shop_rect, border_radius=10)
                pygame.draw.rect(self.screen, COLOR_GOLD, shop_rect, 2, border_radius=10)

                title = self.ui.font_large.render("ARMORY & SURVIVOR SHOP", True, COLOR_GOLD)
                self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 140)))
                self.screen.blit(self.ui.font_medium.render(f"Funds Available: ${self.player.coins}", True, COLOR_YELLOW), (160, 175))

                buttons = []
                wy = 220
                for wid in ["shotgun", "smg", "sniper", "rpg"]:
                    w = self.player.inventory.weapons[wid]
                    lbl = f"{w.name} [OWNED]" if w.unlocked else f"{w.name} (${w.unlock_cost})"
                    btn = Button(
                        160, wy, 340, 42, lbl, self.ui.font_small,
                        bg_color=(40, 70, 45) if w.unlocked else ((50, 55, 65) if self.player.coins >= w.unlock_cost else (35, 35, 40))
                    )
                    btn.update(mouse_pos)
                    btn.draw(self.screen)
                    buttons.append(("weapon", wid, btn))
                    wy += 70

                uy = 220
                for uid, cfg in SHOP_UPGRADES.items():
                    lvl = self.player.upgrades[uid]
                    cost = int(cfg["base_cost"] * (cfg["cost_multiplier"] ** lvl))
                    is_max = (lvl >= cfg["max_level"])
                    lbl = f"{cfg['name']} [MAX]" if is_max else f"{cfg['name']} (${cost})"
                    btn = Button(
                        520, uy, 340, 42, lbl, self.ui.font_tiny,
                        bg_color=(40, 70, 45) if is_max else ((50, 55, 65) if self.player.coins >= cost else (35, 35, 40))
                    )
                    btn.update(mouse_pos)
                    btn.draw(self.screen)
                    buttons.append(("upgrade", uid, btn))
                    uy += 70

                close_btn = Button(SCREEN_WIDTH // 2 - 100, 600, 200, 40, "Resume [B / ESC]", self.ui.font_small)
                close_btn.update(mouse_pos)
                close_btn.draw(self.screen)
                buttons.append(("close", "", close_btn))

                if self.mouse_just_pressed:
                    for btype, bid, btn in buttons:
                        if btn.is_hovered:
                            if btype == "weapon":
                                weapon = self.player.inventory.weapons[bid]
                                if not weapon.unlocked and self.player.coins >= weapon.unlock_cost:
                                    self.player.coins -= weapon.unlock_cost
                                    weapon.unlocked = True
                                    self.player.inventory.switch_to(self.player.inventory.order.index(bid), self.sound)
                                    self.sound.play("coin")
                            elif btype == "upgrade":
                                cfg = SHOP_UPGRADES[bid]
                                lvl = self.player.upgrades[bid]
                                cost = int(cfg["base_cost"] * (cfg["cost_multiplier"] ** lvl))
                                if lvl < cfg["max_level"] and self.player.coins >= cost:
                                    self.player.coins -= cost
                                    self.player.upgrades[bid] += 1
                                    self.sound.play("coin")
                                    if bid == "health":
                                        self.player.max_health += 25
                                        self.player.health += 25
                                    elif bid == "speed":
                                        self.player.speed += 0.4
                                    elif bid == "damage":
                                        for w in self.player.inventory.weapons.values():
                                            w.damage_multiplier += 0.15
                            elif btype == "close":
                                self.state = "PLAYING"
                                self.sound.play("click")

            elif self.state == "PAUSED":
                self.draw_gameplay()
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                overlay.fill((10, 12, 16, 200))
                self.screen.blit(overlay, (0, 0))

                title = self.ui.font_large.render("GAME PAUSED", True, COLOR_WHITE)
                self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 240)))

                btn_resume = Button(SCREEN_WIDTH // 2 - 120, 310, 240, 44, "RESUME", self.ui.font_small)
                btn_mute = Button(SCREEN_WIDTH // 2 - 120, 370, 240, 44, f"AUDIO: {'MUTED' if self.sound.muted else 'ON'}", self.ui.font_small)
                btn_restart = Button(SCREEN_WIDTH // 2 - 120, 430, 240, 44, "RESTART", self.ui.font_small)
                btn_menu = Button(SCREEN_WIDTH // 2 - 120, 490, 240, 44, "MAIN MENU", self.ui.font_small)

                for b in [btn_resume, btn_mute, btn_restart, btn_menu]:
                    b.update(mouse_pos)
                    b.draw(self.screen)

                if self.mouse_just_pressed:
                    if btn_resume.is_hovered:
                        self.state = "PLAYING"
                        self.sound.play("click")
                    elif btn_mute.is_hovered:
                        self.sound.toggle_mute()
                    elif btn_restart.is_hovered:
                        self.reset_game()
                    elif btn_menu.is_hovered:
                        self.state = "MENU"
                        self.sound.play("click")

            elif self.state == "MENU":
                self.screen.blit(self.sprites.get_background(), (0, 0))
                t1 = self.ui.font_title.render("ZOMBIE SURVIVAL", True, COLOR_RED)
                t2 = self.ui.font_medium.render("CS201 COURSEWORK PROJECT", True, COLOR_YELLOW)
                hs = self.ui.font_small.render(f"High Score: {self.high_score}", True, COLOR_GOLD)

                self.screen.blit(t1, t1.get_rect(center=(SCREEN_WIDTH // 2, 210)))
                self.screen.blit(t2, t2.get_rect(center=(SCREEN_WIDTH // 2, 265)))
                self.screen.blit(hs, hs.get_rect(center=(SCREEN_WIDTH // 2, 305)))

                btn_start = Button(SCREEN_WIDTH // 2 - 140, 360, 280, 48, "START GAME", self.ui.font_medium, bg_color=(40, 80, 50))
                btn_controls = Button(SCREEN_WIDTH // 2 - 140, 425, 280, 44, "CONTROLS GUIDE", self.ui.font_small)
                btn_quit = Button(SCREEN_WIDTH // 2 - 140, 485, 280, 44, "QUIT", self.ui.font_small)

                for b in [btn_start, btn_controls, btn_quit]:
                    b.update(mouse_pos)
                    b.draw(self.screen)

                if self.mouse_just_pressed:
                    if btn_start.is_hovered:
                        self.reset_game()
                        self.sound.play("click")
                    elif btn_controls.is_hovered:
                        self.state = "CONTROLS"
                        self.sound.play("click")
                    elif btn_quit.is_hovered:
                        self.running = False

            elif self.state == "CONTROLS":
                self.screen.blit(self.sprites.get_background(), (0, 0))
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                overlay.fill((15, 17, 22, 235))
                self.screen.blit(overlay, (0, 0))

                title = self.ui.font_large.render("SURVIVOR CONTROLS & MANUAL", True, COLOR_YELLOW)
                self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 100)))

                controls = [
                    ("W, A, S, D / Arrow Keys", "Move Survivor"),
                    ("Hold SHIFT Key", "Sprint (Consumes Cyan Stamina Bar)"),
                    ("Mouse Cursor", "360° Weapon Aiming"),
                    ("Left Click / Hold", "Shoot Active Weapon"),
                    ("1, 2, 3, 4, 5 / Scroll Wheel", "Switch Firearms (Pistol, Shotgun, SMG, Sniper, RPG)"),
                    ("B Key", "Open Armory & Upgrade Shop"),
                    ("CTRL + SHIFT + ENTER", "DEV CHEAT: Directly Jump to Boss Level"),
                    ("ESC / P Key", "Pause Game"),
                ]

                y = 160
                for key_txt, desc_txt in controls:
                    k_surf = self.ui.font_medium.render(key_txt, True, COLOR_CYAN)
                    d_surf = self.ui.font_small.render(desc_txt, True, COLOR_WHITE)
                    self.screen.blit(k_surf, (SCREEN_WIDTH // 2 - 340, y))
                    self.screen.blit(d_surf, (SCREEN_WIDTH // 2 + 30, y + 2))
                    pygame.draw.line(self.screen, (45, 50, 60), (SCREEN_WIDTH // 2 - 340, y + 32), (SCREEN_WIDTH // 2 + 340, y + 32), 1)
                    y += 44

                back_btn = Button(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 110, 200, 45, "BACK TO MENU", self.ui.font_small)
                back_btn.update(mouse_pos)
                back_btn.draw(self.screen)

                if self.mouse_just_pressed and back_btn.is_hovered:
                    self.state = "MENU"
                    self.sound.play("click")

            elif self.state == "GAMEOVER":
                self.draw_gameplay()
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                overlay.fill((20, 10, 12, 230))
                self.screen.blit(overlay, (0, 0))

                title = self.ui.font_large.render("YOU WERE OVERWHELMED", True, COLOR_RED)
                self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 230)))

                stat_line = self.ui.font_medium.render(f"Wave: {self.wave}  |  Score: {self.score}  |  Kills: {self.kills}", True, COLOR_WHITE)
                self.screen.blit(stat_line, stat_line.get_rect(center=(SCREEN_WIDTH // 2, 290)))

                btn_replay = Button(SCREEN_WIDTH // 2 - 110, 360, 220, 46, "PLAY AGAIN", self.ui.font_medium, bg_color=(40, 80, 50))
                btn_menu = Button(SCREEN_WIDTH // 2 - 110, 420, 220, 44, "MAIN MENU", self.ui.font_small)

                btn_replay.update(mouse_pos); btn_replay.draw(self.screen)
                btn_menu.update(mouse_pos); btn_menu.draw(self.screen)

                if self.mouse_just_pressed:
                    if btn_replay.is_hovered: self.reset_game()
                    elif btn_menu.is_hovered: self.state = "MENU"

            # Custom crosshair rendered at mouse position
            crosshair = self.sprites.get_crosshair()
            self.screen.blit(crosshair, crosshair.get_rect(center=mouse_pos))

            pygame.display.flip()

        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()