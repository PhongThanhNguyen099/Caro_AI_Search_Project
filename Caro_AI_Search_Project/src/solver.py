# src/solver.py
import math
import time
from heuristic import HeuristicEvaluator


class AlphaBetaSolver:
    WIN_SCORE = 10_000_000
    IMMEDIATE_WIN_PRIORITY = 12_000_000
    IMMEDIATE_BLOCK_PRIORITY = 11_000_000
    BLOCK_SCORE_WEIGHT = 1.15

    def __init__(self, ai_player, depth=2):
        self.ai_player = ai_player
        self.human_player = 3 - ai_player
        self.depth = depth  # Level: 1=Easy, 2=Medium, 3=Hard
        self.evaluator = HeuristicEvaluator()
        self.last_search_stats = self._build_empty_stats()
        self._nodes_visited = 0
        self._max_depth_reached = 0

    def _build_empty_stats(self):
        return {
            "nodes_visited": 0,
            "elapsed_ms": 0.0,
            "search_depth": 0,
            "candidate_moves": 0,
            "best_score": None,
            "best_move": None,
        }

    def _reset_search_tracking(self):
        self._nodes_visited = 0
        self._max_depth_reached = 0
        self.last_search_stats = self._build_empty_stats()

    def _store_search_stats(self, elapsed_ms, candidate_moves, best_score=None, best_move=None):
        self.last_search_stats = {
            "nodes_visited": self._nodes_visited,
            "elapsed_ms": round(elapsed_ms, 3),
            "search_depth": self._max_depth_reached,
            "candidate_moves": candidate_moves,
            "best_score": best_score if best_move is not None else None,
            "best_move": best_move,
        }

    def _distance_to_center(self, engine, move):
        center = (engine.size - 1) / 2
        row, col = move
        return abs(row - center) + abs(col - center)

    def _is_immediate_win(self, engine, move, player):
        row, col = move
        engine.board[row][col] = player
        is_win = engine.check_win(row, col)
        engine.board[row][col] = 0
        return is_win

    def _terminal_score(self, winner, current_depth):
        if winner == self.ai_player:
            return self.WIN_SCORE - current_depth
        return -self.WIN_SCORE + current_depth

    def _score_move_for_ordering(self, engine, move, player):
        opponent = 3 - player
        row, col = move

        if self._is_immediate_win(engine, move, player):
            return self.IMMEDIATE_WIN_PRIORITY

        if self._is_immediate_win(engine, move, opponent):
            return self.IMMEDIATE_BLOCK_PRIORITY

        engine.board[row][col] = player
        attack_score = self.evaluator.evaluate_position(engine.board, engine.size, row, col, player)
        engine.board[row][col] = 0

        engine.board[row][col] = opponent
        block_score = self.evaluator.evaluate_position(engine.board, engine.size, row, col, opponent)
        engine.board[row][col] = 0

        center_bonus = max(0, engine.size - self._distance_to_center(engine, move))
        return int(attack_score + block_score * self.BLOCK_SCORE_WEIGHT + center_bonus)

    def _order_moves(self, engine, moves, player):
        return sorted(moves, key=lambda move: self._score_move_for_ordering(engine, move, player), reverse=True)

    def get_possible_moves(self, engine):
        """
        Tối ưu hóa cực độ: Chỉ lấy các ô trống nằm xung quanh các ô đã có cờ (bán kính 2 ô).
        Giảm số lượng nhánh duyệt từ 225 xuống còn khoảng 10-30 ô mỗi lượt.
        """
        board = engine.get_board()
        size = engine.size
        moves = set()

        has_pieces = False
        for r in range(size):
            for c in range(size):
                if board[r][c] != 0:
                    has_pieces = True
                    for i in range(max(0, r - 2), min(size, r + 3)):
                        for j in range(max(0, c - 2), min(size, c + 3)):
                            if board[i][j] == 0:
                                moves.add((i, j))

        if not has_pieces:
            return [(size // 2, size // 2)]

        return list(moves)

    def minimax(self, engine, depth, alpha, beta, is_maximizing, last_move, current_depth=0):
        """Thuật toán Minimax với Alpha-Beta Pruning."""
        self._nodes_visited += 1
        self._max_depth_reached = max(self._max_depth_reached, current_depth)

        if last_move:
            row, col = last_move
            if engine.check_win(row, col):
                winner = self.human_player if is_maximizing else self.ai_player
                return self._terminal_score(winner, current_depth)

        if depth == 0:
            return self.evaluator.evaluate_board(engine, self.ai_player)

        current_player = self.ai_player if is_maximizing else self.human_player
        possible_moves = self._order_moves(engine, self.get_possible_moves(engine), current_player)
        if not possible_moves:
            return 0

        if is_maximizing:
            max_eval = -math.inf
            for row, col in possible_moves:
                engine.board[row][col] = self.ai_player
                eval_score = self.minimax(engine, depth - 1, alpha, beta, False, (row, col), current_depth + 1)
                engine.board[row][col] = 0
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, max_eval)
                if beta <= alpha:
                    break
            return max_eval

        min_eval = math.inf
        for row, col in possible_moves:
            engine.board[row][col] = self.human_player
            eval_score = self.minimax(engine, depth - 1, alpha, beta, True, (row, col), current_depth + 1)
            engine.board[row][col] = 0
            min_eval = min(min_eval, eval_score)
            beta = min(beta, min_eval)
            if beta <= alpha:
                break
        return min_eval

    def get_best_move(self, engine):
        """Hàm chính để gọi AI tìm nước đi tốt nhất."""
        self._reset_search_tracking()
        start_time = time.perf_counter()

        best_score = -math.inf
        best_move = None
        alpha = -math.inf
        beta = math.inf

        possible_moves = self.get_possible_moves(engine)
        candidate_count = len(possible_moves)

        if not possible_moves:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            self._store_search_stats(elapsed_ms, candidate_count)
            return None

        ordered_moves = self._order_moves(engine, possible_moves, self.ai_player)

        for row, col in ordered_moves:
            engine.board[row][col] = self.ai_player

            if engine.check_win(row, col):
                best_move = (row, col)
                best_score = self._terminal_score(self.ai_player, 1)
                engine.board[row][col] = 0
                alpha = max(alpha, best_score)
                break

            score = self.minimax(engine, self.depth - 1, alpha, beta, False, (row, col), current_depth=1)
            engine.board[row][col] = 0

            if score > best_score:
                best_score = score
                best_move = (row, col)

            alpha = max(alpha, best_score)

        elapsed_ms = (time.perf_counter() - start_time) * 1000
        self._store_search_stats(elapsed_ms, candidate_count, best_score, best_move)
        return best_move
