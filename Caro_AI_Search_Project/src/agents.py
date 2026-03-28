# src/agents.py
import random
from solver import AlphaBetaSolver

class RandomAgent:
    def __init__(self, player):
        self.player = player

    def get_move(self, engine):
        """Lấy tất cả ô trống trên bàn cờ và chọn bừa 1 ô."""
        empty_cells = []
        board = engine.get_board()
        size = engine.size
        
        for r in range(size):
            for c in range(size):
                if board[r][c] == 0:
                    empty_cells.append((r, c))
                    
        if empty_cells:
            return random.choice(empty_cells)
        return None

class AIAgent:
    def __init__(self, player, depth):
        self.player = player
        self.depth = depth
        self.solver = AlphaBetaSolver(ai_player=player, depth=depth)

    def get_random_move(self, engine):
        """Hàm phụ trợ: Trả về một nước đi ngẫu nhiên hợp lệ."""
        empty_cells = []
        board = engine.get_board()
        size = engine.size
        for r in range(size):
            for c in range(size):
                if board[r][c] == 0:
                    empty_cells.append((r, c))
        if empty_cells:
            return random.choice(empty_cells)
        return None

    def get_move(self, engine):
        """Xác định nước đi dựa trên độ khó (depth)."""
        
        # CHẾ ĐỘ EASY: Kết hợp Random và Alpha-Beta (Depth 1)
        if self.depth == 1:
            # Có 50% tỉ lệ AI sẽ đánh bừa, 50% tỉ lệ AI sẽ dùng thuật toán
            # Bạn có thể thay đổi số 0.5 thành 0.7 (70% random) nếu muốn nó ngu hơn nữa.
            chance_to_random = 0.5 
            
            if random.random() < chance_to_random:
                # Đánh random
                print("Máy đang đánh ngẫu nhiên (chế độ Easy)...")
                return self.get_random_move(engine)
            else:
                # Dùng não suy nghĩ 1 bước
                print("Máy đang tính toán 1 bước (chế độ Easy)...")
                return self.solver.get_best_move(engine)
                
        # CHẾ ĐỘ MEDIUM & HARD: Chỉ dùng Alpha-Beta thuần túy
        else:
            return self.solver.get_best_move(engine)