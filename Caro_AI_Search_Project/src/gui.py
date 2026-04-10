# src/gui.py
import pygame

from agents import AIAgent, RandomAgent
from engine import CaroEngine

# --- UI LAYOUT ---
BOARD_SIZE = 15
CELL_SIZE = 40
BOARD_PIXEL_SIZE = BOARD_SIZE * CELL_SIZE
HORIZONTAL_MARGIN = 28
VERTICAL_MARGIN = 22
CONTENT_GAP = 24
SIDEBAR_WIDTH = 396
WINDOW_WIDTH = HORIZONTAL_MARGIN * 2 + BOARD_PIXEL_SIZE + CONTENT_GAP + SIDEBAR_WIDTH
WINDOW_HEIGHT = 760
FPS = 60

# --- COLOR PALETTE ---
APP_BG = (18, 23, 34)
BOARD_PANEL = (225, 204, 164)
BOARD_GRID = (92, 66, 38)
BOARD_OUTLINE = (141, 104, 66)
SIDEBAR_BG = (28, 35, 49)
CARD_BG = (39, 47, 63)
CARD_ALT_BG = (47, 56, 75)
SUBCARD_BG = (32, 40, 55)
TEXT_PRIMARY = (239, 243, 250)
TEXT_SECONDARY = (172, 182, 201)
TEXT_MUTED = (144, 156, 179)
ACCENT = (255, 166, 77)
ACCENT_HOVER = (255, 186, 112)
SUCCESS = (83, 205, 126)
DANGER = (255, 107, 107)
INFO = (107, 179, 255)
BUTTON_SECONDARY = (75, 89, 115)
BUTTON_SECONDARY_HOVER = (93, 109, 140)
BUTTON_ACTIVE = (70, 125, 207)
BUTTON_ACTIVE_HOVER = (91, 145, 227)
BLACK_STONE = (26, 28, 35)
WHITE_STONE = (244, 246, 251)
WHITE_STONE_SHADOW = (184, 191, 206)
HOVER_BLACK = (56, 63, 78, 130)
HOVER_WHITE = (244, 246, 251, 130)
HOVER_WHITE_BORDER = (205, 213, 228, 175)
LAST_MOVE_HIGHLIGHT = (255, 214, 102)
WIN_LINE = (88, 231, 156)
WIN_LINE_SOFT = (88, 231, 156, 96)
BANNER_BG = (31, 39, 54)
BUTTON_CLUSTER_BG = (33, 42, 58)

# --- STATE DEFINITIONS ---
STATE_MENU = "MENU"
STATE_PLAYING = "PLAYING"
MODE_HUMAN_VS_AI = "HUMAN_VS_AI"
MODE_AI_VS_AI = "AI_VS_AI"
AGENT_TYPE_AI = "ai"
AGENT_TYPE_RANDOM = "random"

BOT_TYPE_OPTIONS = [
    {"label": "Search AI", "value": AGENT_TYPE_AI, "subtitle": "Uses level"},
    {"label": "Random bot", "value": AGENT_TYPE_RANDOM, "subtitle": "No search"},
]

LEVEL_OPTIONS = [
    {
        "label": "Easy",
        "depth": 1,
        "tag": "Shallow",
        "description": "Shallow search, may use random fallback.",
    },
    {
        "label": "Medium",
        "depth": 2,
        "tag": "Balanced",
        "description": "Balanced search depth.",
    },
    {
        "label": "Hard",
        "depth": 3,
        "tag": "Deepest",
        "description": "Strongest search depth.",
    },
]


class Button:
    def __init__(self, rect, title, action, subtitle="", variant="secondary", selected=False):
        self.rect = pygame.Rect(rect)
        self.title = title
        self.subtitle = subtitle
        self.action = action
        self.variant = variant
        self.selected = selected
        self.is_hovered = False

    def update_hover(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        return self.is_hovered

    def contains(self, pos):
        return self.rect.collidepoint(pos)

    def draw(self, screen, fonts, enabled=True):
        fill_color, border_color = self._get_colors(enabled)
        pygame.draw.rect(screen, fill_color, self.rect, border_radius=12)
        pygame.draw.rect(screen, border_color, self.rect, width=2, border_radius=12)

        title_color = TEXT_PRIMARY if enabled else TEXT_SECONDARY
        title_surf = fonts["button"].render(self.title, True, title_color)

        if self.subtitle:
            subtitle_surf = fonts["small"].render(self.subtitle, True, title_color)
            total_height = title_surf.get_height() + 3 + subtitle_surf.get_height()
            top_y = self.rect.centery - total_height // 2
            title_rect = title_surf.get_rect(center=(self.rect.centerx, top_y + title_surf.get_height() // 2))
            subtitle_rect = subtitle_surf.get_rect(
                center=(self.rect.centerx, title_rect.bottom + 2 + subtitle_surf.get_height() // 2)
            )
            screen.blit(title_surf, title_rect)
            screen.blit(subtitle_surf, subtitle_rect)
            return

        title_rect = title_surf.get_rect(center=self.rect.center)
        screen.blit(title_surf, title_rect)

    def _get_colors(self, enabled):
        if not enabled:
            return (78, 85, 96), (102, 108, 120)

        if self.selected:
            if self.is_hovered:
                return BUTTON_ACTIVE_HOVER, (175, 214, 255)
            return BUTTON_ACTIVE, (156, 198, 255)

        if self.variant == "primary":
            if self.is_hovered:
                return ACCENT_HOVER, (255, 217, 169)
            return ACCENT, (255, 207, 154)

        if self.is_hovered:
            return BUTTON_SECONDARY_HOVER, (141, 160, 193)
        return BUTTON_SECONDARY, (122, 139, 168)


class PanelButton(Button):
    pass


def load_fonts():
    return {
        "title": pygame.font.SysFont("arial", 30, bold=True),
        "heading": pygame.font.SysFont("arial", 20, bold=True),
        "subheading": pygame.font.SysFont("arial", 16, bold=True),
        "body": pygame.font.SysFont("arial", 14),
        "small": pygame.font.SysFont("arial", 12),
        "small_bold": pygame.font.SysFont("arial", 12, bold=True),
        "button": pygame.font.SysFont("arial", 16, bold=True),
        "metric": pygame.font.SysFont("arial", 12, bold=True),
        "overlay": pygame.font.SysFont("arial", 25, bold=True),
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
    return pygame.Rect(
        board_rect.left,
        board_rect.bottom + 14,
        board_rect.width,
        WINDOW_HEIGHT - board_rect.bottom - 14 - VERTICAL_MARGIN,
    )


def get_level_option(depth):
    for option in LEVEL_OPTIONS:
        if option["depth"] == depth:
            return option
    return LEVEL_OPTIONS[-1]


def get_level_title(depth):
    option = get_level_option(depth)
    return f"{option['tag']} • {option['label']}"


def player_symbol(player):
    return "X" if player == 1 else "O"


def get_stone_name(player):
    return "Black" if player == 1 else "White"


def build_human_spec():
    return {
        "type": "human",
        "label": "Human",
        "depth": None,
        "level_label": None,
        "tag": None,
    }


def build_ai_spec(label, depth):
    option = get_level_option(depth)
    return {
        "type": AGENT_TYPE_AI,
        "label": label,
        "depth": option["depth"],
        "level_label": option["label"],
        "tag": option["tag"],
    }



def build_random_spec(label):
    return {
        "type": AGENT_TYPE_RANDOM,
        "label": label,
        "depth": 0,
        "level_label": "Random",
        "tag": "Random",
    }



def build_bot_spec(label, agent_type, depth):
    if agent_type == AGENT_TYPE_RANDOM:
        return build_random_spec(label)
    return build_ai_spec(label, depth)



def is_automated_player(player_spec):
    return player_spec["type"] in (AGENT_TYPE_AI, AGENT_TYPE_RANDOM)



def get_bot_setup_label(agent_type, depth):
    if agent_type == AGENT_TYPE_RANDOM:
        return "Random bot"
    return f"Search AI • {get_level_option(depth)['label']}"



def format_player_identity(player_spec, player=None, include_level=True):
    label = player_spec["label"]
    if player_spec["type"] != "human" and include_level and player_spec.get("level_label"):
        label = f"{label} • {player_spec['level_label']}"
    if player is not None:
        label = f"{label} • {get_stone_name(player)}"
    return label


def get_player_setup_label(player_spec):
    if player_spec["type"] == "human":
        return "Human player"
    if player_spec["type"] == AGENT_TYPE_RANDOM:
        return "Random bot"
    return f"Search AI • {player_spec['level_label']}"



def build_menu_state():
    return {
        "match_mode": MODE_HUMAN_VS_AI,
        "human_starts": True,
        "human_ai_depth": 3,
        "ai_a_type": AGENT_TYPE_AI,
        "ai_a_depth": 3,
        "ai_b_type": AGENT_TYPE_AI,
        "ai_b_depth": 2,
        "ai_starter": "A",
    }



def build_match_config(menu_state):
    if menu_state["match_mode"] == MODE_HUMAN_VS_AI:
        human_spec = build_human_spec()
        ai_spec = build_ai_spec("AI", menu_state["human_ai_depth"])

        if menu_state["human_starts"]:
            players = {1: human_spec, 2: ai_spec}
        else:
            players = {1: ai_spec, 2: human_spec}

        return {
            "match_mode": MODE_HUMAN_VS_AI,
            "match_label": f"Human vs AI • {ai_spec['level_label']}",
            "players": players,
        }

    ai_a_spec = build_bot_spec("AI A", menu_state["ai_a_type"], menu_state["ai_a_depth"])
    ai_b_spec = build_bot_spec("AI B", menu_state["ai_b_type"], menu_state["ai_b_depth"])

    if menu_state["ai_starter"] == "A":
        players = {1: ai_a_spec, 2: ai_b_spec}
    else:
        players = {1: ai_b_spec, 2: ai_a_spec}

    return {
        "match_mode": MODE_AI_VS_AI,
        "match_label": "AI vs AI",
        "players": players,
    }



def build_opening_message(config):
    starter = format_player_identity(config["players"][1], 1, include_level=False)
    if config["players"][1]["type"] == "human":
        return f"{starter} starts. Click an empty cell to place the first stone."
    return f"{starter} starts. The opening move is about to begin."



def create_match(config):
    players = {}
    for player_number, spec in config["players"].items():
        player_state = dict(spec)
        if spec["type"] == AGENT_TYPE_AI:
            player_state["agent"] = AIAgent(player=player_number, depth=spec["depth"])
        elif spec["type"] == AGENT_TYPE_RANDOM:
            player_state["agent"] = RandomAgent(player=player_number)
        else:
            player_state["agent"] = None
        players[player_number] = player_state

    return {
        "engine": CaroEngine(BOARD_SIZE),
        "config": config,
        "players": players,
        "match_mode": config["match_mode"],
        "match_label": config["match_label"],
        "current_player": 1,
        "thinking_player": 0,
        "game_over": False,
        "winner": 0,
        "last_move": None,
        "winning_cells": [],
        "hovered_cell": None,
        "status_message": build_opening_message(config),
        "moves_played": 0,
    }


def draw_text(screen, font, text, color, position, align="topleft"):
    surf = font.render(text, True, color)
    rect = surf.get_rect()
    setattr(rect, align, position)
    screen.blit(surf, rect)
    return rect


def wrap_text_lines(font, text, max_width):
    words = text.split()
    if not words:
        return []

    lines = []
    current_line = ""
    for word in words:
        test_line = word if not current_line else f"{current_line} {word}"
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return lines


def draw_wrapped_text(screen, font, text, color, rect, line_gap=2, max_lines=None):
    lines = wrap_text_lines(font, text, rect.width)
    if max_lines is not None:
        lines = lines[:max_lines]

    y = rect.top
    for line in lines:
        surf = font.render(line, True, color)
        if y + surf.get_height() > rect.bottom:
            break
        screen.blit(surf, (rect.left, y))
        y += surf.get_height() + line_gap

    return y - rect.top



def measure_wrapped_text_height(font, text, max_width, line_gap=2, max_lines=None):
    lines = wrap_text_lines(font, text, max_width)
    if max_lines is not None:
        lines = lines[:max_lines]
    if not lines:
        return 0
    return len(lines) * font.get_linesize() + max(0, len(lines) - 1) * line_gap



def layout_button_grid(area_rect, item_count, min_width, max_width, button_height, gap_x=10, gap_y=10):
    if item_count <= 0:
        return [], 0

    max_columns = min(item_count, max(1, (area_rect.width + gap_x) // (min_width + gap_x)))
    columns = max_columns
    while columns > 1:
        candidate_width = (area_rect.width - gap_x * (columns - 1)) // columns
        if candidate_width >= min_width:
            break
        columns -= 1

    button_width = min(max_width, (area_rect.width - gap_x * (columns - 1)) // columns)
    rects = []
    row_count = (item_count + columns - 1) // columns

    for index in range(item_count):
        row = index // columns
        col = index % columns
        items_in_row = min(columns, item_count - row * columns)
        row_width = items_in_row * button_width + (items_in_row - 1) * gap_x
        row_left = area_rect.left + (area_rect.width - row_width) // 2
        x = row_left + col * (button_width + gap_x)
        y = area_rect.top + row * (button_height + gap_y)
        rects.append(pygame.Rect(x, y, button_width, button_height))

    total_height = row_count * button_height + max(0, row_count - 1) * gap_y
    return rects, total_height


def format_move(move):
    if not move:
        return "—"
    row, col = move
    return f"{row}, {col}"


def format_metric(value, suffix=""):
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.2f}{suffix}"
    return f"{value}{suffix}"


def is_human_turn(match_state):
    if match_state["game_over"] or match_state["thinking_player"]:
        return False
    return match_state["players"][match_state["current_player"]]["type"] == "human"


def get_game_status(match_state):
    if match_state["game_over"]:
        return "Finished"
    if match_state["thinking_player"]:
        return "Thinking"
    return "Live"


def get_status_color(match_state):
    if match_state["game_over"] and match_state["winner"] == 0:
        return INFO
    if match_state["game_over"]:
        return SUCCESS
    if match_state["thinking_player"]:
        return ACCENT
    return SUCCESS

def get_turn_label(match_state):
    if match_state["game_over"]:
        if match_state["winner"] == 0:
            return "Draw"
        return f"{format_player_identity(match_state['players'][match_state['winner']], match_state['winner'], include_level=False)} wins"

    current_player = match_state["current_player"]
    current_spec = match_state["players"][current_player]
    if match_state["thinking_player"] == current_player and is_automated_player(current_spec):
        return f"{format_player_identity(current_spec, current_player, include_level=False)} choosing move"
    return f"{format_player_identity(current_spec, current_player, include_level=False)} to move"



def format_latest_board_move(match_state):
    if not match_state["last_move"]:
        return "—"
    row, col, player = match_state["last_move"]
    player_spec = match_state["players"][player]
    return f"{format_player_identity(player_spec, player, include_level=False)} @ {row}, {col}"



def get_ai_state_label(match_state, player):
    if match_state["game_over"]:
        return "Done"
    if match_state["thinking_player"] == player:
        return "Thinking"
    if match_state["current_player"] == player:
        return "Up next"
    if match_state["last_move"] and match_state["last_move"][2] == player:
        return "Moved"
    return "Ready"



def build_ai_metric_cards(match_state):
    cards = []
    for player in (1, 2):
        player_state = match_state["players"][player]
        if not is_automated_player(player_state):
            continue

        stats = dict(getattr(player_state["agent"], "last_move_stats", {}) or {})
        search_depth = stats.get("search_depth")
        if search_depth is None and player_state["type"] == AGENT_TYPE_AI:
            search_depth = player_state.get("depth")

        cards.append(
            {
                "player": player,
                "title": player_state["label"],
                "rows": [
                    ("Setup", get_player_setup_label(player_state)),
                    ("State", get_ai_state_label(match_state, player)),
                    ("Time", format_metric(stats.get("elapsed_ms"), " ms")),
                    ("Nodes", format_metric(stats.get("nodes_visited"))),
                    ("Depth", "Random" if player_state["type"] == AGENT_TYPE_RANDOM else format_metric(search_depth)),
                ],
            }
        )
    return cards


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
    pygame.draw.rect(shadow_surface, (0, 0, 0, 46), shadow_surface.get_rect(), border_radius=radius)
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
        pygame.draw.circle(screen, BOARD_GRID, cell_to_center(board_rect, row, col), 4)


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
        pygame.draw.line(overlay, WIN_LINE_SOFT, start, end, 7)
    screen.blit(overlay, (0, 0))

    for row, col in winning_cells:
        highlight_rect = pygame.Rect(
            board_rect.left + col * CELL_SIZE + 5,
            board_rect.top + row * CELL_SIZE + 5,
            CELL_SIZE - 10,
            CELL_SIZE - 10,
        )
        pygame.draw.rect(screen, WIN_LINE, highlight_rect, width=2, border_radius=9)


def draw_hover_preview(screen, board_rect, match_state):
    if not match_state["hovered_cell"] or not is_human_turn(match_state):
        return

    row, col = match_state["hovered_cell"]
    preview_surface = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
    center = (CELL_SIZE // 2, CELL_SIZE // 2)
    radius = CELL_SIZE // 2 - 6

    if match_state["current_player"] == 1:
        pygame.draw.circle(preview_surface, HOVER_BLACK, center, radius)
        pygame.draw.circle(preview_surface, (84, 90, 106, 155), center, radius, width=2)
    else:
        pygame.draw.circle(preview_surface, HOVER_WHITE, center, radius)
        pygame.draw.circle(preview_surface, HOVER_WHITE_BORDER, center, radius, width=2)

    top_left = (board_rect.left + col * CELL_SIZE, board_rect.top + row * CELL_SIZE)
    screen.blit(preview_surface, top_left)


def draw_stone_marker(screen, center, player, radius, shadow_offset=2):
    border_width = 1 if radius <= 11 else 2
    if player == 1:
        pygame.draw.circle(screen, (0, 0, 0), (center[0], center[1] + shadow_offset), radius)
        pygame.draw.circle(screen, BLACK_STONE, center, radius)
        pygame.draw.circle(screen, (60, 64, 75), center, radius, width=border_width)
    else:
        pygame.draw.circle(screen, WHITE_STONE_SHADOW, (center[0], center[1] + shadow_offset), radius)
        pygame.draw.circle(screen, WHITE_STONE, center, radius)
        pygame.draw.circle(screen, (197, 204, 218), center, radius, width=border_width)



def draw_piece(screen, center, player):
    draw_stone_marker(screen, center, player, CELL_SIZE // 2 - 6)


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
    pygame.draw.circle(screen, accent_color, (rect.left + 18, rect.top + 18), 6)
    draw_text(screen, fonts["subheading"], title, TEXT_PRIMARY, (rect.left + 30, rect.top + 9))


def draw_detail_row(screen, fonts, rect, top, label, value, value_color=TEXT_PRIMARY, label_width=84, max_lines=2):
    label_x = rect.left + 18
    value_x = label_x + label_width
    draw_text(screen, fonts["small"], label, TEXT_MUTED, (label_x, top + 1))
    value_rect = pygame.Rect(value_x, top, rect.right - 18 - value_x, 34)
    used_height = draw_wrapped_text(
        screen,
        fonts["small_bold"],
        value,
        value_color,
        value_rect,
        line_gap=1,
        max_lines=max_lines,
    )
    row_height = max(used_height, fonts["small_bold"].get_linesize())
    return top + row_height + 10



def draw_player_summary_row(screen, fonts, rect, top, player, title, subtitle):
    row_rect = pygame.Rect(rect.left + 12, top, rect.width - 24, 44)
    pygame.draw.rect(screen, SUBCARD_BG, row_rect, border_radius=14)
    pygame.draw.rect(screen, (70, 83, 108), row_rect, width=1, border_radius=14)

    draw_stone_marker(screen, (row_rect.left + 22, row_rect.centery), player, 10, shadow_offset=1)
    text_left = row_rect.left + 40
    draw_text(screen, fonts["small"], get_stone_name(player), TEXT_MUTED, (text_left, row_rect.top + 7))
    draw_text(screen, fonts["small_bold"], title, TEXT_PRIMARY, (text_left, row_rect.top + 19))
    draw_text(screen, fonts["small"], subtitle, TEXT_SECONDARY, (text_left, row_rect.top + 30))
    return row_rect.bottom + 8



def estimate_detail_row_height(fonts, width, value, label_width=84, max_lines=2):
    value_width = width - 36 - label_width
    used_height = measure_wrapped_text_height(fonts["small_bold"], value, value_width, line_gap=1, max_lines=max_lines)
    return max(used_height, fonts["small_bold"].get_linesize()) + 10



def estimate_detail_section_height(fonts, width, rows, start_y, bottom_pad, label_width=84, max_lines=2):
    row_y = start_y
    for _label, value in rows:
        row_y += estimate_detail_row_height(fonts, width, value, label_width=label_width, max_lines=max_lines)
    return row_y + bottom_pad



def build_control_lines(match_state):
    control_lines = []
    if match_state["match_mode"] == MODE_HUMAN_VS_AI:
        control_lines.append("• Click any empty cell only on the human turn.")
    else:
        control_lines.append("• Both bots keep playing automatically until the match ends.")

    control_lines.append("• Press R to replay the same setup.")
    control_lines.append("• Press Esc to go back to the menu.")
    if match_state["game_over"] and match_state["winning_cells"]:
        control_lines.append("• The green highlight marks the winning five.")
    return control_lines



def estimate_controls_section_height(fonts, width, control_lines, button_height):
    text_height = 0
    for index, line in enumerate(control_lines):
        text_height += max(
            measure_wrapped_text_height(fonts["small"], line, width - 32, line_gap=1, max_lines=2),
            fonts["small"].get_linesize(),
        )
        if index < len(control_lines) - 1:
            text_height += 4
    return 42 + text_height + 10 + button_height + 14



def position_panel_buttons(panel_buttons, area_rect, gap=10, horizontal_pad=10):
    if len(panel_buttons) < 2:
        return

    button_height = panel_buttons[0].rect.height
    button_width = (area_rect.width - horizontal_pad * 2 - gap) // 2
    button_left = area_rect.left + horizontal_pad
    button_top = area_rect.top + max(0, (area_rect.height - button_height) // 2)

    panel_buttons[0].rect = pygame.Rect(button_left, button_top, button_width, button_height)
    panel_buttons[1].rect = pygame.Rect(button_left + button_width + gap, button_top, button_width, button_height)



def draw_ai_metric_card(screen, fonts, rect, card):
    pygame.draw.rect(screen, SUBCARD_BG, rect, border_radius=16)
    pygame.draw.rect(screen, (70, 83, 108), rect, width=1, border_radius=16)
    draw_stone_marker(screen, (rect.left + 22, rect.top + 19), card["player"], 9, shadow_offset=1)
    draw_text(screen, fonts["small_bold"], card["title"], TEXT_PRIMARY, (rect.left + 38, rect.top + 10))

    label_x = rect.left + 16
    value_x = rect.left + 88
    row_y = rect.top + 34
    for label, value in card["rows"]:
        draw_text(screen, fonts["small"], label, TEXT_MUTED, (label_x, row_y))
        draw_text(screen, fonts["metric"], value, TEXT_PRIMARY, (value_x, row_y))
        row_y += 13



def estimate_metrics_section_height(match_state, card_height=96, card_gap=8, top_pad=42, bottom_pad=12):
    card_count = len(build_ai_metric_cards(match_state))
    if card_count == 0:
        return 92
    return top_pad + card_count * card_height + (card_count - 1) * card_gap + bottom_pad

def make_panel_buttons(sidebar_rect):
    button_height = 44
    outer_pad = 16
    gap = 10
    button_width = (sidebar_rect.width - outer_pad * 2 - gap) // 2
    bottom = sidebar_rect.bottom - outer_pad - button_height
    left = sidebar_rect.left + outer_pad
    return [
        PanelButton(
            rect=(left, bottom, button_width, button_height),
            title="Replay (R)",
            action="replay",
            variant="primary",
        ),
        PanelButton(
            rect=(left + button_width + gap, bottom, button_width, button_height),
            title="Menu (Esc)",
            action="menu",
            variant="secondary",
        ),
    ]

def estimate_menu_info_card_height(fonts, width, lines):
    total_height = 42
    for line in lines:
        used_height = measure_wrapped_text_height(fonts["small"], line, width - 28, line_gap=1, max_lines=2)
        total_height += max(used_height, fonts["small"].get_linesize()) + 6
    return total_height + 8



def build_menu_layout(menu_state, fonts):
    header_rect = pygame.Rect(48, 32, WINDOW_WIDTH - 96, 76)
    body_rect = pygame.Rect(48, 124, WINDOW_WIDTH - 96, WINDOW_HEIGHT - 172)
    panel_gap = 18
    info_width = max(250, min(296, int(body_rect.width * 0.28)))
    settings_rect = pygame.Rect(body_rect.left, body_rect.top, body_rect.width - info_width - panel_gap, body_rect.height)
    info_rect = pygame.Rect(settings_rect.right + panel_gap, body_rect.top, info_width, body_rect.height)

    buttons = []
    groups = []
    info_cards = []

    inner_pad = 20
    content_left = settings_rect.left + inner_pad
    content_width = settings_rect.width - inner_pad * 2
    current_y = settings_rect.top + 50

    def add_button_row(items, top, min_width, max_width, button_height, gap_x=10, gap_y=10):
        rects, total_height = layout_button_grid(
            pygame.Rect(content_left, top, content_width, 0),
            len(items),
            min_width,
            max_width,
            button_height,
            gap_x=gap_x,
            gap_y=gap_y,
        )
        for item, rect in zip(items, rects):
            buttons.append(
                Button(
                    rect=rect,
                    title=item["title"],
                    subtitle=item.get("subtitle", ""),
                    action=item["action"],
                    variant=item.get("variant", "secondary"),
                    selected=item.get("selected", False),
                )
            )
        return top + total_height

    def add_group(title, hint, rows):
        nonlocal current_y
        title_pos = (content_left, current_y)
        hint_height = measure_wrapped_text_height(fonts["small"], hint, content_width, line_gap=1, max_lines=2)
        hint_rect = pygame.Rect(
            content_left,
            current_y + fonts["subheading"].get_linesize() + 2,
            content_width,
            max(hint_height, fonts["small"].get_linesize()),
        )
        groups.append({"title": title, "title_pos": title_pos, "hint": hint, "hint_rect": hint_rect})

        row_y = hint_rect.bottom + 8
        for row_index, row in enumerate(rows):
            row_y = add_button_row(
                row["items"],
                row_y,
                row["min_width"],
                row["max_width"],
                row["button_height"],
                gap_x=row.get("gap_x", 10),
                gap_y=row.get("gap_y", 10),
            )
            if row_index < len(rows) - 1:
                row_y += row.get("after_gap", 8)

        current_y = row_y + 12

    mode_items = [
        {
            "title": "Human vs AI",
            "action": ("set_mode", MODE_HUMAN_VS_AI),
            "selected": menu_state["match_mode"] == MODE_HUMAN_VS_AI,
        },
        {
            "title": "AI vs AI",
            "action": ("set_mode", MODE_AI_VS_AI),
            "selected": menu_state["match_mode"] == MODE_AI_VS_AI,
        },
    ]
    add_group("Mode", "Choose the match type.", [{"items": mode_items, "min_width": 190, "max_width": 260, "button_height": 42}])

    if menu_state["match_mode"] == MODE_HUMAN_VS_AI:
        add_group(
            "First move",
            "X moves first.",
            [
                {
                    "items": [
                        {
                            "title": "Human",
                            "subtitle": "Moves first",
                            "action": ("set_human_starts", True),
                            "selected": menu_state["human_starts"],
                        },
                        {
                            "title": "AI",
                            "subtitle": "Moves first",
                            "action": ("set_human_starts", False),
                            "selected": not menu_state["human_starts"],
                        },
                    ],
                    "min_width": 190,
                    "max_width": 260,
                    "button_height": 42,
                }
            ],
        )
        add_group(
            "AI level",
            f"Current: {get_level_option(menu_state['human_ai_depth'])['label']} search.",
            [
                {
                    "items": [
                        {
                            "title": option["label"],
                            "subtitle": option["tag"],
                            "action": ("set_human_ai_depth", option["depth"]),
                            "selected": menu_state["human_ai_depth"] == option["depth"],
                        }
                        for option in LEVEL_OPTIONS
                    ],
                    "min_width": 120,
                    "max_width": 180,
                    "button_height": 46,
                    "gap_x": 8,
                }
            ],
        )
    else:
        add_group(
            "First move",
            "X moves first.",
            [
                {
                    "items": [
                        {
                            "title": "AI A",
                            "subtitle": "Moves first",
                            "action": ("set_ai_starter", "A"),
                            "selected": menu_state["ai_starter"] == "A",
                        },
                        {
                            "title": "AI B",
                            "subtitle": "Moves first",
                            "action": ("set_ai_starter", "B"),
                            "selected": menu_state["ai_starter"] == "B",
                        },
                    ],
                    "min_width": 190,
                    "max_width": 260,
                    "button_height": 42,
                }
            ],
        )

        for bot_key, title, type_action, depth_action in [
            ("ai_a", "AI A bot", "set_ai_a_type", "set_ai_a_depth"),
            ("ai_b", "AI B bot", "set_ai_b_type", "set_ai_b_depth"),
        ]:
            agent_type = menu_state[f"{bot_key}_type"]
            depth = menu_state[f"{bot_key}_depth"]
            rows = [
                {
                    "items": [
                        {
                            "title": option["label"],
                            "subtitle": option["subtitle"],
                            "action": (type_action, option["value"]),
                            "selected": agent_type == option["value"],
                        }
                        for option in BOT_TYPE_OPTIONS
                    ],
                    "min_width": 190,
                    "max_width": 260,
                    "button_height": 42,
                    "after_gap": 8,
                }
            ]
            if agent_type == AGENT_TYPE_AI:
                rows.append(
                    {
                        "items": [
                            {
                                "title": option["label"],
                                "subtitle": option["tag"],
                                "action": (depth_action, option["depth"]),
                                "selected": depth == option["depth"],
                            }
                            for option in LEVEL_OPTIONS
                        ],
                        "min_width": 120,
                        "max_width": 180,
                        "button_height": 46,
                        "gap_x": 8,
                    }
                )

            add_group(title, f"Current: {get_bot_setup_label(agent_type, depth)}.", rows)

    start_rect = pygame.Rect(content_left, settings_rect.bottom - inner_pad - 44, content_width, 44)
    buttons.append(Button(rect=start_rect, title="Start Match", action=("start_match", None), variant="primary"))

    notes_lines = [
        "X moves first.",
        "Search AI uses level buttons.",
        "Random bot skips search depth.",
    ]
    if menu_state["match_mode"] == MODE_AI_VS_AI:
        notes_lines[2] = "AI A and AI B can each use Random bot."

    cards_data = [
        {"title": "Setup notes", "lines": notes_lines, "accent_color": ACCENT},
        {"title": "Current setup", "lines": get_menu_summary_lines(menu_state), "accent_color": SUCCESS},
        {
            "title": "Controls",
            "lines": ["Replay keeps the current setup.", "Esc returns to the menu.", "AI vs AI starts automatically."],
            "accent_color": INFO,
        },
    ]

    card_y = info_rect.top + 50
    card_width = info_rect.width - 28
    for card in cards_data:
        card_height = estimate_menu_info_card_height(fonts, card_width, card["lines"])
        info_cards.append(
            {
                "rect": pygame.Rect(info_rect.left + 14, card_y, card_width, card_height),
                "title": card["title"],
                "lines": card["lines"],
                "accent_color": card["accent_color"],
            }
        )
        card_y += card_height + 12

    return {
        "header_rect": header_rect,
        "settings_rect": settings_rect,
        "info_rect": info_rect,
        "groups": groups,
        "info_cards": info_cards,
        "buttons": buttons,
    }



def get_menu_summary_lines(menu_state):
    config = build_match_config(menu_state)
    lines = [
        f"P1 • {get_stone_name(1)}: {format_player_identity(config['players'][1], include_level=True)}",
        f"P2 • {get_stone_name(2)}: {format_player_identity(config['players'][2], include_level=True)}",
    ]

    if menu_state["match_mode"] == MODE_HUMAN_VS_AI:
        lines.append("Flow: You play only on your turn.")
    else:
        lines.append("Flow: Both bots play automatically.")
    return lines



def draw_menu_info_card(screen, fonts, rect, title, lines, accent_color=INFO):
    pygame.draw.rect(screen, CARD_BG, rect, border_radius=16)
    pygame.draw.rect(screen, (74, 87, 110), rect, width=1, border_radius=16)
    pygame.draw.circle(screen, accent_color, (rect.left + 14, rect.top + 16), 5)
    draw_text(screen, fonts["small_bold"], title, TEXT_PRIMARY, (rect.left + 26, rect.top + 8))

    text_y = rect.top + 30
    for line in lines:
        used_height = draw_wrapped_text(
            screen,
            fonts["small"],
            line,
            TEXT_SECONDARY,
            pygame.Rect(rect.left + 14, text_y, rect.width - 28, 40),
            line_gap=1,
            max_lines=2,
        )
        text_y += max(used_height, fonts["small"].get_linesize()) + 6



def draw_menu(screen, fonts, menu_view):
    screen.fill(APP_BG)

    header_rect = menu_view["header_rect"]
    settings_rect = menu_view["settings_rect"]
    info_rect = menu_view["info_rect"]

    draw_shadowed_rect(screen, header_rect, SIDEBAR_BG, radius=24)
    pygame.draw.rect(screen, (89, 104, 136), header_rect, width=2, border_radius=24)
    draw_text(screen, fonts["title"], "CARO AI SEARCH", TEXT_PRIMARY, (header_rect.left + 24, header_rect.top + 14))
    draw_text(screen, fonts["body"], "Flexible setup for search AI and random bots.", TEXT_SECONDARY, (header_rect.left + 26, header_rect.top + 46))

    draw_shadowed_rect(screen, settings_rect, SIDEBAR_BG, radius=22)
    pygame.draw.rect(screen, (82, 95, 124), settings_rect, width=2, border_radius=22)
    draw_text(screen, fonts["heading"], "Match Setup", TEXT_PRIMARY, (settings_rect.left + 20, settings_rect.top + 16))

    for group in menu_view["groups"]:
        draw_text(screen, fonts["subheading"], group["title"], TEXT_PRIMARY, group["title_pos"])
        draw_wrapped_text(screen, fonts["small"], group["hint"], TEXT_SECONDARY, group["hint_rect"], line_gap=1, max_lines=2)

    draw_shadowed_rect(screen, info_rect, SIDEBAR_BG, radius=22)
    pygame.draw.rect(screen, (82, 95, 124), info_rect, width=2, border_radius=22)
    draw_text(screen, fonts["heading"], "Quick Guide", TEXT_PRIMARY, (info_rect.left + 18, info_rect.top + 16))

    for card in menu_view["info_cards"]:
        draw_menu_info_card(screen, fonts, card["rect"], card["title"], card["lines"], accent_color=card["accent_color"])

    for button in menu_view["buttons"]:
        button.draw(screen, fonts)


def draw_board_banner(screen, fonts, match_state, board_rect):
    banner_rect = get_board_banner_rect(board_rect)
    draw_shadowed_rect(screen, banner_rect, BANNER_BG, radius=18, shadow_offset=4)
    pygame.draw.rect(screen, (78, 91, 116), banner_rect, width=1, border_radius=18)

    moves_badge = pygame.Rect(banner_rect.right - 90, banner_rect.top + 12, 72, 24)
    pygame.draw.rect(screen, CARD_ALT_BG, moves_badge, border_radius=12)
    pygame.draw.rect(screen, (78, 91, 116), moves_badge, width=1, border_radius=12)

    pygame.draw.circle(screen, get_status_color(match_state), (banner_rect.left + 20, banner_rect.top + 20), 6)
    draw_text(screen, fonts["small_bold"], match_state["match_label"], TEXT_PRIMARY, (banner_rect.left + 34, banner_rect.top + 10))
    draw_text(screen, fonts["small"], f"Moves {match_state['moves_played']}", TEXT_SECONDARY, moves_badge.center, "center")

    turn_rect = draw_text(screen, fonts["body"], get_turn_label(match_state), TEXT_PRIMARY, (banner_rect.left + 18, banner_rect.top + 38))
    message_rect = pygame.Rect(
        banner_rect.left + 18,
        turn_rect.bottom + 6,
        banner_rect.width - 36,
        banner_rect.bottom - turn_rect.bottom - 14,
    )
    draw_wrapped_text(
        screen,
        fonts["small"],
        match_state["status_message"],
        TEXT_SECONDARY,
        message_rect,
        line_gap=2,
        max_lines=2,
    )


def draw_sidebar(screen, fonts, match_state, panel_buttons):
    sidebar_rect = get_sidebar_rect()
    draw_shadowed_rect(screen, sidebar_rect, SIDEBAR_BG, radius=22)
    pygame.draw.rect(screen, (82, 95, 124), sidebar_rect, width=2, border_radius=22)

    inner_pad = 20
    section_gap = 16
    button_gap = 18
    section_width = sidebar_rect.width - inner_pad * 2
    available_height = sidebar_rect.height - inner_pad * 2
    button_height = panel_buttons[0].rect.height if panel_buttons else 44
    button_cluster_height = button_height + 18

    overview_rows = [
        ("Mode", "Human vs AI" if match_state["match_mode"] == MODE_HUMAN_VS_AI else "AI vs AI"),
        ("Opening", format_player_identity(match_state["players"][1], 1, include_level=False)),
        ("Turn", get_turn_label(match_state)),
        ("Last move", format_latest_board_move(match_state)),
    ]
    player_rows = [
        {
            "player": 1,
            "title": match_state["players"][1]["label"],
            "subtitle": get_player_setup_label(match_state["players"][1]),
        },
        {
            "player": 2,
            "title": match_state["players"][2]["label"],
            "subtitle": get_player_setup_label(match_state["players"][2]),
        },
    ]
    metric_cards = build_ai_metric_cards(match_state)

    overview_height = max(
        154,
        min(
            178,
            estimate_detail_section_height(fonts, section_width, overview_rows, start_y=46, bottom_pad=14, label_width=84, max_lines=2),
        ),
    )
    players_height = 144
    metrics_min_height = estimate_metrics_section_height(match_state)

    required_height = overview_height + players_height + metrics_min_height + button_cluster_height + section_gap * 2 + button_gap
    overflow = max(0, required_height - available_height)

    if overflow > 0:
        shrink_amount = min(overview_height - 148, overflow)
        overview_height -= shrink_amount
        overflow -= shrink_amount

    if overflow > 0:
        shrink_amount = min(players_height - 136, overflow)
        players_height -= shrink_amount
        overflow -= shrink_amount

    if overflow > 0:
        shrink_amount = min(button_gap - 12, overflow)
        button_gap -= shrink_amount
        overflow -= shrink_amount

    if overflow > 0:
        shrink_amount = min(section_gap - 12, overflow)
        section_gap -= shrink_amount
        overflow -= shrink_amount

    overview_rect = pygame.Rect(sidebar_rect.left + inner_pad, sidebar_rect.top + inner_pad, section_width, overview_height)
    players_rect = pygame.Rect(sidebar_rect.left + inner_pad, overview_rect.bottom + section_gap, section_width, players_height)
    buttons_rect = pygame.Rect(
        sidebar_rect.left + inner_pad,
        sidebar_rect.bottom - inner_pad - button_cluster_height,
        section_width,
        button_cluster_height,
    )
    metrics_top = players_rect.bottom + section_gap
    metrics_height = max(metrics_min_height, buttons_rect.top - button_gap - metrics_top)
    metrics_rect = pygame.Rect(sidebar_rect.left + inner_pad, metrics_top, section_width, metrics_height)

    draw_section(screen, overview_rect, "Match Overview", fonts, accent_color=get_status_color(match_state))
    status_pill = pygame.Rect(overview_rect.right - 102, overview_rect.top + 10, 86, 24)
    pygame.draw.rect(screen, get_status_color(match_state), status_pill, border_radius=12)
    draw_text(screen, fonts["small_bold"], get_game_status(match_state), APP_BG, status_pill.center, "center")

    row_y = overview_rect.top + 46
    for label, value in overview_rows:
        row_y = draw_detail_row(screen, fonts, overview_rect, row_y, label, value, label_width=84, max_lines=2)

    draw_section(screen, players_rect, "Players", fonts, accent_color=INFO, alt=True)
    row_y = players_rect.top + 42
    for row in player_rows:
        row_y = draw_player_summary_row(screen, fonts, players_rect, row_y, row["player"], row["title"], row["subtitle"])

    draw_section(screen, metrics_rect, "Bot Metrics", fonts, accent_color=ACCENT)
    if not metric_cards:
        draw_text(screen, fonts["body"], "No bot in this match.", TEXT_SECONDARY, (metrics_rect.left + 16, metrics_rect.top + 48))
    else:
        metric_gap = 8
        metric_card_height = max(
            96,
            (metrics_rect.height - 42 - 12 - metric_gap * (len(metric_cards) - 1)) // len(metric_cards),
        )
        card_y = metrics_rect.top + 42
        for card in metric_cards:
            card_rect = pygame.Rect(metrics_rect.left + 12, card_y, metrics_rect.width - 24, metric_card_height)
            draw_ai_metric_card(screen, fonts, card_rect, card)
            card_y += metric_card_height + metric_gap

    pygame.draw.rect(screen, BUTTON_CLUSTER_BG, buttons_rect, border_radius=16)
    pygame.draw.rect(screen, (70, 83, 108), buttons_rect, width=1, border_radius=16)
    position_panel_buttons(panel_buttons, buttons_rect)
    buttons_enabled = match_state["thinking_player"] == 0
    for button in panel_buttons:
        button.draw(screen, fonts, enabled=buttons_enabled)


def render_play_screen(screen, fonts, match_state, panel_buttons):
    board_rect = get_board_rect()
    screen.fill(APP_BG)
    draw_board_background(screen, board_rect)
    draw_last_move_highlight(screen, board_rect, match_state["last_move"])
    draw_hover_preview(screen, board_rect, match_state)
    draw_pieces(screen, board_rect, match_state["engine"].get_board())
    draw_winning_highlight(screen, board_rect, match_state["winning_cells"])
    draw_board_banner(screen, fonts, match_state, board_rect)
    draw_sidebar(screen, fonts, match_state, panel_buttons)


def set_post_move_status(match_state, row, col, player):
    mover_spec = match_state["players"][player]
    next_player = match_state["current_player"]
    next_spec = match_state["players"][next_player]
    stone_name = get_stone_name(player).lower()

    if next_spec["type"] == "human":
        match_state["status_message"] = (
            f"{mover_spec['label']} placed a {stone_name} stone at ({row}, {col}). "
            f"{format_player_identity(next_spec, next_player, include_level=False)} to move."
        )
    else:
        match_state["status_message"] = (
            f"{mover_spec['label']} placed a {stone_name} stone at ({row}, {col}). "
            f"{format_player_identity(next_spec, next_player, include_level=False)} is preparing the reply."
        )


def handle_end_of_turn(match_state, row, col, player):
    match_state["last_move"] = (row, col, player)
    match_state["winning_cells"] = []
    match_state["moves_played"] += 1

    if match_state["engine"].check_win(row, col):
        match_state["game_over"] = True
        match_state["winner"] = player
        match_state["winning_cells"] = match_state["engine"].get_winning_line(row, col)
        winner_label = format_player_identity(match_state["players"][player], player, include_level=False)
        match_state["status_message"] = f"{winner_label} connected five in a row and wins the match."
        return

    if match_state["engine"].is_board_full():
        match_state["game_over"] = True
        match_state["winner"] = 0
        match_state["status_message"] = "The board is full. The match ends in a draw."
        return

    match_state["current_player"] = 3 - player
    set_post_move_status(match_state, row, col, player)


def apply_move(match_state, player, move):
    row, col = move
    match_state["engine"].make_move(row, col, player)
    match_state["hovered_cell"] = None
    handle_end_of_turn(match_state, row, col, player)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Caro AI - UI Demo")
    clock = pygame.time.Clock()
    fonts = load_fonts()

    current_state = STATE_MENU
    menu_state = build_menu_state()
    panel_buttons = make_panel_buttons(get_sidebar_rect())
    match_state = None
    running = True

    while running:
        mouse_pos = pygame.mouse.get_pos()
        menu_view = build_menu_layout(menu_state, fonts) if current_state == STATE_MENU else None
        menu_buttons = menu_view["buttons"] if menu_view else []

        for button in menu_buttons:
            button.update_hover(mouse_pos)
        for button in panel_buttons:
            button.update_hover(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if current_state == STATE_PLAYING and match_state is not None:
                    if event.key == pygame.K_r and match_state["thinking_player"] == 0:
                        match_state = create_match(match_state["config"])
                    elif event.key == pygame.K_ESCAPE:
                        current_state = STATE_MENU
                        match_state = None

            elif current_state == STATE_MENU:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for button in menu_buttons:
                        if not button.contains(event.pos):
                            continue

                        action_name, action_value = button.action
                        if action_name == "set_mode":
                            menu_state["match_mode"] = action_value
                        elif action_name == "set_human_starts":
                            menu_state["human_starts"] = action_value
                        elif action_name == "set_human_ai_depth":
                            menu_state["human_ai_depth"] = action_value
                        elif action_name == "set_ai_starter":
                            menu_state["ai_starter"] = action_value
                        elif action_name == "set_ai_a_type":
                            menu_state["ai_a_type"] = action_value
                        elif action_name == "set_ai_a_depth":
                            menu_state["ai_a_depth"] = action_value
                        elif action_name == "set_ai_b_type":
                            menu_state["ai_b_type"] = action_value
                        elif action_name == "set_ai_b_depth":
                            menu_state["ai_b_depth"] = action_value
                        elif action_name == "start_match":
                            match_state = create_match(build_match_config(menu_state))
                            current_state = STATE_PLAYING
                        break

            elif current_state == STATE_PLAYING and match_state is not None:
                board_rect = get_board_rect()

                if event.type == pygame.MOUSEMOTION:
                    hovered_cell = point_to_cell(board_rect, event.pos)
                    if (
                        hovered_cell
                        and is_human_turn(match_state)
                        and match_state["engine"].is_valid_move(*hovered_cell)
                    ):
                        match_state["hovered_cell"] = hovered_cell
                    else:
                        match_state["hovered_cell"] = None

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if match_state["thinking_player"] == 0:
                        handled_panel_click = False
                        for button in panel_buttons:
                            if not button.contains(event.pos):
                                continue
                            handled_panel_click = True
                            if button.action == "replay":
                                match_state = create_match(match_state["config"])
                            elif button.action == "menu":
                                current_state = STATE_MENU
                                match_state = None
                            break

                        if handled_panel_click or current_state != STATE_PLAYING or match_state is None:
                            continue

                    if (
                        board_rect.collidepoint(event.pos)
                        and is_human_turn(match_state)
                        and match_state["thinking_player"] == 0
                    ):
                        cell = point_to_cell(board_rect, event.pos)
                        if cell and match_state["engine"].is_valid_move(*cell):
                            apply_move(match_state, match_state["current_player"], cell)

        if current_state == STATE_PLAYING and match_state is not None and not match_state["game_over"]:
            current_spec = match_state["players"][match_state["current_player"]]
            if is_automated_player(current_spec) and match_state["thinking_player"] == 0:
                match_state["thinking_player"] = match_state["current_player"]
                match_state["status_message"] = f"{format_player_identity(current_spec, match_state['current_player'], include_level=False)} is choosing a move."
                render_play_screen(screen, fonts, match_state, panel_buttons)
                pygame.display.flip()
                pygame.event.pump()

                move = current_spec["agent"].get_move(match_state["engine"])
                player = match_state["thinking_player"]
                match_state["thinking_player"] = 0

                if move is None:
                    match_state["game_over"] = True
                    match_state["winner"] = 0
                    match_state["status_message"] = "The current bot has no valid move. The match ends in a draw."
                else:
                    apply_move(match_state, player, move)

        if current_state == STATE_MENU:
            if menu_view is None:
                menu_view = build_menu_layout(menu_state, fonts)
            draw_menu(screen, fonts, menu_view)
        elif current_state == STATE_PLAYING and match_state is not None:
            render_play_screen(screen, fonts, match_state, panel_buttons)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
