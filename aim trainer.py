import time
import random
import math
import pygame
pygame.init()

width, height = 800, 600

win = pygame.display.set_mode((width, height))
pygame.display.set_caption("Aim Trainer")

TARGETS_INCREMENT = 500
TARGETS_EVENT = pygame.USEREVENT

TARGET_PADDING = 30

BG_COLOR = (0, 25, 40)
LIVES = 3
TOP_BAR_HEIGHT = 50

LABEL_FONT = pygame.font.SysFont("comicsans", 20)


class Target:
    MAX_SIZE = 30
    GROWTH_RATE = 0.2
    COLOR = "red"
    SECOND_COLOR = "white"
    
    def __init__(self,x,y):
        self.x = x
        self.y = y
        self.size = 0
        self.grow = True

    def update(self):
        if self.size + self.GROWTH_RATE >= self.MAX_SIZE:
            self.grow = False

        if self.grow:
            self.size += self.GROWTH_RATE
        else:
            self.size -= self.GROWTH_RATE

    def draw(self, win):
        pygame.draw.circle(win, self.COLOR, (self.x, self.y), self.size)
        pygame.draw.circle(win, self.SECOND_COLOR, (self.x, self.y), self.size * 0.8)
        pygame.draw.circle(win, self.COLOR, (self.x, self.y), self.size * 0.6)
        pygame.draw.circle(win, self.SECOND_COLOR, (self.x, self.y), self.size * 0.4)

    def collide(self, x, y):
        distance = math.sqrt((x - self.x)**2 + (y - self.y)**2)
        return distance <= self.size
    

def draw(win, targets):
    win.fill(BG_COLOR)

    for target in targets:
        target.draw(win)


def get_speed(targets_pressed, elapsed_time):
    if elapsed_time <= 0:
        return 0.0
    return round(targets_pressed / elapsed_time, 1)


def get_accuracy(targets_pressed, clicks):
    # Without any clicks there is nothing to divide by.
    if clicks == 0:
        return 0.0
    return round(targets_pressed / clicks * 100, 1)


def format_time(secs):
    milli = math.floor(int(secs * 1000 % 1000 ) / 100)
    seconds = int(round(secs % 60, 1))
    minutes = int(secs // 60)

    return f"{minutes:02d}:{seconds:02d}:{milli}"

def draw_draw_top_bar(win, elapsed_time, targets_pressed, misses):
    pygame.draw.rect(win, "grey", (0, 0, width, TOP_BAR_HEIGHT))
    time_label = LABEL_FONT.render(f"Time: {format_time(elapsed_time)}", 1, "blue")

    speed = get_speed(targets_pressed, elapsed_time)
    speed_label = LABEL_FONT.render(f"Speed: {speed} t/s", 1, "blue")

    hits_label = LABEL_FONT.render(f"Hits: {targets_pressed}", 1, "blue")
    
    LIVES_label = LABEL_FONT.render(f"Lives: {LIVES - misses}", 1, "blue")

    win.blit(time_label, (5, 5))
    win.blit(speed_label, (200, 5))
    win.blit(hits_label, (400, 5))
    win.blit(LIVES_label, (600, 5))

def end_screen(win, elapsed_time, targets_pressed, clicks):
    win.fill(BG_COLOR)
    time_label = LABEL_FONT.render(f"Time: {format_time(elapsed_time)}", 1, "blue")

    speed = get_speed(targets_pressed, elapsed_time)
    speed_label = LABEL_FONT.render(f"Speed: {speed} t/s", 1, "blue")

    hits_label = LABEL_FONT.render(f"Hits: {targets_pressed}", 1, "blue")

    accuracy = get_accuracy(targets_pressed, clicks)
    accuracy_label = LABEL_FONT.render(f"Accuracy: {accuracy}%", 1, "blue")

    win.blit(time_label, (get_middle(time_label), 100))
    win.blit(speed_label,(get_middle(speed_label), 200))
    win.blit(hits_label, (get_middle(hits_label), 300))
    win.blit(accuracy_label, (get_middle(accuracy_label), 400))

    pygame.display.update()

    run = True
    while run:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit()

            if event.type == pygame.KEYDOWN:
                run = False
                break

def get_middle(surface):
    return width / 2 -surface.get_width()/2

def main():
    run = True
    targets = []
    clock = pygame.time.Clock()

    targets_pressed = 0
    clicks = 0
    misses = 0
    start_time = time.time()


    pygame.time.set_timer(TARGETS_EVENT, TARGETS_INCREMENT)

    while run:
        clock.tick(60)
        click = False
        mouse_pos = pygame.mouse.get_pos()
        elapsed_time = time.time() - start_time


        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                break

            if event.type == TARGETS_EVENT:
                x = random.randint(TARGET_PADDING, width - TARGET_PADDING)
                y = random.randint(TARGET_PADDING + TOP_BAR_HEIGHT, height - TARGET_PADDING)
                target = Target(x, y)
                targets.append(target)

            if event.type == pygame.MOUSEBUTTONDOWN:
                click = True
                clicks += 1

        for target in targets:
            target.update()

            if target.size <= 0:
                targets.remove(target)
                misses += 1

            if click and target.collide(*mouse_pos):
                targets.remove(target)
                targets_pressed += 1

        if misses >= LIVES:
            end_screen(win, elapsed_time, targets_pressed, clicks)
            break

        draw(win, targets)
        draw_draw_top_bar(win, elapsed_time, targets_pressed, misses)
        pygame.display.update()

    pygame.quit()

if __name__ == "__main__":
    main()
