# src/heuristic.py

class HeuristicEvaluator:
    DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))
    DEFENSE_WEIGHT = 1.5

    def __init__(self):
        self.SCORES = {
            'FIVE': 1000000,
            'OPEN_FOUR': 100000,
            'BLOCKED_FOUR': 10000,
            'OPEN_THREE': 10000,
            'BLOCKED_THREE': 1000,
            'OPEN_TWO': 100,
            'BLOCKED_TWO': 10
        }

    def evaluate_line(self, count, blocks):
        """Định giá chuỗi quân cờ dựa trên số lượng và số đầu bị chặn."""
        if count >= 5: return self.SCORES['FIVE']
        if count == 4:
            return self.SCORES['OPEN_FOUR'] if blocks == 0 else self.SCORES['BLOCKED_FOUR']
        if count == 3:
            return self.SCORES['OPEN_THREE'] if blocks == 0 else self.SCORES['BLOCKED_THREE']
        if count == 2:
            return self.SCORES['OPEN_TWO'] if blocks == 0 else self.SCORES['BLOCKED_TWO']
        return 0

    def evaluate_position(self, board, size, row, col, player):
        """Đánh giá điểm số tại một vị trí cụ thể cho một người chơi."""
        total_score = 0

        for dr, dc in self.DIRECTIONS:
            count = 1
            blocks = 0

            r, c = row + dr, col + dc
            while 0 <= r < size and 0 <= c < size and board[r][c] == player:
                count += 1
                r += dr
                c += dc
            if not (0 <= r < size and 0 <= c < size) or board[r][c] != 0:
                blocks += 1

            r, c = row - dr, col - dc
            while 0 <= r < size and 0 <= c < size and board[r][c] == player:
                count += 1
                r -= dr
                c -= dc
            if not (0 <= r < size and 0 <= c < size) or board[r][c] != 0:
                blocks += 1

            total_score += self.evaluate_line(count, blocks)

        return total_score

    def _is_same_player(self, board, size, row, col, player):
        return 0 <= row < size and 0 <= col < size and board[row][col] == player

    def _count_run(self, board, size, row, col, dr, dc, player):
        prev_row, prev_col = row - dr, col - dc
        if self._is_same_player(board, size, prev_row, prev_col, player):
            return 0, 0

        count = 0
        current_row, current_col = row, col
        while self._is_same_player(board, size, current_row, current_col, player):
            count += 1
            current_row += dr
            current_col += dc

        blocks = 0
        if not (0 <= prev_row < size and 0 <= prev_col < size) or board[prev_row][prev_col] != 0:
            blocks += 1
        if not (0 <= current_row < size and 0 <= current_col < size) or board[current_row][current_col] != 0:
            blocks += 1

        return count, blocks

    def _evaluate_player_board(self, board, size, player):
        total_score = 0

        for row in range(size):
            for col in range(size):
                if board[row][col] != player:
                    continue

                for dr, dc in self.DIRECTIONS:
                    count, blocks = self._count_run(board, size, row, col, dr, dc, player)
                    if count > 0:
                        total_score += self.evaluate_line(count, blocks)

        return total_score

    def evaluate_board(self, engine, ai_player):
        """
        Lượng giá toàn bàn cờ.
        Điểm tổng = Điểm thế công của AI - Điểm thế thủ của Human.
        """
        board = engine.get_board()
        size = engine.size
        human_player = 3 - ai_player

        ai_score = self._evaluate_player_board(board, size, ai_player)
        human_score = self._evaluate_player_board(board, size, human_player)

        return ai_score - human_score * self.DEFENSE_WEIGHT