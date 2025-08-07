import pygame
import random

pygame.init()
WIDTH, HEIGHT = 800, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Improved 4-Way Traffic Simulation")

# Colors
BLACK = (20, 20, 20)
WHITE = (255, 255, 255)
RED = (200, 50, 50)
GREEN = (50, 200, 50)
GRAY = (120, 120, 120)
YELLOW = (200, 200, 50)

# Constants
CAR_SIZE = 20
CAR_SPACING = 35
SIGNAL_DURATION = 200
clock = pygame.time.Clock()

# Signal control
frame_count = 0
directions = ["N", "E", "S", "W"]
green_index = 0

# Car class with spacing
class Car:
    def __init__(self, direction, position_offset):
        self.direction = direction
        self.speed = 2
        self.size = CAR_SIZE
        self.offset = position_offset
        self.color = (random.randint(100, 255), random.randint(100, 255), 100)

        if direction == "N":
            self.x = 385
            self.y = -position_offset
        elif direction == "S":
            self.x = 415
            self.y = HEIGHT + position_offset
        elif direction == "E":
            self.x = WIDTH + position_offset
            self.y = 385
        elif direction == "W":
            self.x = -position_offset
            self.y = 415

    def move(self, is_green, index):
        stop_line = 350 - index * CAR_SPACING
        if self.direction == "N":
            if self.y + self.size < 350 or (is_green and index == 0):
                self.y += self.speed
        elif self.direction == "S":
            if self.y > 450 or (is_green and index == 0):
                self.y -= self.speed
        elif self.direction == "E":
            if self.x > 450 or (is_green and index == 0):
                self.x -= self.speed
        elif self.direction == "W":
            if self.x + self.size < 350 or (is_green and index == 0):
                self.x += self.speed

    def draw(self):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.size, self.size))

# Initialize car queues
cars = {d: [] for d in directions}

def draw_roads():
    screen.fill(BLACK)
    pygame.draw.rect(screen, GRAY, (300, 0, 200, HEIGHT))    # Vertical
    pygame.draw.rect(screen, GRAY, (0, 300, WIDTH, 200))     # Horizontal
    pygame.draw.rect(screen, BLACK, (350, 350, 100, 100))    # Center

def draw_signals():
    for i, d in enumerate(directions):
        color = GREEN if i == green_index else RED
        if d == "N":
            pygame.draw.rect(screen, color, (370, 280, 20, 20))
        elif d == "S":
            pygame.draw.rect(screen, color, (410, 500, 20, 20))
        elif d == "E":
            pygame.draw.rect(screen, color, (500, 370, 20, 20))
        elif d == "W":
            pygame.draw.rect(screen, color, (280, 410, 20, 20))

def spawn_cars():
    for d in directions:
        if len(cars[d]) < 5 and random.randint(0, 60) == 1:
            cars[d].append(Car(d, len(cars[d]) * CAR_SPACING + 50))

def update_cars():
    green_dir = directions[green_index]
    for d in directions:
        for i, car in enumerate(cars[d]):
            car.move(d == green_dir, i)
            car.draw()
        # Remove cars that passed completely
        cars[d] = [c for c in cars[d] if -50 < c.x < WIDTH + 50 and -50 < c.y < HEIGHT + 50]

# Main loop
running = True
while running:
    draw_roads()
    draw_signals()
    spawn_cars()
    update_cars()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    pygame.display.update()
    clock.tick(60)
    frame_count += 1

    if frame_count % SIGNAL_DURATION == 0:
        green_index = (green_index + 1) % 4

pygame.quit()
