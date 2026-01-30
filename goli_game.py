import pygame
import math
import random
import time

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("GOLI – Street Style")

clock = pygame.time.Clock()
FONT = pygame.font.SysFont(None, 32)

BG = (240, 220, 180)
CIRCLE_COLOR = (120, 80, 40)
SHOOTER_COLOR = (0, 0, 0)
GOLI_COLOR = (200, 50, 50)

CENTER = (WIDTH // 2, HEIGHT // 2)
CIRCLE_RADIUS = 180
FRICTION = 0.985
MAX_POWER = 20

score = 0
game_set = 1

class Goli:
    def __init__(self, x, y, radius=10, color=GOLI_COLOR):
        self.x = x
        self.y = y
        self.vx = 0
        self.vy = 0
        self.radius = radius
        self.color = color
        self.active = True

    def move(self):
        self.x += self.vx
        self.y += self.vy
        self.vx *= FRICTION
        self.vy *= FRICTION

        if abs(self.vx) < 0.05:
            self.vx = 0
        if abs(self.vy) < 0.05:
            self.vy = 0

    def draw(self):
        pygame.draw.circle(screen, self.color,
                           (int(self.x), int(self.y)), self.radius)

    def inside_circle(self):
        dx = self.x - CENTER[0]
        dy = self.y - CENTER[1]
        return math.hypot(dx, dy) <= CIRCLE_RADIUS


def resolve_collision(a, b):
    dx = b.x - a.x
    dy = b.y - a.y
    dist = math.hypot(dx, dy)

    if dist == 0 or dist > a.radius + b.radius:
        return

    nx = dx / dist
    ny = dy / dist

    overlap = a.radius + b.radius - dist
    a.x -= nx * overlap / 2
    a.y -= ny * overlap / 2
    b.x += nx * overlap / 2
    b.y += ny * overlap / 2

    dvx = a.vx - b.vx
    dvy = a.vy - b.vy
    impulse = dvx * nx + dvy * ny

    a.vx -= impulse * nx
    a.vy -= impulse * ny
    b.vx += impulse * nx
    b.vy += impulse * ny


def create_golis():
    golis = []
    for _ in range(6):
        angle = random.uniform(0, 2 * math.pi)
        r = random.uniform(40, CIRCLE_RADIUS - 40)
        x = CENTER[0] + math.cos(angle) * r
        y = CENTER[1] + math.sin(angle) * r
        golis.append(Goli(x, y))
    return golis


# ✅ MUST BE HERE (before loop)
def is_almost_stopped(goli):
    return math.hypot(goli.vx, goli.vy) < 1.2


golis = create_golis()
shooter_start = (WIDTH // 2, HEIGHT - 80)
shooter = Goli(*shooter_start, radius=12, color=SHOOTER_COLOR)
aiming = False
running = True

# ✅ MAIN GAME LOOP
while running:
    clock.tick(60)
    screen.fill(BG)

    pygame.draw.circle(screen, CIRCLE_COLOR, CENTER, CIRCLE_RADIUS, 4)

    # EVENTS
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if shooter.vx == 0 and shooter.vy == 0:
                aiming = True

        if event.type == pygame.MOUSEBUTTONUP and aiming:
            mx, my = pygame.mouse.get_pos()
            dx = shooter.x - mx
            dy = shooter.y - my

            power = min(math.hypot(dx, dy) * 0.14, MAX_POWER)
            angle = math.atan2(dy, dx)

            shooter.vx = math.cos(angle) * power
            shooter.vy = math.sin(angle) * power
            aiming = False

    if aiming:
        mx, my = pygame.mouse.get_pos()
        pygame.draw.line(screen, (0, 0, 0),
                         (shooter.x, shooter.y), (mx, my), 2)

    shooter.move()
    shooter.draw()

    for g in golis:
        g.move()
        g.draw()
        resolve_collision(shooter, g)

        if g.active and not g.inside_circle():
            g.active = False
            score += 1

    golis = [g for g in golis if g.active]

    # ✅ FAST RESET
    if is_almost_stopped(shooter):
        shooter.vx = shooter.vy = 0
        shooter.x, shooter.y = shooter_start

    screen.blit(FONT.render(f"Score: {score}", True, (0, 0, 0)), (20, 20))
    screen.blit(FONT.render(f"Set: {game_set}", True, (0, 0, 0)), (20, 50))

    if not golis:
        msg = FONT.render("SET CLEARED! NEXT SET...", True, (0, 120, 0))
        screen.blit(msg, (WIDTH // 2 - 160, HEIGHT // 2))
        pygame.display.flip()
        time.sleep(2)
        game_set += 1
        golis = create_golis()

    pygame.display.flip()

pygame.quit()
