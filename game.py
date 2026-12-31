import pygame
from pygame.locals import QUIT, MOUSEBUTTONDOWN as MBD
from math import sin, cos, radians
from random import randint

class ImageMgr:
    def __init__(self, s=1):
        self.s = s
        self.paths = {
            'water_top': 'assets/water_top.png',
            'boat': 'assets/boat.png',
            'rod': 'assets/stick.png',
            'hook': 'assets/hook.png',
            'red_fish': 'assets/fish_red.png',
            'green_fish': 'assets/fish_green.png',
            'orange_fish': 'assets/fish_orange.png',
        }
        self.water_top = self.get('water_top')
        self.boat = self.get('boat')
        self.rod = self.get('rod')
        self.hook = self.get('hook')
        self.red_fish = self.get('red_fish')
        self.green_fish = self.get('green_fish')
        self.orange_fish = self.get('orange_fish')

    def load(self, path):
        try:
            return pygame.image.load(path).convert_alpha()
        except Exception as e:
            print(f"Couldn't load: '{path}'\n with error: {e}")
            return pygame.Surface((1, 1), pygame.SRCALPHA)

    def get(self, name):
        return pygame.transform.rotozoom(self.load(self.paths[name]), 0, max(self.s, 1))

class Sprite:
    def __init__(self, img):
        self.img = img
        self.rect = self.img.get_rect()

    def draw(self, screen):
        screen.blit(self.img, self.rect)

class Water(Sprite):
    pass

class Boat(Sprite):
    pass

class Rod(Sprite):
    pass

class Hook(Sprite):
    SWING, FLY, BACK = 'swing', 'fly', 'back'

    def __init__(self, img, speed=7):
        super().__init__(img)
        self.base = img
        self.radius = self.rect.height // 2
        self.origin = (0, 0)
        self.angle = 0
        self.swing_dir = 1
        self.state = Hook.SWING
        self.rad = 0.0
        self.length = 0
        self.speed = speed

    def place_origin(self, center):
        self.origin = center
        self.rect.center = center

    def press(self):
        self.state = Hook.FLY if self.state == Hook.SWING else Hook.BACK

    def update(self, area):
        if self.state == Hook.SWING:
            if self.swing_dir and self.angle < 90:
                self.angle += 1
            elif not self.swing_dir and self.angle > -90:
                self.angle -= 1
            else:
                self.swing_dir = not self.swing_dir
            self.rad = radians(self.angle)
            self.img = pygame.transform.rotozoom(self.base, self.angle, 1)
            self.rect = self.img.get_rect(center=(
                self.origin[0] + self.radius * sin(self.rad),
                self.origin[1] + self.radius * cos(self.rad),
            ))
        else:
            off = (self.rect.right < area.left or self.rect.left > area.right
                   or self.rect.top > area.bottom)
            if off or self.state == Hook.BACK:
                self.state = Hook.BACK
                self.rect.x -= sin(self.rad) * self.speed
                self.rect.y -= cos(self.rad) * self.speed
                self.length -= 1
                if self.length <= 0:
                    self.length = 0
                    self.state = Hook.SWING
            else:
                self.rect.x += sin(self.rad) * self.speed
                self.rect.y += cos(self.rad) * self.speed
                self.length += 1

class Fish(Sprite):
    def __init__(self, img, velocity):
        super().__init__(img)
        self.base = img
        self.vx, self.vy = velocity
        self.x = self.y = 0.0

    def place(self, center):
        self.rect.center = center
        self.x, self.y = float(self.rect.x), float(self.rect.y)

    def update(self, pond, hook):
        if hook.state != Hook.SWING and self.rect.colliderect(hook.rect):
            self.rect.center = hook.rect.center
            self.x, self.y = float(self.rect.x), float(self.rect.y)
            return hook.length <= 1

        self.x += self.vx
        self.y += self.vy
        if self.x < pond.left or self.x + self.rect.width > pond.right:
            self.vx *= -1
            self.img = pygame.transform.flip(self.img, True, False)
            self.x = max(pond.left, min(self.x, pond.right - self.rect.width))
        if self.y < pond.top or self.y + self.rect.height > pond.bottom:
            self.vy *= -1
            self.y = max(pond.top, min(self.y, pond.bottom - self.rect.height))
        self.rect.x, self.rect.y = int(self.x), int(self.y)
        return False

class Game:
    FISH_VELOCITIES = [(3, -3), (7, -2), (11, -1)]

    def __init__(self, screen):
        self.COLOR = {
            'ocean': pygame.color.Color("#1C6BA0"),
            'deep': pygame.color.Color("#0F52BA"),
            'sky': pygame.color.Color("#3B88C8"),
            'white': pygame.color.Color("#FFFFFF"),
            'blue': pygame.color.Color("#0065CB"),
        }
        self.screen = screen
        self.width, self.height = screen.get_size()
        self.running = False
        self.clock = pygame.time.Clock()
        self.images = ImageMgr(s=max(1, min(self.width, self.height) // 350))
        self.score = 0
        self.duration = 60
        self.start_time = 0
        self.font = pygame.font.SysFont(None, max(24, min(self.height, self.width) // 20))
        self.setup()

    def setup(self):
        water_line = self.height // 10
        tile_w = self.images.water_top.get_width()
        self.water = []
        for i in range(self.width // tile_w + 1):
            tile = Water(self.images.water_top)
            tile.rect.topleft = (i * tile_w, water_line)
            self.water.append(tile)

        pond_top = water_line + self.images.water_top.get_height()
        self.pond = pygame.Rect(0, pond_top, self.width, self.height - pond_top)

        self.boat = Boat(self.images.boat)
        self.boat.rect.right = self.width - 20
        self.boat.rect.top = water_line

        self.rod = Rod(self.images.rod)
        self.rod.rect.center = self.boat.rect.topleft

        self.hook = Hook(self.images.hook)
        self.hook.place_origin(self.rod.rect.topleft)

        self.fish_images = [self.images.red_fish, self.images.green_fish,
                            self.images.orange_fish]
        self.fishes = [self.make_fish(i) for i in range(3)]

    def make_fish(self, i):
        fish = Fish(self.fish_images[i], self.FISH_VELOCITIES[i])
        fish.place((randint(fish.rect.width, self.width - fish.rect.width),
                    randint(self.pond.top + fish.rect.height, self.height - fish.rect.height)))
        return fish

    def loop(self):
        for event in pygame.event.get():
            if event.type == QUIT:
                self.running = False
            if event.type == MBD:
                self.hook.press()

        self.hook.update(self.screen.get_rect())
        
        for i, fish in enumerate(self.fishes):
            if fish.update(self.pond, self.hook):
                self.score += 1
                self.fishes[i] = self.make_fish(i)

        elapsed = (pygame.time.get_ticks() - self.start_time) // 1000
        self.time_left = max(0, self.duration - elapsed)
        if self.time_left == 0:
                self.running = False
                
        self.screen.fill(self.COLOR['sky'])
        for tile in self.water:
            tile.draw(self.screen)
        pygame.draw.rect(self.screen, self.COLOR['blue'], self.pond)
        self.boat.draw(self.screen)
        self.rod.draw(self.screen)
        hook = self.hook
        line_end = (hook.rect.centerx - hook.radius * sin(hook.rad),
                    hook.rect.centery - hook.radius * cos(hook.rad))
        pygame.draw.line(self.screen, self.COLOR['white'], hook.origin, line_end, 2)
        hook.draw(self.screen)
        for fish in self.fishes:
            fish.draw(self.screen)
            
        hud = self.font.render(f"Score: {self.score}   Time: {self.time_left}",
             True, self.COLOR['white'])
        self.screen.blit(hud, (20, 20))
        pygame.display.update()

    def run(self):
        self.running = True
        self.start_time = pygame.time.get_ticks()
        while self.running:
            self.loop()
            self.clock.tick(60)
        return self.score

if __name__ == '__main__':
    pygame.init()
    pygame.display.set_caption("Straight Fishing")
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    Game(screen).run()
    pygame.quit() 