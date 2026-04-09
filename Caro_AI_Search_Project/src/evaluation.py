# src/evaluation.py
from agents import AIAgent, RandomAgent
from arena import play_headless_game


def _empty_side_aggregate(label):
    return {
        "label": label,
        "games": 0,
        "wins": 0,
        "losses": 0,
        "draws": 0,
        "total_turns": 0,
        "total_elapsed_ms": 0.0,
        "total_nodes_visited": 0,
        "total_candidate_moves": 0,
        "total_search_depth": 0.0,
    }


def _outcome_text(winner, player_number):
    if winner == 0:
        return "Draw"
    if winner == player_number:
        return "Win"
    return "Loss"


def _register_outcome(aggregate, outcome):
    if outcome == "Win":
        aggregate["wins"] += 1
    elif outcome == "Loss":
        aggregate["losses"] += 1
    else:
        aggregate["draws"] += 1


def _merge_player_summary(aggregate, player_summary):
    aggregate["games"] += 1
    aggregate["total_turns"] += player_summary.get("turns", 0)
    aggregate["total_elapsed_ms"] += player_summary.get("total_elapsed_ms", 0.0)
    aggregate["total_nodes_visited"] += player_summary.get("total_nodes_visited", 0)
    aggregate["total_candidate_moves"] += player_summary.get("total_candidate_moves", 0)
    aggregate["total_search_depth"] += player_summary.get("total_search_depth", 0.0)


def _finalize_side_report(aggregate):
    total_turns = aggregate["total_turns"]
    if total_turns == 0:
        avg_elapsed_ms = 0.0
        avg_nodes_visited = 0.0
        avg_candidate_moves = 0.0
        avg_search_depth = 0.0
    else:
        avg_elapsed_ms = round(aggregate["total_elapsed_ms"] / total_turns, 3)
        avg_nodes_visited = round(aggregate["total_nodes_visited"] / total_turns, 3)
        avg_candidate_moves = round(aggregate["total_candidate_moves"] / total_turns, 3)
        avg_search_depth = round(aggregate["total_search_depth"] / total_turns, 3)

    return {
        "label": aggregate["label"],
        "games": aggregate["games"],
        "wins": aggregate["wins"],
        "losses": aggregate["losses"],
        "draws": aggregate["draws"],
        "total_turns": total_turns,
        "avg_elapsed_ms": avg_elapsed_ms,
        "avg_nodes_visited": avg_nodes_visited,
        "avg_candidate_moves": avg_candidate_moves,
        "avg_search_depth": avg_search_depth,
    }


def _format_side_report(side_report):
    return (
        f"{side_report['label']}: "
        f"{side_report['wins']} Wins / {side_report['losses']} Losses / {side_report['draws']} Draws | "
        f"avg time/turn={side_report['avg_elapsed_ms']} ms | "
        f"avg nodes/turn={side_report['avg_nodes_visited']} | "
        f"avg candidates/turn={side_report['avg_candidate_moves']} | "
        f"avg depth/turn={side_report['avg_search_depth']}"
    )


def run_balanced_series(agent_a_factory, agent_b_factory, label_a, label_b, matches=10, size=15, verbose=True):
    first_leg = matches // 2
    second_leg = matches - first_leg
    display_label_a = label_a
    display_label_b = label_b
    if label_a == label_b:
        display_label_a = f"{label_a} (A)"
        display_label_b = f"{label_b} (B)"

    aggregate_a = _empty_side_aggregate(display_label_a)
    aggregate_b = _empty_side_aggregate(display_label_b)
    game_logs = []

    if verbose:
        print(
            f"=== STARTING EVALUATION: {display_label_a} vs {display_label_b} | "
            f"{matches} matches ({first_leg} first, {second_leg} second) ==="
        )

    for game_index in range(matches):
        agent_a_starts = game_index < first_leg
        if agent_a_starts:
            player1 = agent_a_factory(1)
            player2 = agent_b_factory(2)
            player_a_number = 1
            player_b_number = 2
        else:
            player1 = agent_b_factory(1)
            player2 = agent_a_factory(2)
            player_a_number = 2
            player_b_number = 1

        result = play_headless_game(player1, player2, size=size, log_moves=False)
        outcome_a = _outcome_text(result["winner"], player_a_number)
        outcome_b = _outcome_text(result["winner"], player_b_number)

        _register_outcome(aggregate_a, outcome_a)
        _register_outcome(aggregate_b, outcome_b)
        _merge_player_summary(aggregate_a, result["player_summaries"][player_a_number])
        _merge_player_summary(aggregate_b, result["player_summaries"][player_b_number])

        game_log = {
            "game_index": game_index + 1,
            "agent_a_starts": agent_a_starts,
            "winner": result["winner"],
            "moves_played": result["moves_played"],
            "outcome_a": outcome_a,
            "outcome_b": outcome_b,
        }
        game_logs.append(game_log)

        if verbose:
            order_text = f"{display_label_a} starts first" if agent_a_starts else f"{display_label_a} starts second"
            print(
                f"Game {game_index + 1}/{matches} | {order_text} | "
                f"{display_label_a}: {outcome_a} | {display_label_b}: {outcome_b} | "
                f"{result['moves_played']} turns"
            )

    side_a_report = _finalize_side_report(aggregate_a)
    side_b_report = _finalize_side_report(aggregate_b)

    if verbose:
        print("\n--- SUMMARY ---")
        print(_format_side_report(side_a_report))
        print(_format_side_report(side_b_report))

    return {
        "matches": matches,
        "size": size,
        "label_a": display_label_a,
        "label_b": display_label_b,
        "game_logs": game_logs,
        "side_a": side_a_report,
        "side_b": side_b_report,
    }


def run_level_vs_random(search_depth=2, matches=10, size=15, verbose=True):
    return run_balanced_series(
        agent_a_factory=lambda player: AIAgent(player=player, depth=search_depth),
        agent_b_factory=lambda player: RandomAgent(player=player),
        label_a=f"AI depth={search_depth}",
        label_b="Random",
        matches=matches,
        size=size,
        verbose=verbose,
    )


def run_level_vs_level(depth1=1, depth2=2, matches=10, size=15, verbose=True):
    return run_balanced_series(
        agent_a_factory=lambda player: AIAgent(player=player, depth=depth1),
        agent_b_factory=lambda player: AIAgent(player=player, depth=depth2),
        label_a=f"AI depth={depth1}",
        label_b=f"AI depth={depth2}",
        matches=matches,
        size=size,
        verbose=verbose,
    )
