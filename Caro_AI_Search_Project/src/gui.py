# src/gui.py
import pygame
import sys
import time
from engine import CaroEngine
from agents import AIAgent

# --- CẤU HÌNH GIAO DIỆN ---
WIDTH, HEIGHT = 600, 600
BOARD_SIZE = 15
CELL_SIZE = WIDTH // BOARD_SIZE

# Bảng màu (Theme papergames)
BG_COLOR = (240, 217, 181)   # Màu gỗ sáng
LINE_COLOR = (0, 0, 0)       # Vạch kẻ đen
BLACK_STONE = (10, 10, 10)   # Cờ của người (Đen đậm)
WHITE_STONE = (250, 250, 250)# Cờ của AI (Trắng sáng)
BUTTON_COLOR = (139, 69, 19)  # Màu nâu nút bấm
TEXT_COLOR = (255, 255, 255) # Màu chữ trắng trên nút
HIGHLIGHT_COLOR = (205, 133, 63) # Màu khi di chuột qua nút

# Định nghĩa các trạng thái game
STATE_MENU = "MENU"
STATE_PLAYING = "PLAYING"
current_state = STATE_MENU

class Button:
    def __init__(self, x, y, width, height, text, depth):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.depth = depth # Độ sâu thuật toán tương ứng
        self.is_hovered = False

    def draw(self, screen, font):
        color = HIGHLIGHT_COLOR if self.is_hovered else BUTTON_COLOR
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        
        text_surf = font.render(self.text, True, TEXT_COLOR)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        return self.is_hovered

def draw_menu(screen, font_title, font_button, buttons):
    """Vẽ màn hình menu bắt đầu."""
    screen.fill(BG_COLOR)
    
    # Vẽ tiêu đề
    title_surf = font_title.render("CARO AI - CHỌN ĐỘ KHÓ", True, LINE_COLOR)
    title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 4))
    screen.blit(title_surf, title_rect)
    
    # Vẽ các nút bấm
    for button in buttons:
        button.draw(screen, font_button)

def draw_board(screen):
    """Vẽ lưới bàn cờ 15x15."""
    screen.fill(BG_COLOR)
    for x in range(BOARD_SIZE):
        pygame.draw.line(screen, LINE_COLOR, (x * CELL_SIZE, 0), (x * CELL_SIZE, HEIGHT), 1)
        pygame.draw.line(screen, LINE_COLOR, (0, x * CELL_SIZE), (WIDTH, x * CELL_SIZE), 1)

def draw_pieces(screen, board):
    """Quét ma trận và vẽ các quân cờ lên màn hình."""
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            center = (c * CELL_SIZE + CELL_SIZE // 2, r * CELL_SIZE + CELL_SIZE // 2)
            radius = CELL_SIZE // 2 - 4
            
            if board[r][c] == 1:
                pygame.draw.circle(screen, BLACK_STONE, center, radius)
            elif board[r][c] == 2:
                pygame.draw.circle(screen, WHITE_STONE, center, radius)

def main():
    global current_state
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Caro AI - Nhóm 5 (CO3061)")

    # Khởi tạo font chữ
    try:
        font_title = pygame.font.Font(None, 50)
        font_button = pygame.font.Font(None, 36)
    except FileNotFoundError:
        font_title = pygame.font.SysFont('Arial', 50)
        font_button = pygame.font.SysFont('Arial', 36)

    # Khởi tạo các nút bấm (x, y, width, height, text, depth)
    btn_w, btn_h = 200, 60
    btn_x = (WIDTH - btn_w) // 2
    buttons = [
        Button(btn_x, HEIGHT // 2 - 80, btn_w, btn_h, "1. EASY (Depth 1)", 1),
        Button(btn_x, HEIGHT // 2, btn_w, btn_h, "2. MEDIUM (Depth 2)", 2),
        Button(btn_x, HEIGHT // 2 + 80, btn_w, btn_h, "3. HARD (Depth 3)", 3)
    ]

    # Các biến quản lý game
    engine = None
    ai_agent = None
    running = True
    human_turn = True
    game_over = False

    while running:
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                sys.exit()

            # --- XỬ LÝ SỰ KIỆN Ở MÀN HÌNH MENU ---
            if current_state == STATE_MENU:
                if event.type == pygame.MOUSEMOTION:
                    for button in buttons:
                        button.check_hover(mouse_pos)
                
                if event.type == pygame.MOUSEBUTTONDOWN:
                    for button in buttons:
                        if button.is_hovered:
                            # Khởi tạo game với độ khó đã chọn
                            depth = button.depth
                            print(f"Bắt đầu game ở độ khó: {button.text}")
                            engine = CaroEngine(BOARD_SIZE)
                            ai_agent = AIAgent(player=2, depth=depth)
                            current_state = STATE_PLAYING
                            draw_board(screen) # Vẽ bàn cờ lần đầu
                            human_turn = True
                            game_over = False
                            break

            # --- XỬ LÝ SỰ KIỆN Ở MÀN HÌNH CHƠI GAME ---
            elif current_state == STATE_PLAYING:
                if event.type == pygame.MOUSEBUTTONDOWN and human_turn and not game_over:
                    x, y = event.pos
                    col = x // CELL_SIZE
                    row = y // CELL_SIZE

                    if engine.is_valid_move(row, col):
                        engine.make_move(row, col, 1) # Human đánh (Đen)
                        draw_pieces(screen, engine.get_board())
                        pygame.display.flip()

                        if engine.check_win(row, col):
                            print("\n🎉 BẠN ĐÃ CHIẾN THẮNG! 🎉")
                            pygame.display.set_caption("Caro AI - BẠN THẮNG!")
                            game_over = True
                        else:
                            human_turn = False

        # --- CẬP NHẬT MÀN HÌNH ---
        if current_state == STATE_MENU:
            draw_menu(screen, font_title, font_button, buttons)
            pygame.display.flip()
            
        elif current_state == STATE_PLAYING:
            # LƯỢT CỦA AI
            if not human_turn and not game_over:
                pygame.display.set_caption("Máy đang suy nghĩ...")
                pygame.event.pump() # Giữ window không bị treo
                
                move = ai_agent.get_move(engine)
                
                if move:
                    r, c = move
                    engine.make_move(r, c, 2) # AI đánh (Trắng)
                    draw_pieces(screen, engine.get_board())
                    pygame.display.flip()

                    if engine.check_win(r, c):
                        print("\n🤖 AI ĐÃ CHIẾN THẮNG! 🤖")
                        pygame.display.set_caption("Caro AI - AI THẮNG!")
                        game_over = True
                else:
                    print("HÒA!")
                    game_over = True

                human_turn = True
                if not game_over:
                    pygame.display.set_caption("Đến lượt bạn (Đen)")
            
            # Giữ cho màn hình chơi game luôn được vẽ lại (tránh bị đen nếu window bị che)
            draw_pieces(screen, engine.get_board())
            # pygame.display.flip() # Đã gọi flip() ở trên nên không cần gọi lại ở đây

    pygame.quit()

if __name__ == "__main__":
    main()