import pygame
import sys

# --- KONFIGURASI GAME ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Warna
GRAY_WALL = (169, 169, 169)
WOOD_FLOOR = (222, 184, 135)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

# --- STRUKTUR OOP ---

class GameObject:
    def __init__(self, x, y, w, h):
        self._x = x
        self._y = y
        self._w = w
        self._h = h
        self.rect = pygame.Rect(x, y, w, h)

    def get_x(self): return self._x
    def set_x(self, v): self._x = v; self.rect.x = int(v)
    def get_y(self): return self._y
    def set_y(self, v): self._y = v; self.rect.y = int(v)

class Character(GameObject):
    def __init__(self, x, y):
        super().__init__(x, y, 40, 90)
        self.vel_x = 0
        self.vel_y = 0
        self.speed = 6
        self.jump_power = -14
        self.gravity = 0.8
        self.on_ground = False

    def physics(self):
        # 1. Update Gravitasi (Y)
        self.vel_y += self.gravity
        self.set_y(self.get_y() + self.vel_y)
        
        # Cek Lantai
        if self.get_y() + self._h >= SCREEN_HEIGHT - 50:
            self.set_y(SCREEN_HEIGHT - 50 - self._h)
            self.vel_y = 0
            self.on_ground = True
        else:
            self.on_ground = False

        # 2. Update Gerak Horizontal (X)
        self.set_x(self.get_x() + self.vel_x)

        # Cek Batas Layar Kiri/Kanan
        if self.get_x() < 0: self.set_x(0)
        if self.get_x() > SCREEN_WIDTH - self._w: self.set_x(SCREEN_WIDTH - self._w)

class Player(Character):
    def __init__(self, x, y, controls, is_player1):
        super().__init__(x, y)
        self.controls = controls
        self.is_player1 = is_player1
        self.score = 0
        self.is_swinging = False
        self.swing_timer = 0
        self.facing_right = True if is_player1 else False

    # --- UPDATED: Override Physics untuk Batas Net ---
    def physics(self):
        # Panggil fisika dasar (gravitasi & lantai) dari parent
        super().physics() 

        # --- LOGIKA PEMBATAS AREA ---
        mid_screen = SCREEN_WIDTH // 2
        net_thickness = 4
        gap = 5 # Jarak aman biar gak nempel net banget

        if self.is_player1:
            # Player 1 (Kiri) tidak boleh lewat garis tengah
            limit_kanan = mid_screen - self._w - gap
            if self.get_x() > limit_kanan:
                self.set_x(limit_kanan)
        else:
            # Player 2 (Kanan) tidak boleh lewat garis tengah ke kiri
            limit_kiri = mid_screen + net_thickness + gap
            if self.get_x() < limit_kiri:
                self.set_x(limit_kiri)

    def movement(self):
        keys = pygame.key.get_pressed()
        self.vel_x = 0
        if keys[self.controls['left']]: self.vel_x = -self.speed
        if keys[self.controls['right']]: self.vel_x = self.speed
        if keys[self.controls['jump']] and self.on_ground: self.vel_y = self.jump_power

        # Logika Pukul (Hit)
        if keys[self.controls['hit']] and not self.is_swinging:
            self.is_swinging = True
            self.swing_timer = 15
        
        if self.is_swinging:
            self.swing_timer -= 1
            if self.swing_timer <= 0: self.is_swinging = False

    def draw(self, screen):
        center_x = self.get_x() + self._w // 2
        neck_y = int(self.get_y()) + 15 

        # Kepala Stickman
        pygame.draw.circle(screen, BLACK, (center_x, int(self.get_y())), 15)
        pygame.draw.circle(screen, WHITE, (center_x, int(self.get_y())), 13)
        if self.is_player1: # Bandana Merah P1
             pygame.draw.line(screen, RED, (center_x-13, int(self.get_y())-5), (center_x+13, int(self.get_y())-5), 4)

        # Badan
        pygame.draw.line(screen, BLACK, (center_x, neck_y), (center_x, neck_y + 45), 3)

        # Kaki
        leg_offset = 0
        if self.vel_x != 0: leg_offset = 10 if (pygame.time.get_ticks() // 100) % 2 == 0 else -10
        pygame.draw.line(screen, BLACK, (center_x, neck_y + 45), (center_x - 15 + leg_offset, neck_y + 75), 3)
        pygame.draw.line(screen, BLACK, (center_x, neck_y + 45), (center_x + 15 - leg_offset, neck_y + 75), 3)

        # Tangan & Raket
        hand_x = center_x + (25 if self.facing_right else -25)
        hand_y = neck_y + 20
        racket_angle = 0
        if self.is_swinging:
            hand_y -= 15
            racket_angle = -45 if self.facing_right else 45
        
        pygame.draw.line(screen, BLACK, (center_x, neck_y + 10), (hand_x, hand_y), 3)
        racket_end_x = hand_x + (30 if self.facing_right else -30)
        racket_end_y = hand_y - 20 + racket_angle
        pygame.draw.line(screen, BLACK, (hand_x, hand_y), (racket_end_x, racket_end_y), 4)
        pygame.draw.circle(screen, BLACK, (racket_end_x, racket_end_y), 15, 2)

    def get_racket_rect(self):
        if self.facing_right:
            return pygame.Rect(self.get_x() + 30, self.get_y(), 50, 60)
        else:
            return pygame.Rect(self.get_x() - 40, self.get_y(), 50, 60)

class Shuttlecock(GameObject):
    def __init__(self):
        super().__init__(SCREEN_WIDTH//2, 200, 15, 15)
        self.vel_x = 0
        self.vel_y = 0

    def physics(self, net_rect):
        self.vel_y += 0.4
        self.vel_x *= 0.98 
        self.set_x(self.get_x() + self.vel_x)
        self.set_y(self.get_y() + self.vel_y)

        # Pantulan Net
        if self.rect.colliderect(net_rect):
            if self.get_y() < net_rect.top + 10:
                self.vel_y = -3
                self.vel_x *= 0.5
            else:
                self.vel_x *= -0.5

        # Batas Layar
        if self.get_x() < 0 or self.get_x() > SCREEN_WIDTH: self.vel_x *= -1

    def hit(self, force_x, force_y):
        self.vel_x = force_x
        self.vel_y = force_y

    def draw(self, screen):
        x, y = int(self.get_x()), int(self.get_y())
        pygame.draw.circle(screen, WHITE, (x, y), 6)
        pygame.draw.polygon(screen, WHITE, [(x-5, y), (x+5, y), (x, y-12)])

# --- GAME MANAGER ---
class BadmintonGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Stickman Badminton - Area Restricted")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 50)
        self.small_font = pygame.font.Font(None, 30)
        
        # Kontrol (P1: S, P2: Down Arrow)
        ctrl_p1 = {'left': pygame.K_a, 'right': pygame.K_d, 'jump': pygame.K_w, 'hit': pygame.K_s}
        ctrl_p2 = {'left': pygame.K_LEFT, 'right': pygame.K_RIGHT, 'jump': pygame.K_UP, 'hit': pygame.K_DOWN}

        self.p1 = Player(150, 400, ctrl_p1, True)
        self.p2 = Player(600, 400, ctrl_p2, False)
        self.kok = Shuttlecock()
        self.net = pygame.Rect(SCREEN_WIDTH//2 - 2, SCREEN_HEIGHT - 180, 4, 130)
        
        self.winner_msg = ""
        self.server_id = 1 
        self.is_serving = True 
        self.reset_round() 

    def reset_round(self):
        self.kok.vel_x = 0
        self.kok.vel_y = 0
        self.is_serving = True 

        if self.server_id == 1:
            self.p1.set_x(150); self.p1.set_y(400)
            self.p2.set_x(600); self.p2.set_y(400)
        else:
            self.p1.set_x(200); self.p1.set_y(400)
            self.p2.set_x(650); self.p2.set_y(400)

    def handle_serve(self):
        keys = pygame.key.get_pressed()
        
        if self.server_id == 1:
            # Kok nempel P1
            self.kok.set_x(self.p1.get_x() + 50)
            self.kok.set_y(self.p1.get_y() + 20)
            if keys[self.p1.controls['hit']]:
                self.kok.hit(10, -13)
                self.p1.is_swinging = True; self.p1.swing_timer = 15; self.is_serving = False
        else:
            # Kok nempel P2
            self.kok.set_x(self.p2.get_x() - 20)
            self.kok.set_y(self.p2.get_y() + 20)
            if keys[self.p2.controls['hit']]:
                self.kok.hit(-10, -13)
                self.p2.is_swinging = True; self.p2.swing_timer = 15; self.is_serving = False

    def handle_collision(self):
        if self.p1.is_swinging:
            if self.p1.get_racket_rect().colliderect(self.kok.rect):
                self.kok.hit(13, -10)
        if self.p2.is_swinging:
            if self.p2.get_racket_rect().colliderect(self.kok.rect):
                self.kok.hit(-13, -10)

    def update_score(self):
        if self.kok.get_y() >= SCREEN_HEIGHT - 60:
            if self.kok.get_x() < SCREEN_WIDTH // 2:
                self.p2.score += 1; self.server_id = 2
            else:
                self.p1.score += 1; self.server_id = 1
            
            if self.p1.score >= 10: self.winner_msg = "PLAYER 1 WINS!"
            if self.p2.score >= 10: self.winner_msg = "PLAYER 2 WINS!"
            
            if not self.winner_msg: self.reset_round()

    def draw_environment(self):
        self.screen.fill(GRAY_WALL)
        pygame.draw.rect(self.screen, WOOD_FLOOR, (0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50))
        pygame.draw.line(self.screen, WHITE, (0, SCREEN_HEIGHT-50), (SCREEN_WIDTH, SCREEN_HEIGHT-50), 2)
        pygame.draw.line(self.screen, BLACK, (SCREEN_WIDTH//2, SCREEN_HEIGHT-50), (SCREEN_WIDTH//2, SCREEN_HEIGHT-180), 3)
        for i in range(SCREEN_HEIGHT-180, SCREEN_HEIGHT-50, 10):
            pygame.draw.line(self.screen, (50,50,50), (SCREEN_WIDTH//2-2, i), (SCREEN_WIDTH//2+2, i), 1)

    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT: running = False
                if event.type == pygame.KEYDOWN and self.winner_msg and event.key == pygame.K_r:
                    self.p1.score = 0; self.p2.score = 0; self.winner_msg = ""; self.server_id = 1; self.reset_round()

            if not self.winner_msg:
                self.p1.physics(); self.p1.movement()
                self.p2.physics(); self.p2.movement()
                if self.is_serving: self.handle_serve()
                else:
                    self.kok.physics(self.net)
                    self.handle_collision()
                    self.update_score()

            self.draw_environment()
            self.p1.draw(self.screen)
            self.p2.draw(self.screen)
            self.kok.draw(self.screen)

            score_text = self.font.render(f"{self.p1.score} - {self.p2.score}", True, RED)
            pygame.draw.rect(self.screen, BLACK, (SCREEN_WIDTH//2 - 60, 20, 120, 50))
            self.screen.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, 30))

            if self.is_serving and not self.winner_msg:
                serve_txt = self.small_font.render(f"P{self.server_id} SERVE (Press Hit)", True, BLUE)
                self.screen.blit(serve_txt, (SCREEN_WIDTH//2 - serve_txt.get_width()//2, 80))

            if self.winner_msg:
                win_txt = self.font.render(self.winner_msg, True, WHITE)
                self.screen.blit(win_txt, (SCREEN_WIDTH//2 - win_txt.get_width()//2, SCREEN_HEIGHT//2))
                info = self.small_font.render("Press 'R' to Restart", True, WHITE)
                self.screen.blit(info, (SCREEN_WIDTH//2 - info.get_width()//2, SCREEN_HEIGHT//2 + 50))

            pygame.display.flip()
        pygame.quit(); sys.exit()

if __name__ == "__main__":
    BadmintonGame().run()