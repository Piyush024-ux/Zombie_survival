import pygame
import math

class Bullet:

    def __init__(self, x, y, target_x, target_y):

        self.x = x
        self.y = y

        angle = math.atan2(
            target_y - y,
            target_x - x
        )

        self.dx = math.cos(angle) * 10
        self.dy = math.sin(angle) * 10

        self.radius = 5

    def move(self):

        self.x += self.dx
        self.y += self.dy

    def draw(self, screen):

        pygame.draw.circle(
            screen,
            (255, 255, 0),
            (int(self.x), int(self.y)),
            self.radius
        )