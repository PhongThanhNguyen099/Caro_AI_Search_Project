# src/engine.py


class CaroEngine:
    def __init__(self, size=15):
        self.size = size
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

    def _collect_line(self, row, col, player, dr, dc):
        cells = [(row, col)]

        r, c = row + dr, col + dc
        while 0 <= r < self.size and 0 <= c < self.size and self.board[r][c] == player:
            cells.append((r, c))
            r += dr
            c += dc

        reverse_cells = []
        r, c = row - dr, col - dc
        while 0 <= r < self.size and 0 <= c < self.size and self.board[r][c] == player:
            reverse_cells.append((r, c))
            r -= dr
            c -= dc

        reverse_cells.reverse()
        return reverse_cells + cells

    def get_winning_line(self, row, col):
        """Trả về toàn bộ chuỗi thắng đi qua nước đi cuối, hoặc danh sách rỗng nếu chưa thắng."""
        player = self.board[row][col]
        if player == 0:
            return []

        directions = [
            (0, 1),
            (1, 0),
            (1, 1),
            (1, -1),
        ]

        for dr, dc in directions:
            line = self._collect_line(row, col, player, dr, dc)
            if len(line) >= 5:
                return line

        return []

    def check_win(self, row, col):
        """
        Kiểm tra xem nước đi vừa rồi tại (row, col) có tạo thành 5 quân liên tiếp không.
        Kiểm tra 4 hướng: Ngang, Dọc, Chéo chính, Chéo phụ.
        """
        return bool(self.get_winning_line(row, col))

    def reset_board(self):
        """Xóa bàn cờ để bắt đầu ván mới."""
        self.board = [[0 for _ in range(self.size)] for _ in range(self.size)]

    def get_board(self):
        return self.board

    def get_empty_cells(self):
        empty_cells = []
        for r in range(self.size):
            for c in range(self.size):
                if self.board[r][c] == 0:
                    empty_cells.append((r, c))
        return empty_cells

    def is_board_full(self):
        for row in self.board:
            if 0 in row:
                return False
        return True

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
