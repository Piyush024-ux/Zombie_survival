import pygame
from settings import *

class Player:

    def __init__(self):
        self.rect = pygame.Rect(
            WIDTH // 2,
            HEIGHT // 2,
            50,
            50
        )

        self.speed = PLAYER_SPEED
        self.max_health = 100
        self.health = 100

    def move(self, keys):


        speed = self.speed
        if keys[pygame.K_LSHIFT]:
            speed = self.speed * 2

        if keys[pygame.K_w]:
            self.rect.y -= speed

        if keys[pygame.K_s]:
            self.rect.y += speed

        if keys[pygame.K_a]:
            self.rect.x -= speed

        if keys[pygame.K_d]:
            self.rect.x += speed
            if self.rect.left < 0:
                self.rect.left = 0

            if self.rect.right > WIDTH:
                self.rect.right = WIDTH

            if self.rect.top < 0:
                self.rect.top = 0

            if self.rect.bottom > HEIGHT:
                self.rect.bottom = HEIGHT

    def draw(self, screen):

        pygame.draw.rect(
            screen,
            BLUE,
            self.rect
        )