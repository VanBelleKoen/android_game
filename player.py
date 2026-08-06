from circleshape import CircleShape
from constants import PLAYER_RADIUS, PLAYER_SPEED, PLAYER_TURN_SPEED, PLAYER_SHOT_SPEED, PLAYER_SHOOT_COOLDOWN_SECONDS
import pygame

class Player(CircleShape, pygame.sprite.Sprite):
  def __init__(self, x, y, PLAYER_RADIUS=PLAYER_RADIUS):
       super().__init__(x, y, PLAYER_RADIUS)
       self.rotation = 0
       self.cooldown = 0

  def triangle(self):
      forward = pygame.Vector2(0, 1).rotate(self.rotation)
      right = pygame.Vector2(1, 0).rotate(self.rotation)

      nose = self.position + forward * self.radius
      left_nose = self.position + forward * (self.radius * 0.25) - right * (self.radius * 0.45)
      left_tail = self.position - forward * (self.radius * 0.9) - right * (self.radius * 0.2)
      rear = self.position - forward * (self.radius * 1.05)
      right_tail = self.position - forward * (self.radius * 0.9) + right * (self.radius * 0.2)
      right_nose = self.position + forward * (self.radius * 0.25) + right * (self.radius * 0.45)

      return [nose, right_nose, right_tail, rear, left_tail, left_nose]
  
  def draw(self, screen):
      pygame.draw.polygon(screen, "white", self.triangle(), 2)

  def rotate(self, dt):
      self.rotation += PLAYER_TURN_SPEED * dt

  def update(self, dt):
      keys = pygame.key.get_pressed()
      self.cooldown -= dt

      if keys[pygame.K_a]:
          self.rotate(-dt)
      if keys[pygame.K_d]:
          self.rotate(dt)
      if keys[pygame.K_w]:
          self.move(dt)
      if keys[pygame.K_s]:
          self.move(-dt)
      if keys[pygame.K_SPACE]:
          if self.cooldown <= 0:
              self.shoot()
              self.cooldown = PLAYER_SHOOT_COOLDOWN_SECONDS

  def move(self, dt):
      unit_vector = pygame.Vector2(0, 1)
      rotated_vector = unit_vector.rotate(self.rotation)
      rotated_with_speed_vector = rotated_vector * PLAYER_SPEED * dt
      self.position += rotated_with_speed_vector

  def shoot(self):
      from shot import Shot
      shot = Shot(self.position.x, self.position.y)
      direction = pygame.Vector2(0, 1).rotate(self.rotation)
      shot.velocity = direction * PLAYER_SHOT_SPEED
      return shot