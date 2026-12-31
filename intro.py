import pygame
from pygame.locals import QUIT, MOUSEBUTTONDOWN as MBD, KEYDOWN, K_SPACE, K_ESCAPE
from meta import Game, ImageMgr

class Intro:
    def __init__(self, screen, last_score=None, high_score=0):
        self.screen = screen
        self.width, self.height = screen.get_size()
        self.clock = pygame.time.Clock()
        self.running = True
        self.start = False
        
        self.last_score = last_score
        self.high_score = high_score

        self.SKY = pygame.color.Color("#3B88C8")
        self.BLUE = pygame.color.Color("#0065CB")
        self.WHITE = pygame.color.Color("#FFFFFF")
        self.DARK = pygame.color.Color("#2E1B00")

        self.images = ImageMgr(s=max(1, min(self.width, self.height) // 350))

        base = min(self.width, self.height)
        self.title_font = pygame.font.SysFont(None, base // 8)
        self.text_font = pygame.font.SysFont(None, base // 20)

    def draw(self):
        screen = self.screen
        screen.fill(self.SKY)

        # البحر
        water_line = self.height // 2
        pygame.draw.rect(screen, self.BLUE,
                         (0, water_line, self.width, self.height - water_line))

        # بلاطات سطح الماء
        tile = self.images.water_top
        for x in range(0, self.width, tile.get_width()):
            screen.blit(tile, (x, water_line - tile.get_height() + 16))

         # القارب فوق الماء
        boat = self.images.boat
        screen.blit(boat, boat.get_rect(
            center=(self.width // 2, water_line - boat.get_height() // 4)))

        # سمكة تحت الماء
        fish = self.images.orange_fish
        screen.blit(fish, fish.get_rect(
            center=(self.width // 2, water_line + self.height // 4)))

        # العنوان
        title = self.title_font.render("Straight Fishing", True, self.WHITE)
        screen.blit(title, title.get_rect(
            center=(self.width // 2, self.height // 5)))

        # نص البداية
        text = self.text_font.render("Click or press SPACE to start", True, self.WHITE)
        screen.blit(text, text.get_rect(
            center=(self.width // 2, self.height - self.height // 8)))
            
        y = self.height // 3
        x = self.width // 2
        if self.last_score is not None:
            last = self.text_font.render(f"Last Score: {self.last_score}", True, self.WHITE)
            
            if self.height > self.width:
                screen.blit(last, last.get_rect(center=(self.width // 2, y)))
                y += self.height // 12
            else:
                x -= self.width // 6
                screen.blit(last, last.get_rect(center=(x, y)))
                x += self.width // 3
                
        high = self.text_font.render(f"High Score: {self.high_score}", True, self.WHITE)
        screen.blit(high, high.get_rect(center=(x, y)))

        pygame.display.update()

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == QUIT:
                    self.running = False
                elif event.type == KEYDOWN and event.key == K_ESCAPE:
                    self.running = False
                elif event.type == MBD or (event.type == KEYDOWN and event.key == K_SPACE):
                    self.start = True
                    self.running = False

            self.draw()
            self.clock.tick(60)

        return self.start

def load_high():
    try:
        with open('highscore.txt') as f:
            return int(f.read())
    except Exception:
        return 0

def save_high(score):
    with open('highscore.txt', 'w') as f:
        f.write(str(score))

if __name__ == '__main__':
    pygame.init()
    pygame.display.set_caption("Straight Fishing")
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)

    high_score = load_high()
    last_score = None

    while Intro(screen, last_score, high_score).run():
        last_score = Game(screen).run()
        if last_score > high_score:
            high_score = last_score
            save_high(high_score)

    pygame.quit()