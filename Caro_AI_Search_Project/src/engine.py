# src/engine.py

class CaroEngine:
    def __init__(self, size=15):
        self.size = size
        # Khởi tạo bàn cờ trống với kích thước size x size
        # 0: Trống, 1: Quân X (Người chơi/AI), 2: Quân O (Đối thủ)
        self.board = [[0 for _ in range(size)] for _ in range(size)]

    def is_valid_move(self, row, col):
        """Kiểm tra nước đi có nằm trong bàn cờ và ô đó có trống không."""
        return 0 <= row < self.size and 0 <= col < self.size and self.board[row][col] == 0

    def make_move(self, row, col, player):
        """Đặt quân cờ của người chơi vào vị trí (row, col)."""
        if self.is_valid_move(row, col):
            self.board[row][col] = player
            return True
        return False

    def check_win(self, row, col):
        """
        Kiểm tra xem nước đi vừa rồi tại (row, col) có tạo thành 5 quân liên tiếp không.
        Kiểm tra 4 hướng: Ngang, Dọc, Chéo chính, Chéo phụ.
        """
        player = self.board[row][col]
        if player == 0:
            return False

        # Định nghĩa 4 hướng kiểm tra: (d_row, d_col)
        directions = [
            (0, 1),  # Ngang
            (1, 0),  # Dọc
            (1, 1),  # Chéo chính (\)
            (1, -1)  # Chéo phụ (/)
        ]

        for dr, dc in directions:
            count = 1  # Tính chính quân vừa đánh
            
            # Kiểm tra về một phía
            r, c = row + dr, col + dc
            while 0 <= r < self.size and 0 <= c < self.size and self.board[r][c] == player:
                count += 1
                r += dr
                c += dc
                
            # Kiểm tra về phía ngược lại
            r, c = row - dr, col - dc
            while 0 <= r < self.size and 0 <= c < self.size and self.board[r][c] == player:
                count += 1
                r -= dr
                c -= dc

            # Theo luật "không chặn 2 đầu": chỉ cần đủ 5 quân trở lên là thắng
            if count >= 5:
                return True
                
        return False

    def reset_board(self):
        """Xóa bàn cờ để bắt đầu ván mới."""
        self.board = [[0 for _ in range(self.size)] for _ in range(self.size)]

    def get_board(self):
        return self.board

    def print_board(self):
        """Hiển thị bàn cờ đơn giản ra console."""
        print("   " + " ".join([f"{i:2}" for i in range(self.size)]))
        for r in range(self.size):
            row_str = f"{r:2} "
            for c in range(self.size):
                if self.board[r][c] == 0:
                    row_str += " . "
                elif self.board[r][c] == 1:
                    row_str += " X "
                else:
                    row_str += " O "
            print(row_str)