# src/heuristic.py

class HeuristicEvaluator:
    def __init__(self):
        # Bảng điểm cho các thế cờ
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
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        total_score = 0

        for dr, dc in directions:
            count = 1
            blocks = 0
            
            # Quét tiến
            r, c = row + dr, col + dc
            while 0 <= r < size and 0 <= c < size and board[r][c] == player:
                count += 1
                r += dr; c += dc
            if not (0 <= r < size and 0 <= c < size) or board[r][c] != 0:
                blocks += 1

            # Quét lùi
            r, c = row - dr, col - dc
            while 0 <= r < size and 0 <= c < size and board[r][c] == player:
                count += 1
                r -= dr; c -= dc
            if not (0 <= r < size and 0 <= c < size) or board[r][c] != 0:
                blocks += 1

            total_score += self.evaluate_line(count, blocks)
            
        return total_score

    def evaluate_board(self, engine, ai_player):
        """
        Lượng giá toàn bàn cờ. 
        Điểm tổng = Điểm thế công của AI - Điểm thế thủ (sức mạnh của Human).
        """
        board = engine.get_board()
        size = engine.size
        human_player = 3 - ai_player # Nếu AI là 1 thì Human là 2
        
        ai_score = 0
        human_score = 0
        
        for r in range(size):
            for c in range(size):
                if board[r][c] == ai_player:
                    ai_score += self.evaluate_position(board, size, r, c, ai_player)
                elif board[r][c] == human_player:
                    human_score += self.evaluate_position(board, size, r, c, human_player)
                    
        # AI sẽ cố gắng tối đa hóa điểm của mình và hạn chế thế tấn công của đối thủ
        return ai_score - human_score * 1.5 # Nhân 1.5 để AI ưu tiên phòng thủ khi nguy hiểm