# src/gui.py
import pygame

from agents import AIAgent
from engine import CaroEngine

# --- UI LAYOUT ---
BOARD_SIZE = 15
CELL_SIZE = 40
BOARD_PIXEL_SIZE = BOARD_SIZE * CELL_SIZE
HORIZONTAL_MARGIN = 26
VERTICAL_MARGIN = 22
CONTENT_GAP = 22
SIDEBAR_WIDTH = 360
WINDOW_WIDTH = HORIZONTAL_MARGIN * 2 + BOARD_PIXEL_SIZE + CONTENT_GAP + SIDEBAR_WIDTH
WINDOW_HEIGHT = 744
FPS = 60

# --- COLOR PALETTE ---
APP_BG = (18, 23, 34)
BOARD_PANEL = (225, 204, 164)
BOARD_GRID = (92, 66, 38)
BOARD_OUTLINE = (141, 104, 66)
SIDEBAR_BG = (28, 35, 49)
CARD_BG = (39, 47, 63)
CARD_ALT_BG = (47, 56, 75)
TEXT_PRIMARY = (239, 243, 250)
TEXT_SECONDARY = (172, 182, 201)
TEXT_MUTED = (123, 135, 159)
ACCENT = (255, 166, 77)
ACCENT_HOVER = (255, 186, 112)
SUCCESS = (83, 205, 126)
DANGER = (255, 107, 107)
INFO = (107, 179, 255)
BUTTON_SECONDARY = (75, 89, 115)
BUTTON_SECONDARY_HOVER = (93, 109, 140)
BLACK_STONE = (26, 28, 35)
WHITE_STONE = (244, 246, 251)
WHITE_STONE_SHADOW = (184, 191, 206)
HOVER_HUMAN = (60, 66, 82, 115)
LAST_MOVE_HIGHLIGHT = (255, 214, 102)
WIN_LINE = (88, 231, 156)
WIN_LINE_SOFT = (88, 231, 156, 110)
BANNER_BG = (31, 39, 54)

# --- STATE DEFINITIONS ---
STATE_MENU = "MENU"
STATE_PLAYING = "PLAYING"

LEVEL_OPTIONS = [
    {
        "label": "Easy",
        "depth": 1,
        "tag": "Level 1",
        "description": "Fast response with an occasional random fallback.",
    },
    {
        "label": "Medium",
        "depth": 2,
        "tag": "Level 2",
        "description": "Balanced alpha-beta search for speed and move quality.",
    },
    {
        "label": "Hard",
        "depth": 3,
        "tag": "Level 3",
        "description": "Deeper search with stronger tactical move ordering.",
    },
]


class Button:
    def __init__(self, rect, title, action, subtitle="", variant="primary"):
        self.rect = pygame.Rect(rect)
        self.title = title
        self.subtitle = subtitle
        self.action = action
        self.variant = variant
        self.is_hovered = False

    def update_hover(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        return self.is_hovered

    def contains(self, pos):
        return self.rect.collidepoint(pos)

    def draw(self, screen, fonts, enabled=True):
        if self.variant == "secondary":
            base_color = BUTTON_SECONDARY_HOVER if self.is_hovered and enabled else BUTTON_SECONDARY
            border_color = (132, 150, 183)
        else:
            base_color = ACCENT_HOVER if self.is_hovered and enabled else ACCENT
            border_color = (255, 210, 156)

        if not enabled:
            base_color = (78, 85, 96)
            border_color = (102, 108, 120)

        pygame.draw.rect(screen, base_color, self.rect, border_radius=16)
        pygame.draw.rect(screen, border_color, self.rect, width=2, border_radius=16)

        title_color = TEXT_PRIMARY if enabled else TEXT_SECONDARY
        title_surf = fonts["button"].render(self.title, True, title_color)
        if self.subtitle:
            subtitle_surf = fonts["small"].render(self.subtitle, True, title_color)
            total_height = title_surf.get_height() + 4 + subtitle_surf.get_height()
            top_y = self.rect.centery - total_height // 2
            title_rect = title_surf.get_rect(center=(self.rect.centerx, top_y + title_surf.get_height() // 2))
            subtitle_rect = subtitle_surf.get_rect(
                center=(self.rect.centerx, title_rect.bottom + 2 + subtitle_surf.get_height() // 2)
            )
            screen.blit(title_surf, title_rect)
            screen.blit(subtitle_surf, subtitle_rect)
        else:
            title_rect = title_surf.get_rect(center=self.rect.center)
            screen.blit(title_surf, title_rect)


class PanelButton(Button):
    pass


def load_fonts():
    return {
        "title": pygame.font.SysFont("arial", 40, bold=True),
        "heading": pygame.font.SysFont("arial", 27, bold=True),
        "subheading": pygame.font.SysFont("arial", 21, bold=True),
        "body": pygame.font.SysFont("arial", 18),
        "small": pygame.font.SysFont("arial", 15),
        "button": pygame.font.SysFont("arial", 21, bold=True),
        "metric": pygame.font.SysFont("consolas", 16),
        "overlay": pygame.font.SysFont("arial", 32, bold=True),
    }


def get_board_rect():
    return pygame.Rect(HORIZONTAL_MARGIN, VERTICAL_MARGIN, BOARD_PIXEL_SIZE, BOARD_PIXEL_SIZE)


def get_sidebar_rect():
    return pygame.Rect(
        HORIZONTAL_MARGIN + BOARD_PIXEL_SIZE + CONTENT_GAP,
        VERTICAL_MARGIN,
        SIDEBAR_WIDTH,
        WINDOW_HEIGHT - VERTICAL_MARGIN * 2,
    )


def get_board_banner_rect(board_rect):
    return pygame.Rect(board_rect.left, board_rect.bottom + 14, board_rect.width, WINDOW_HEIGHT - board_rect.bottom - 14 - VERTICAL_MARGIN)


def make_menu_buttons():
    buttons = []
    btn_width = 540
    btn_height = 94
    gap = 18
    start_y = 208
    center_x = WINDOW_WIDTH // 2 - btn_width // 2

    for index, option in enumerate(LEVEL_OPTIONS):
        top = start_y + index * (btn_height + gap)
        buttons.append(
            Button(
                rect=(center_x, top, btn_width, btn_height),
                title=f"{option['tag']} • {option['label']}",
                subtitle=option["description"],
                action=("start", option),
                variant="primary",
            )
        )

    return buttons


def make_panel_buttons(sidebar_rect):
    button_height = 50
    outer_pad = 18
    gap = 10
    button_width = (sidebar_rect.width - outer_pad * 2 - gap) // 2
    bottom = sidebar_rect.bottom - outer_pad - button_height
    left = sidebar_rect.left + outer_pad
    return [
        PanelButton(
            rect=(left, bottom, button_width, button_height),
            title="Replay",
            action="replay",
            variant="primary",
        ),
        PanelButton(
            rect=(left + button_width + gap, bottom, button_width, button_height),
            title="Back to Menu",
            action="menu",
            variant="secondary",
        ),
    ]


def create_match(depth, level_label):
    return {
        "engine": CaroEngine(BOARD_SIZE),
        "ai_agent": AIAgent(player=2, depth=depth),
        "selected_depth": depth,
        "selected_level_label": level_label,
        "human_turn": True,
        "game_over": False,
        "winner": 0,
        "ai_thinking": False,
        "last_move": None,
        "winning_cells": [],
        "hovered_cell": None,
        "status_message": "New match started. Place your first X on the board.",
    }


def draw_text(screen, font, text, color, position, align="topleft"):
    surf = font.render(text, True, color)
    rect = surf.get_rect()
    setattr(rect, align, position)
    screen.blit(surf, rect)
    return rect


def draw_multiline_text(screen, font, text, color, rect, line_gap=2):
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        test_line = word if not current_line else f"{current_line} {word}"
        if font.size(test_line)[0] <= rect.width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    y = rect.top
    for line in lines:
        surf = font.render(line, True, color)
        if y + surf.get_height() > rect.bottom:
            break
        screen.blit(surf, (rect.left, y))
        y += surf.get_height() + line_gap


def format_move(move):
    if not move:
        return "—"
    row, col = move
    return f"({row}, {col})"


def format_metric(value, suffix=""):
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.2f}{suffix}"
    return f"{value}{suffix}"


def format_player_label(player):
    if player == 1:
        return "Player (X)"
    if player == 2:
        return "AI (O)"
    return "—"


def format_latest_board_move(match_state):
    if not match_state["last_move"]:
        return "—"
    row, col, player = match_state["last_move"]
    return f"{format_player_label(player)} at ({row}, {col})"


def get_turn_label(human_turn, game_over, ai_thinking, winner):
    if game_over:
        if winner == 1:
            return "Player (X) wins"
        if winner == 2:
            return "AI (O) wins"
        return "Draw"
    if ai_thinking or not human_turn:
        return "AI (O) is thinking"
    return "Player (X) to move"


def get_game_status(match_state):
    if match_state["game_over"]:
        if match_state["winner"] == 1:
            return "Finished • You win"
        if match_state["winner"] == 2:
            return "Finished • AI wins"
        return "Finished • Draw"
    if match_state["ai_thinking"] or not match_state["human_turn"]:
        return "AI thinking"
    return "In progress"


def get_status_color(match_state):
    if match_state["game_over"] and match_state["winner"] == 1:
        return SUCCESS
    if match_state["game_over"] and match_state["winner"] == 2:
        return DANGER
    if match_state["game_over"]:
        return INFO
    if match_state["ai_thinking"] or not match_state["human_turn"]:
        return ACCENT
    return SUCCESS


def get_ai_state_label(match_state):
    if match_state["game_over"]:
        return "Finished"
    if match_state["ai_thinking"] or not match_state["human_turn"]:
        return "Thinking now"
    return "Waiting for player"


def build_ai_metrics(match_state):
    ai_agent = match_state["ai_agent"]
    if ai_agent is None:
        return [
            ("Strategy", "—"),
            ("Latest AI move", "—"),
            ("AI state", "—"),
            ("Search time", "—"),
            ("Nodes", "—"),
            ("Depth", "—"),
            ("Candidates", "—"),
            ("Best score", "—"),
        ]

    stats = dict(getattr(ai_agent, "last_move_stats", {}) or {})
    strategy = stats.get("strategy") or stats.get("agent_type") or "—"
    if stats.get("used_random") and "random" not in strategy.lower():
        strategy = f"{strategy} • random"

    latest_ai_move = stats.get("selected_move")
    latest_ai_move_text = format_move(latest_ai_move) if latest_ai_move else "No completed AI move yet"

    return [
        ("Strategy", strategy),
        ("Latest AI move", latest_ai_move_text),
        ("AI state", get_ai_state_label(match_state)),
        ("Search time", format_metric(stats.get("elapsed_ms"), " ms")),
        ("Nodes", format_metric(stats.get("nodes_visited"))),
        ("Depth", format_metric(stats.get("search_depth"))),
        ("Candidates", format_metric(stats.get("candidate_moves"))),
        ("Best score", format_metric(stats.get("best_score"))),
    ]


def point_to_cell(board_rect, pos):
    if not board_rect.collidepoint(pos):
        return None

    local_x = pos[0] - board_rect.left
    local_y = pos[1] - board_rect.top
    col = local_x // CELL_SIZE
    row = local_y // CELL_SIZE
    if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
        return int(row), int(col)
    return None


def cell_to_center(board_rect, row, col):
    x = board_rect.left + col * CELL_SIZE + CELL_SIZE // 2
    y = board_rect.top + row * CELL_SIZE + CELL_SIZE // 2
    return x, y


def draw_shadowed_rect(screen, rect, color, radius=20, shadow_offset=5):
    shadow_rect = rect.move(0, shadow_offset)
    shadow_surface = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
    pygame.draw.rect(shadow_surface, (0, 0, 0, 48), shadow_surface.get_rect(), border_radius=radius)
    screen.blit(shadow_surface, shadow_rect)
    pygame.draw.rect(screen, color, rect, border_radius=radius)


def draw_board_background(screen, board_rect):
    panel_rect = board_rect.inflate(20, 20)
    draw_shadowed_rect(screen, panel_rect, BOARD_PANEL, radius=24)
    pygame.draw.rect(screen, BOARD_OUTLINE, panel_rect, width=3, border_radius=24)

    for index in range(BOARD_SIZE + 1):
        x = board_rect.left + index * CELL_SIZE
        y = board_rect.top + index * CELL_SIZE
        pygame.draw.line(screen, BOARD_GRID, (x, board_rect.top), (x, board_rect.bottom), 1)
        pygame.draw.line(screen, BOARD_GRID, (board_rect.left, y), (board_rect.right, y), 1)

    star_points = [(3, 3), (3, 11), (7, 7), (11, 3), (11, 11)]
    for row, col in star_points:
        center = cell_to_center(board_rect, row, col)
        pygame.draw.circle(screen, BOARD_GRID, center, 4)


def draw_last_move_highlight(screen, board_rect, last_move):
    if not last_move:
        return

    row, col, _player = last_move
    highlight_rect = pygame.Rect(
        board_rect.left + col * CELL_SIZE + 3,
        board_rect.top + row * CELL_SIZE + 3,
        CELL_SIZE - 6,
        CELL_SIZE - 6,
    )
    pygame.draw.rect(screen, LAST_MOVE_HIGHLIGHT, highlight_rect, width=3, border_radius=8)


def draw_winning_highlight(screen, board_rect, winning_cells):
    if not winning_cells:
        return

    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    if len(winning_cells) >= 2:
        start = cell_to_center(board_rect, *winning_cells[0])
        end = cell_to_center(board_rect, *winning_cells[-1])
        pygame.draw.line(overlay, WIN_LINE_SOFT, start, end, 10)
    screen.blit(overlay, (0, 0))

    for row, col in winning_cells:
        highlight_rect = pygame.Rect(
            board_rect.left + col * CELL_SIZE + 4,
            board_rect.top + row * CELL_SIZE + 4,
            CELL_SIZE - 8,
            CELL_SIZE - 8,
        )
        pygame.draw.rect(screen, WIN_LINE, highlight_rect, width=3, border_radius=8)


def draw_hover_preview(screen, board_rect, hovered_cell):
    if not hovered_cell:
        return

    row, col = hovered_cell
    center = cell_to_center(board_rect, row, col)
    preview_surface = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
    pygame.draw.circle(
        preview_surface,
        HOVER_HUMAN,
        (CELL_SIZE // 2, CELL_SIZE // 2),
        CELL_SIZE // 2 - 6,
    )
    screen.blit(preview_surface, (center[0] - CELL_SIZE // 2, center[1] - CELL_SIZE // 2))


def draw_piece(screen, center, player):
    radius = CELL_SIZE // 2 - 6
    if player == 1:
        pygame.draw.circle(screen, (0, 0, 0), (center[0], center[1] + 2), radius)
        pygame.draw.circle(screen, BLACK_STONE, center, radius)
        pygame.draw.circle(screen, (60, 64, 75), center, radius, width=2)
    elif player == 2:
        pygame.draw.circle(screen, WHITE_STONE_SHADOW, (center[0], center[1] + 2), radius)
        pygame.draw.circle(screen, WHITE_STONE, center, radius)
        pygame.draw.circle(screen, (197, 204, 218), center, radius, width=2)


def draw_pieces(screen, board_rect, board):
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if board[row][col] == 0:
                continue
            draw_piece(screen, cell_to_center(board_rect, row, col), board[row][col])


def draw_section(screen, rect, title, fonts, accent_color=INFO, alt=False):
    background = CARD_ALT_BG if alt else CARD_BG
    pygame.draw.rect(screen, background, rect, border_radius=18)
    pygame.draw.rect(screen, (78, 91, 116), rect, width=1, border_radius=18)
    pygame.draw.circle(screen, accent_color, (rect.left + 20, rect.top + 22), 6)
    draw_text(screen, fonts["subheading"], title, TEXT_PRIMARY, (rect.left + 34, rect.top + 10))


def draw_menu(screen, fonts, menu_buttons):
    screen.fill(APP_BG)

    header_rect = pygame.Rect(72, 44, WINDOW_WIDTH - 144, 132)
    draw_shadowed_rect(screen, header_rect, SIDEBAR_BG, radius=24)
    pygame.draw.rect(screen, (89, 104, 136), header_rect, width=2, border_radius=24)

    draw_text(screen, fonts["title"], "CARO AI SEARCH PROJECT", TEXT_PRIMARY, (header_rect.centerx, header_rect.top + 22), "midtop")
    draw_text(
        screen,
        fonts["body"],
        "Choose a difficulty level to launch the demo with a compact HUD, clearer AI turn feedback, and updated search metrics.",
        TEXT_SECONDARY,
        (header_rect.centerx, header_rect.top + 72),
        "midtop",
    )

    tip_rect = pygame.Rect(108, WINDOW_HEIGHT - 92, WINDOW_WIDTH - 216, 56)
    pygame.draw.rect(screen, CARD_BG, tip_rect, border_radius=16)
    pygame.draw.rect(screen, (74, 87, 110), tip_rect, width=1, border_radius=16)
    draw_text(
        screen,
        fonts["body"],
        "Tip: Level 3 now prioritizes direct wins, urgent blocks, and better move ordering.",
        TEXT_SECONDARY,
        tip_rect.center,
        "center",
    )

    for button in menu_buttons:
        button.draw(screen, fonts)


def draw_board_banner(screen, fonts, match_state, board_rect):
    banner_rect = get_board_banner_rect(board_rect)
    draw_shadowed_rect(screen, banner_rect, BANNER_BG, radius=18, shadow_offset=4)
    pygame.draw.rect(screen, (78, 91, 116), banner_rect, width=1, border_radius=18)

    if match_state["game_over"]:
        title = "Endgame Review"
        if match_state["winning_cells"]:
            message = f"{match_state['status_message']} The winning line remains highlighted on the board."
        else:
            message = match_state["status_message"]
    else:
        title = "Live Match Feed"
        message = match_state["status_message"]

    pygame.draw.circle(screen, get_status_color(match_state), (banner_rect.left + 18, banner_rect.top + 18), 6)
    draw_text(screen, fonts["subheading"], title, TEXT_PRIMARY, (banner_rect.left + 32, banner_rect.top + 8))
    draw_multiline_text(
        screen,
        fonts["body"],
        message,
        TEXT_SECONDARY,
        pygame.Rect(banner_rect.left + 18, banner_rect.top + 34, banner_rect.width - 36, banner_rect.height - 18),
        line_gap=3,
    )


def draw_sidebar(screen, fonts, match_state, panel_buttons):
    sidebar_rect = get_sidebar_rect()
    draw_shadowed_rect(screen, sidebar_rect, SIDEBAR_BG, radius=22)
    pygame.draw.rect(screen, (82, 95, 124), sidebar_rect, width=2, border_radius=22)

    inner_pad = 18
    section_gap = 14
    button_top = panel_buttons[0].rect.top if panel_buttons else sidebar_rect.bottom - 68

    overview_rect = pygame.Rect(sidebar_rect.left + inner_pad, sidebar_rect.top + inner_pad, sidebar_rect.width - inner_pad * 2, 156)
    draw_section(screen, overview_rect, "Match Overview", fonts, accent_color=get_status_color(match_state))

    status_pill = pygame.Rect(overview_rect.right - 140, overview_rect.top + 14, 122, 28)
    pygame.draw.rect(screen, get_status_color(match_state), status_pill, border_radius=14)
    draw_text(screen, fonts["small"], get_game_status(match_state), APP_BG, status_pill.center, "center")

    row_y = overview_rect.top + 48
    rows = [
        ("Difficulty", match_state["selected_level_label"], fonts["body"]),
        (
            "Turn state",
            get_turn_label(
                match_state["human_turn"],
                match_state["game_over"],
                match_state["ai_thinking"],
                match_state["winner"],
            ),
            fonts["body"],
        ),
        ("Latest board move", format_latest_board_move(match_state), fonts["body"]),
    ]

    for label, value, value_font in rows:
        draw_text(screen, fonts["small"], label, TEXT_MUTED, (overview_rect.left + 18, row_y))
        draw_text(screen, value_font, value, TEXT_PRIMARY, (overview_rect.left + 18, row_y + 16))
        row_y += 40

    metrics_rect = pygame.Rect(
        sidebar_rect.left + inner_pad,
        overview_rect.bottom + section_gap,
        sidebar_rect.width - inner_pad * 2,
        252,
    )
    draw_section(screen, metrics_rect, "AI Metrics • Latest Completed AI Move", fonts, accent_color=INFO)

    metric_rows = build_ai_metrics(match_state)
    start_y = metrics_rect.top + 48
    for index, (label, value) in enumerate(metric_rows):
        row_y = start_y + index * 24
        draw_text(screen, fonts["small"], label, TEXT_MUTED, (metrics_rect.left + 18, row_y))
        draw_text(screen, fonts["metric"], value, TEXT_PRIMARY, (metrics_rect.right - 18, row_y), "topright")

    controls_rect = pygame.Rect(
        sidebar_rect.left + inner_pad,
        metrics_rect.bottom + section_gap,
        sidebar_rect.width - inner_pad * 2,
        max(120, button_top - section_gap - (metrics_rect.bottom + section_gap)),
    )
    draw_section(screen, controls_rect, "Quick Controls", fonts, accent_color=SUCCESS, alt=True)

    legend_y = controls_rect.top + 56
    pygame.draw.circle(screen, BLACK_STONE, (controls_rect.left + 20, legend_y), 10)
    draw_text(screen, fonts["small"], "You (X)", TEXT_SECONDARY, (controls_rect.left + 38, legend_y - 9))
    pygame.draw.circle(screen, WHITE_STONE, (controls_rect.left + 112, legend_y), 10)
    pygame.draw.circle(screen, (197, 204, 218), (controls_rect.left + 112, legend_y), 10, width=1)
    draw_text(screen, fonts["small"], "AI (O)", TEXT_SECONDARY, (controls_rect.left + 130, legend_y - 9))

    helper_lines = [
        "• Click any empty cell to place X.",
        "• Press R to replay or ESC to return to the menu.",
    ]
    if match_state["game_over"]:
        if match_state["winning_cells"]:
            helper_lines.append("• The green line marks the winning sequence.")
        else:
            helper_lines.append("• The full board remains visible for result review.")
    else:
        helper_lines.append("• The board banner explains the live turn state.")

    text_y = controls_rect.top + 84
    for line in helper_lines:
        draw_text(screen, fonts["small"], line, TEXT_SECONDARY, (controls_rect.left + 18, text_y))
        text_y += 22

    for button in panel_buttons:
        button.draw(screen, fonts, enabled=not match_state["ai_thinking"])


def render_play_screen(screen, fonts, match_state, panel_buttons):
    board_rect = get_board_rect()
    screen.fill(APP_BG)
    draw_board_background(screen, board_rect)
    draw_last_move_highlight(screen, board_rect, match_state["last_move"])
    draw_hover_preview(screen, board_rect, match_state["hovered_cell"])
    draw_pieces(screen, board_rect, match_state["engine"].get_board())
    draw_winning_highlight(screen, board_rect, match_state["winning_cells"])
    draw_board_banner(screen, fonts, match_state, board_rect)
    draw_sidebar(screen, fonts, match_state, panel_buttons)


def handle_end_of_turn(match_state, row, col, player):
    match_state["last_move"] = (row, col, player)
    match_state["winning_cells"] = []

    if match_state["engine"].check_win(row, col):
        match_state["game_over"] = True
        match_state["winner"] = player
        match_state["winning_cells"] = match_state["engine"].get_winning_line(row, col)
        if player == 1:
            match_state["status_message"] = "You connected five in a row and won the match."
        else:
            match_state["status_message"] = "The AI connected five in a row and won the match."
        return

    if match_state["engine"].is_board_full():
        match_state["game_over"] = True
        match_state["winner"] = 0
        match_state["status_message"] = "The board is full and the match ends in a draw."


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Caro AI - Demo UI")
    clock = pygame.time.Clock()
    fonts = load_fonts()

    current_state = STATE_MENU
    menu_buttons = make_menu_buttons()
    panel_buttons = make_panel_buttons(get_sidebar_rect())
    match_state = None
    running = True

    while running:
        mouse_pos = pygame.mouse.get_pos()

        for button in menu_buttons:
            button.update_hover(mouse_pos)
        for button in panel_buttons:
            button.update_hover(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if current_state == STATE_PLAYING and match_state is not None:
                    if event.key == pygame.K_r and not match_state["ai_thinking"]:
                        match_state = create_match(match_state["selected_depth"], match_state["selected_level_label"])
                    elif event.key == pygame.K_ESCAPE:
                        current_state = STATE_MENU
                        match_state = None

            elif current_state == STATE_MENU:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for button in menu_buttons:
                        if button.contains(event.pos):
                            _, option = button.action
                            level_label = f"{option['tag']} • {option['label']}"
                            match_state = create_match(option["depth"], level_label)
                            current_state = STATE_PLAYING
                            break

            elif current_state == STATE_PLAYING and match_state is not None:
                board_rect = get_board_rect()

                if event.type == pygame.MOUSEMOTION:
                    hovered_cell = point_to_cell(board_rect, event.pos)
                    if (
                        hovered_cell
                        and match_state["human_turn"]
                        and not match_state["game_over"]
                        and not match_state["ai_thinking"]
                        and match_state["engine"].is_valid_move(*hovered_cell)
                    ):
                        match_state["hovered_cell"] = hovered_cell
                    else:
                        match_state["hovered_cell"] = None

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if not match_state["ai_thinking"]:
                        for button in panel_buttons:
                            if button.contains(event.pos):
                                if button.action == "replay":
                                    match_state = create_match(
                                        match_state["selected_depth"],
                                        match_state["selected_level_label"],
                                    )
                                elif button.action == "menu":
                                    current_state = STATE_MENU
                                    match_state = None
                                break

                    if current_state != STATE_PLAYING or match_state is None:
                        continue

                    if (
                        board_rect.collidepoint(event.pos)
                        and match_state["human_turn"]
                        and not match_state["game_over"]
                        and not match_state["ai_thinking"]
                    ):
                        cell = point_to_cell(board_rect, event.pos)
                        if cell and match_state["engine"].is_valid_move(*cell):
                            row, col = cell
                            match_state["engine"].make_move(row, col, 1)
                            match_state["hovered_cell"] = None
                            handle_end_of_turn(match_state, row, col, 1)
                            if not match_state["game_over"]:
                                match_state["human_turn"] = False
                                match_state["status_message"] = (
                                    f"You placed X at ({row}, {col}). Waiting for the AI response."
                                )

        if current_state == STATE_PLAYING and match_state is not None and not match_state["human_turn"] and not match_state["game_over"]:
            match_state["ai_thinking"] = True
            render_play_screen(screen, fonts, match_state, panel_buttons)
            pygame.display.flip()
            pygame.event.pump()

            move = match_state["ai_agent"].get_move(match_state["engine"])
            match_state["ai_thinking"] = False

            if move is None:
                match_state["game_over"] = True
                match_state["winner"] = 0
                match_state["status_message"] = "The AI has no valid move left. The match ends in a draw."
            else:
                row, col = move
                match_state["engine"].make_move(row, col, 2)
                match_state["status_message"] = f"The AI placed O at ({row}, {col}). Your turn."
                handle_end_of_turn(match_state, row, col, 2)
                if not match_state["game_over"]:
                    match_state["human_turn"] = True

        if current_state == STATE_MENU:
            draw_menu(screen, fonts, menu_buttons)
        elif current_state == STATE_PLAYING and match_state is not None:
            render_play_screen(screen, fonts, match_state, panel_buttons)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
