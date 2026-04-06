# src/arena.py
from copy import deepcopy
from engine import CaroEngine


def summarize_turn_metrics(turn_stats):
    turns = len(turn_stats)
    total_elapsed_ms = sum(float(stats.get("elapsed_ms", 0.0) or 0.0) for stats in turn_stats)
    total_nodes_visited = sum(int(stats.get("nodes_visited", 0) or 0) for stats in turn_stats)
    total_candidate_moves = sum(int(stats.get("candidate_moves", 0) or 0) for stats in turn_stats)
    total_search_depth = sum(float(stats.get("search_depth", 0) or 0) for stats in turn_stats)

    if turns == 0:
        return {
            "turns": 0,
            "total_elapsed_ms": 0.0,
            "avg_elapsed_ms": 0.0,
            "total_nodes_visited": 0,
            "avg_nodes_visited": 0.0,
            "total_candidate_moves": 0,
            "avg_candidate_moves": 0.0,
            "total_search_depth": 0.0,
            "avg_search_depth": 0.0,
        }

    return {
        "turns": turns,
        "total_elapsed_ms": round(total_elapsed_ms, 3),
        "avg_elapsed_ms": round(total_elapsed_ms / turns, 3),
        "total_nodes_visited": total_nodes_visited,
        "avg_nodes_visited": round(total_nodes_visited / turns, 3),
        "total_candidate_moves": total_candidate_moves,
        "avg_candidate_moves": round(total_candidate_moves / turns, 3),
        "total_search_depth": round(total_search_depth, 3),
        "avg_search_depth": round(total_search_depth / turns, 3),
    }


def play_headless_game(player1, player2, size=15, log_moves=False):
    engine = CaroEngine(size)
    players = {1: player1, 2: player2}
    current_player = 1
    player_turn_stats = {1: [], 2: []}
    turn_history = []
    winner = 0
    end_reason = "draw"

    while True:
        agent = players[current_player]
        move = agent.get_move(engine)
        move_stats = deepcopy(getattr(agent, "last_move_stats", {}) or {})

        if move is None:
            winner = 0
            end_reason = "draw-board-full" if engine.is_board_full() else "draw-no-move"
            break

        r, c = move
        if not engine.is_valid_move(r, c):
            raise ValueError(f"Invalid move from player {current_player}: {(r, c)}")

        engine.make_move(r, c, current_player)
        move_stats.setdefault("selected_move", move)
        player_turn_stats[current_player].append(move_stats)
        turn_history.append(
            {
                "turn": len(turn_history) + 1,
                "player": current_player,
                "move": move,
                "stats": move_stats,
            }
        )

        if log_moves:
            print(
                f"Turn {len(turn_history):3} | P{current_player} -> {move} | "
                f"time={move_stats.get('elapsed_ms', 0.0)} ms | "
                f"nodes={move_stats.get('nodes_visited', 0)}"
            )

        if engine.check_win(r, c):
            winner = current_player
            end_reason = "win"
            break

        if engine.is_board_full():
            winner = 0
            end_reason = "draw-board-full"
            break

        current_player = 3 - current_player

    return {
        "winner": winner,
        "end_reason": end_reason,
        "moves_played": len(turn_history),
        "player_summaries": {
            1: summarize_turn_metrics(player_turn_stats[1]),
            2: summarize_turn_metrics(player_turn_stats[2]),
        },
        "turn_history": turn_history,
        "final_board": [row[:] for row in engine.get_board()],
    }
