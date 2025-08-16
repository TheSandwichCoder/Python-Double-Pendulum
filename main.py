import pygame
import math

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("My Pygame Game")

# Game loop variables
running = True
clock = pygame.time.Clock()
FPS = 60

dt = 0.01

class Vec2():
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):
        return Vec2(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other):
        return Vec2(self.x - other.x, self.y - other.y)

    def __mul__(self, other):
        return Vec2(self.x * other, self.y * other)
    
    def __truediv__(self, other):
        return Vec2(self.x / other, self.y / other)
    
    def copy(self):
        return Vec2(self.x, self.y)

    def __str__(self):
        return f"({self.x}, {self.y})"
    
    def get_length(self):
        return math.sqrt(self.x * self.x + self.y * self.y)

    def normalise(self):
        return self / self.get_length()
    
    def get_tuple(self):
        return (self.x, self.y)

    def dot(self, other):
        return self.x * other.x + self.y * other.y

SCREEN_CENTER = Vec2(SCREEN_WIDTH, SCREEN_HEIGHT) / 2
GRAVITY = Vec2(0, 10)

class PenPt():
    def __init__(self, pos):
        self.pos = pos
        self.acc = Vec2(0, 0)
        self.prev_pos = pos.copy()

    def draw(self):
        pygame.draw.circle(screen, (255, 255, 255), self.pos.get_tuple(), 3)

    def integrate(self):
        temp = self.pos.copy()

        self.pos = self.pos * 2 - self.prev_pos + self.acc * dt * dt
        self.prev_pos = temp
        self.acc = 0

class Pendulum():
    def __init__(self, points, length):
        self.n_points = points
        self.points = [PenPt(SCREEN_CENTER + Vec2(10, -length) * i) for i in range(points)]
        self.length = length

    def update_gravity(self):
        for point in self.points:
            point.acc = GRAVITY

    def update_constraints(self):
        self.points[0].pos = SCREEN_CENTER.copy()

        for i in range(1, self.n_points):
            delta = self.points[i].pos - self.points[i - 1].pos
            d = delta.get_length()
            if d == 0:
                continue  # avoid division by zero
            error = d - self.length
            correction = delta.normalise() * (error * 0.5)

            # apply correction: don't move the first (fixed) point
            if i - 1 == 0:
                self.points[i].pos -= correction * 2
            else:
                self.points[i].pos -= correction
                self.points[i - 1].pos += correction

        self.points[0].acc = Vec2(0, 0)


    def integrate(self):
        for point in self.points:
            point.integrate()

    def update(self):
        self.update_gravity()


        self.integrate()

        for i in range(10):
            self.update_constraints()
    def draw(self):
        for i in range(1, self.n_points):
            pygame.draw.line(screen, (200, 200, 200), self.points[i].pos.get_tuple(), self.points[i-1].pos.get_tuple())

        for point in self.points:
            point.draw()

class DotBuffer():
    def __init__(self):

        self.n_dots = 300
        self.dots = [Vec2(0, 0) for i in range(self.n_dots)]

    def update(self, new_pos):
        for i in range(1, self.n_dots):
            self.dots[self.n_dots - i] = self.dots[self.n_dots - 1 - i].copy()

        self.dots[0] = new_pos

    def draw(self):
        for i in range(self.n_dots - 1, -1, -1):
            gradient = (self.n_dots - 1 - i) / (self.n_dots - 1)

            pygame.draw.circle(screen, (100, 100, 255 * gradient), self.dots[i].get_tuple(), 2)



        
pen = Pendulum(40, 10)
dts = DotBuffer()

# Game loop
while running:
    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    

    if pygame.mouse.get_pressed()[0]:
        mouse_pos = pygame.mouse.get_pos()

        pen.points[pen.n_points - 1].pos = Vec2(mouse_pos[0], mouse_pos[1])

    # Game logic (update game state, move objects, etc.)
    pen.update()

    dts.update(pen.points[pen.n_points - 1].pos.copy())

    # Drawing
    screen.fill((0, 0, 0))  # Fill background with black
    # Draw game elements here
    # ...

    pen.draw()

    dts.draw()
    # Update display
    pygame.display.flip()

    # Cap the frame rate
    clock.tick(FPS)

# Quit Pygame
pygame.quit()