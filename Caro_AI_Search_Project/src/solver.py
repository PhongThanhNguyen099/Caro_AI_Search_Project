# src/solver.py
import math
from heuristic import HeuristicEvaluator

class AlphaBetaSolver:
    def __init__(self, ai_player, depth=2):
        self.ai_player = ai_player
        self.human_player = 3 - ai_player
        self.depth = depth  # Level: 1=Easy, 2=Medium, 3=Hard
        self.evaluator = HeuristicEvaluator()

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
                    # Tìm các ô trống lân cận
                    for i in range(max(0, r-2), min(size, r+3)):
                        for j in range(max(0, c-2), min(size, c+3)):
                            if board[i][j] == 0:
                                moves.add((i, j))
                                
        # Nếu bàn cờ trống, đánh luôn giữa bàn
        if not has_pieces:
            return [(size//2, size//2)]
            
        return list(moves)

    def minimax(self, engine, depth, alpha, beta, is_maximizing, last_move):
        """Thuật toán Minimax với Alpha-Beta Pruning."""
        # Kiểm tra điều kiện dừng (thắng/thua hoặc hết độ sâu)
        if last_move:
            r, c = last_move
            if engine.check_win(r, c):
                # Nếu người đi bước vừa rồi thắng
                return (10000000 if not is_maximizing else -10000000)
                
        if depth == 0:
            return self.evaluator.evaluate_board(engine, self.ai_player)

        possible_moves = self.get_possible_moves(engine)
        if not possible_moves:
            return 0 # Hòa

        if is_maximizing:
            max_eval = -math.inf
            for r, c in possible_moves:
                engine.board[r][c] = self.ai_player
                eval_score = self.minimax(engine, depth - 1, alpha, beta, False, (r, c))
                engine.board[r][c] = 0 # Hoàn tác (Backtrack)
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break # Cắt tỉa nhánh
            return max_eval
        else:
            min_eval = math.inf
            for r, c in possible_moves:
                engine.board[r][c] = self.human_player
                eval_score = self.minimax(engine, depth - 1, alpha, beta, True, (r, c))
                engine.board[r][c] = 0 # Hoàn tác
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break # Cắt tỉa nhánh
            return min_eval

    def get_best_move(self, engine):
        """Hàm chính để gọi AI tìm nước đi tốt nhất."""
        best_score = -math.inf
        best_move = None
        alpha = -math.inf
        beta = math.inf
        
        possible_moves = self.get_possible_moves(engine)
        
        # Để AI thông minh hơn, ta có thể đánh giá nhanh và sắp xếp possible_moves
        # ưu tiên những ô có điểm cao trước để Alpha-Beta cắt tỉa hiệu quả hơn.
        
        for r, c in possible_moves:
            engine.board[r][c] = self.ai_player
            score = self.minimax(engine, self.depth - 1, alpha, beta, False, (r, c))
            engine.board[r][c] = 0
            
            if score > best_score:
                best_score = score
                best_move = (r, c)
                
        return best_move