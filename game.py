import pygame
import random
import time
import sys

# ----------------- CONFIG -----------------
ROWS, COLS = 4, 4
CARD_SIZE = 120
PADDING = 20
SCREEN_COLOR =(220, 235, 255)
CARD_COLOR = (200, 180, 250)
FLIP_COLOR = (250, 200, 200)
MATCH_COLOR = (255, 255, 150)
TEXT_COLOR = (0,0,0)
TIME_LIMIT = 60

# Emoji choices
EMOJIS = ["🐱","🐶","🐼","🦊","🐸","🐵","🐷","🐔",
          "🍎","🍌","🍓","🍍","🍕","🍔","⚽","🏀"]

# ----------------- GAME CLASS -----------------
class MemoryGame:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont("Segoe UI Emoji", 48)
        self.timer_font = pygame.font.SysFont("Segoe UI Emoji", 28, bold=True)
        self.clock = pygame.time.Clock()
        self.start_time = time.time()

        # Build cards
        chosen = random.sample(EMOJIS, (ROWS*COLS)//2)
        values = chosen * 2
        random.shuffle(values)

        self.cards = []
        self.flipped = []
        self.matched = set()

        for r in range(ROWS):
            for c in range(COLS):
                x = c * (CARD_SIZE + PADDING) + PADDING
                y = r * (CARD_SIZE + PADDING) + 100
                idx = r*COLS + c
                self.cards.append({
                    "emoji": values[idx],
                    "rect": pygame.Rect(x, y, CARD_SIZE, CARD_SIZE),
                    "revealed": False
                })

    def draw_card(self, card, color):
        pygame.draw.rect(self.screen, color, card["rect"], border_radius=15)
        if card["revealed"] or card["rect"].collidepoint(pygame.mouse.get_pos()) and card not in self.flipped:
            emoji_surface = self.font.render(card["emoji"], True, (0,0,0))
            rect = emoji_surface.get_rect(center=card["rect"].center)
            self.screen.blit(emoji_surface, rect)

    def run(self):
        running = True
        while running:
            self.screen.fill(SCREEN_COLOR)
            elapsed = int(time.time() - self.start_time)
            remaining = TIME_LIMIT - elapsed

            # Timer bar
            pygame.draw.rect(self.screen, (200,50,50), (20, 20, max(0, 500*remaining//TIME_LIMIT), 25), border_radius=8)
            timer_text = self.timer_font.render(f"⏳ {remaining}s", True, TEXT_COLOR)
            self.screen.blit(timer_text, (540, 20))

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)

            # Draw cards
            for idx, card in enumerate(self.cards):
                if idx in self.matched:
                    self.draw_card(card, MATCH_COLOR)
                elif idx in self.flipped:
                    self.draw_card(card, FLIP_COLOR)
                else:
                    self.draw_card(card, CARD_COLOR)

            # Check game state
            if remaining <= 0:
                self.show_message("⏰ Time’s up! You lose!", (200,50,50))
                running = False
            elif len(self.matched) == len(self.cards):
                self.show_message("🎉 You Win! Congrats!", (50,200,50))
                running = False

            pygame.display.flip()
            self.clock.tick(30)

    def handle_click(self, pos):
        for idx, card in enumerate(self.cards):
            if card["rect"].collidepoint(pos) and idx not in self.matched and idx not in self.flipped:
                card["revealed"] = True
                self.flipped.append(idx)
                if len(self.flipped) == 2:
                    pygame.time.set_timer(pygame.USEREVENT, 500, True)  # 500ms reveal
                    self.check_match()
                break

    def check_match(self):
        if len(self.flipped) == 2:
            i1, i2 = self.flipped
            if self.cards[i1]["emoji"] == self.cards[i2]["emoji"]:
                self.matched.add(i1)
                self.matched.add(i2)
            else:
                self.cards[i1]["revealed"] = False
                self.cards[i2]["revealed"] = False
            self.flipped.clear()

    def show_message(self, text, color):
        self.screen.fill(SCREEN_COLOR)
        msg = self.font.render(text, True, color)
        rect = msg.get_rect(center=(400, 300))
        self.screen.blit(msg, rect)
        pygame.display.flip()
        pygame.time.wait(2500)

# ----------------- MAIN -----------------
if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((800, 700))
    pygame.display.set_caption("🎮 Emoji Memory Puzzle")
    game = MemoryGame(screen)
    game.run()
