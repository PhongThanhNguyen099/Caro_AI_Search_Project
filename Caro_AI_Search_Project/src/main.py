# src/main.py
from engine import CaroEngine
from agents import AIAgent, RandomAgent
import time
import gui  # Import file giao diện vừa tạo

def play_game_console(player1, player2, size=15):
    """Vòng lặp chính chơi trên Console (không đồ họa)."""
    engine = CaroEngine(size)
    current_player_num = 1
    players = {1: player1, 2: player2}

    engine.print_board()

    while True:
        current_agent = players[current_player_num]
        symbol = 'X' if current_player_num == 1 else 'O'
        
        if current_agent is None:
            while True:
                try:
                    move = input(f"Lượt của Người ({symbol}) - Nhập Tọa độ (dòng cột): ")
                    r, c = map(int, move.split())
                    if engine.is_valid_move(r, c):
                        break
                    else:
                        print("Nước đi không hợp lệ!")
                except ValueError:
                    print("Sai cú pháp!")
        else:
            print(f"Máy ({symbol}) đang suy nghĩ...")
            move = current_agent.get_move(engine)
            if move:
                r, c = move
                print(f"Máy đánh tại: {r} {c}")
            else:
                print("Bàn cờ đầy! Hòa!")
                break

        engine.make_move(r, c, current_player_num)
        engine.print_board()

        if engine.check_win(r, c):
            print(f"\n🎉 KẾT THÚC: Người chơi {current_player_num} ({symbol}) THẮNG! 🎉")
            break

        current_player_num = 3 - current_player_num

def run_automated_tests(matches=10):
    """Thành viên 4 dùng hàm này để chạy test 10 trận AI đấu Random."""
    print(f"\n--- BẮT ĐẦU CHẠY {matches} TRẬN TEST TỰ ĐỘNG ---")
    ai_wins = 0
    
    for i in range(1, matches + 1):
        engine = CaroEngine(15)
        # Khởi tạo AI (Depth 2) đi trước, Random đi sau
        p1 = AIAgent(player=1, depth=2)
        p2 = RandomAgent(player=2)
        
        current_player = 1
        players = {1: p1, 2: p2}
        
        while True:
            agent = players[current_player]
            move = agent.get_move(engine)
            if not move:
                break # Hòa
                
            r, c = move
            engine.make_move(r, c, current_player)
            
            if engine.check_win(r, c):
                if current_player == 1:
                    ai_wins += 1
                break
                
            current_player = 3 - current_player
            
        print(f"Trận {i}: AI {'Thắng' if current_player == 1 else 'Thua/Hòa'}")
        
    print(f"--- KẾT QUẢ: AI thắng {ai_wins}/{matches} trận ---")

if __name__ == "__main__":
    while True:
        print("\n" + "="*45)
        print("    DỰ ÁN CARO AI - NHÓM 5 (MENU CHÍNH)    ")
        print("="*45)
        print("1. Chơi trên Giao Diện Đồ Họa (Khuyên dùng)")
        print("2. Chơi trên Terminal (Người vs AI - Medium)")
        print("3. Chạy test tự động 10 trận (AI vs Random)")
        print("4. Thoát")
        
        choice = input("\nChọn chế độ (1/2/3/4): ")
        
        if choice == '1':
            gui.main()  # Gọi giao diện pygame lên
        elif choice == '2':
            ai = AIAgent(player=2, depth=2)
            play_game_console(player1=None, player2=ai)
        elif choice == '3':
            run_automated_tests(10)
        elif choice == '4':
            print("Đang thoát...")
            break
        else:
            print("Lựa chọn không hợp lệ!")