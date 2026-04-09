# src/main.py
import argparse

from agents import AIAgent
from engine import CaroEngine
from evaluation import run_level_vs_level, run_level_vs_random


def play_game_console(player1, player2, size=15):
    """Main console game loop (no graphics)."""
    engine = CaroEngine(size)
    current_player_num = 1
    players = {1: player1, 2: player2}

    engine.print_board()

    while True:
        current_agent = players[current_player_num]
        symbol = "X" if current_player_num == 1 else "O"

        if current_agent is None:
            while True:
                try:
                    move = input(f"Player turn ({symbol}) - Enter coordinates (row col, 0-{size-1}): ")
                    parts = move.split()
                    if len(parts) != 2:
                        print(f"Error: Enter two numbers separated by space (e.g., '0 0')")
                        continue
                    r, c = map(int, parts)
                    if not (0 <= r < size and 0 <= c < size):
                        print(f"Error: Coordinates must be between 0 and {size-1}")
                        continue
                    if engine.is_valid_move(r, c):
                        break
                    print("Error: That cell is already occupied!")
                except ValueError:
                    print("Error: Invalid input format! Enter two integers (e.g., '5 10')")
        else:
            print(f"Computer ({symbol}) is thinking...")
            move = current_agent.get_move(engine)
            if move is None:
                print("Board is full! Draw!")
                break
            r, c = move
            print(f"Computer plays at: {r} {c}")

        engine.make_move(r, c, current_player_num)
        engine.print_board()

        if engine.check_win(r, c):
            print(f"\n🎉 GAME OVER: Player {current_player_num} ({symbol}) WINS! 🎉")
            break

        if engine.is_board_full():
            print("\nGAME OVER: Draw because the board is full.")
            break

        current_player_num = 3 - current_player_num


def run_automated_tests(matches=10, depth=2, size=15):
    """Keep compatibility with the old flow, but use the new headless evaluation."""
    return run_level_vs_random(search_depth=depth, matches=matches, size=size, verbose=True)


def launch_gui():
    import gui

    gui.main()


def build_parser():
    parser = argparse.ArgumentParser(description="Caro AI Search Project")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("gui", help="Launch the graphical interface")

    console_parser = subparsers.add_parser("console", help="Play in the console: human vs AI")
    console_parser.add_argument("--size", type=int, default=15)
    console_parser.add_argument("--depth", type=int, default=2)

    random_eval_parser = subparsers.add_parser(
        "eval-random",
        help="Run headless evaluation: AI vs Random",
    )
    random_eval_parser.add_argument("--depth", type=int, default=2)
    random_eval_parser.add_argument("--matches", type=int, default=10)
    random_eval_parser.add_argument("--size", type=int, default=15)

    level_eval_parser = subparsers.add_parser(
        "eval-levels",
        help="Run headless evaluation: level vs level",
    )
    level_eval_parser.add_argument("--depth1", type=int, default=1)
    level_eval_parser.add_argument("--depth2", type=int, default=2)
    level_eval_parser.add_argument("--matches", type=int, default=10)
    level_eval_parser.add_argument("--size", type=int, default=15)

    return parser


def run_from_args(args):
    MAX_DEPTH = 3
    
    if args.command == "gui":
        launch_gui()
    elif args.command == "console":
        depth = args.depth
        if depth < 1 or depth > MAX_DEPTH:
            print(f"Error: Depth must be between 1 and {MAX_DEPTH} (got {depth})")
            print("  1 = Easy (very fast)")
            print("  2 = Medium (recommended)")
            print("  3 = Hard (slow)")
            print("  4 = Very Hard (very slow)")
            return
        ai = AIAgent(player=2, depth=depth)
        play_game_console(player1=None, player2=ai, size=args.size)
    elif args.command == "eval-random":
        depth = args.depth
        if depth < 1 or depth > MAX_DEPTH:
            print(f"Error: Depth must be between 1 and {MAX_DEPTH} (got {depth})")
            return
        run_level_vs_random(
            search_depth=depth,
            matches=args.matches,
            size=args.size,
            verbose=True,
        )
    elif args.command == "eval-levels":
        depth1, depth2 = args.depth1, args.depth2
        if depth1 < 1 or depth1 > MAX_DEPTH or depth2 < 1 or depth2 > MAX_DEPTH:
            print(f"Error: Both depths must be between 1 and {MAX_DEPTH}")
            print(f"  Got depth1={depth1}, depth2={depth2}")
            return
        run_level_vs_level(
            depth1=depth1,
            depth2=depth2,
            matches=args.matches,
            size=args.size,
            verbose=True,
        )
    else:
        interactive_menu()


def interactive_menu():
    while True:
        print("\n" + "=" * 50)
        print("    CARO AI PROJECT - MAIN MENU")
        print("=" * 50)
        print("1. Play in the graphical interface")
        print("2. Play in the terminal (Human vs AI - Medium)")
        print("3. Headless evaluation: AI(depth=2) vs Random (10 matches)")
        print("4. Headless evaluation: AI(depth=1) vs AI(depth=2) (10 matches)")
        print("5. Exit")

        choice = input("\nChoose a mode (1/2/3/4/5): ")

        if choice == "1":
            launch_gui()
        elif choice == "2":
            ai = AIAgent(player=2, depth=2)
            play_game_console(player1=None, player2=ai)
        elif choice == "3":
            run_automated_tests(matches=10, depth=2, size=15)
        elif choice == "4":
            run_level_vs_level(depth1=1, depth2=2, matches=10, size=15, verbose=True)
        elif choice == "5":
            print("Exiting...")
            break
        else:
            print("Invalid choice!")


def main():
    parser = build_parser()
    args = parser.parse_args()
    run_from_args(args)


if __name__ == "__main__":
    main()
