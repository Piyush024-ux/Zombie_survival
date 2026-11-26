import pygame
import math

class Zombie:

    def __init__(self, x, y, speed=2):

        self.x = x
        self.y = y

        self.speed = speed

        self.size = 40

        self.health = 3

        self.is_boss = False
        self.is_fast = False
        self.is_tank = False

    def move(self, player_x, player_y):

        angle = math.atan2(
            player_y - self.y,
            player_x - self.x
        )

        self.x += math.cos(angle) * self.speed
        self.y += math.sin(angle) * self.speed

    def draw(self, screen):

        color = (0, 255, 0)

        if self.is_fast:
            color = (255, 255, 0)

        if self.is_tank:
            color = (128, 0, 255)

        if self.is_boss:
            color = (255, 0, 0)

        pygame.draw.rect(
            screen,
            color,
            (self.x, self.y, self.size, self.size)
        )

        if not self.is_boss:
            pygame.draw.rect(
                screen,
                (100, 100, 100),
                (self.x, self.y - 10, self.size, 5)
            )

            pygame.draw.rect(
                screen,
                (0, 255, 0),
                (
                    self.x,
                    self.y - 10,
                    int(self.size * self.health / 3),
                    5
                )
            )

