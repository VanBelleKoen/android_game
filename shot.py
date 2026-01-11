from circleshape import CircleShape
import pygame
from constants import SHOT_RADIUS

class Shot(CircleShape, pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__(x, y, SHOT_RADIUS)
    
    def draw(self, screen):
        pygame.draw.circle(screen, "yellow", self.position, self.radius)
        
    def update(self, dt):
        self.position += self.velocity * dt