# src/agents.py
import random
import time
from solver import AlphaBetaSolver


def _collect_empty_cells(engine):
    return engine.get_empty_cells()


class RandomAgent:
    def __init__(self, player):
        self.player = player
        self.last_move_stats = self._build_stats(move=None, candidate_moves=0, elapsed_ms=0.0)

    def _build_stats(self, move, candidate_moves, elapsed_ms):
        return {
            "agent_type": "random",
            "player": self.player,
            "strategy": "Random policy",
            "used_random": True,
            "configured_depth": 0,
            "selected_move": move,
            "candidate_moves": candidate_moves,
            "nodes_visited": 0,
            "elapsed_ms": round(elapsed_ms, 3),
            "search_depth": 0,
            "best_score": None,
        }

    def get_move(self, engine):
        """Collect all empty cells on the board and pick one at random."""
        start_time = time.perf_counter()
        empty_cells = _collect_empty_cells(engine)
        move = random.choice(empty_cells) if empty_cells else None
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        self.last_move_stats = self._build_stats(
            move=move,
            candidate_moves=len(empty_cells),
            elapsed_ms=elapsed_ms,
        )
        return move


class AIAgent:
    def __init__(self, player, depth):
        self.player = player
        self.depth = depth
        self.solver = AlphaBetaSolver(ai_player=player, depth=depth)
        self.last_move_stats = self._build_stats(
            move=None,
            strategy="Alpha-beta search",
            used_random=False,
            candidate_moves=0,
            elapsed_ms=0.0,
            nodes_visited=0,
            search_depth=0,
            best_score=None,
        )

    def _build_stats(
        self,
        move,
        strategy,
        used_random,
        candidate_moves,
        elapsed_ms,
        nodes_visited,
        search_depth,
        best_score,
    ):
        return {
            "agent_type": "ai",
            "player": self.player,
            "strategy": strategy,
            "used_random": used_random,
            "configured_depth": self.depth,
            "selected_move": move,
            "candidate_moves": candidate_moves,
            "nodes_visited": nodes_visited,
            "elapsed_ms": round(elapsed_ms, 3),
            "search_depth": search_depth,
            "best_score": best_score,
        }

    def get_random_move(self, engine):
        """Helper: return a valid random move."""
        start_time = time.perf_counter()
        empty_cells = _collect_empty_cells(engine)
        move = random.choice(empty_cells) if empty_cells else None
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        return move, len(empty_cells), elapsed_ms

    def get_move(self, engine):
        """Choose the next move based on the selected difficulty depth."""
        if self.depth == 1:
            chance_to_random = 0.5
            if random.random() < chance_to_random:
                move, candidate_moves, elapsed_ms = self.get_random_move(engine)
                self.last_move_stats = self._build_stats(
                    move=move,
                    strategy="Random fallback",
                    used_random=True,
                    candidate_moves=candidate_moves,
                    elapsed_ms=elapsed_ms,
                    nodes_visited=0,
                    search_depth=0,
                    best_score=None,
                )
                return move

            move = self.solver.get_best_move(engine)
            solver_stats = dict(self.solver.last_search_stats)
            self.last_move_stats = self._build_stats(
                move=move,
                strategy="Alpha-beta search",
                used_random=False,
                candidate_moves=solver_stats.get("candidate_moves", 0),
                elapsed_ms=solver_stats.get("elapsed_ms", 0.0),
                nodes_visited=solver_stats.get("nodes_visited", 0),
                search_depth=solver_stats.get("search_depth", 0),
                best_score=solver_stats.get("best_score"),
            )
            return move

        move = self.solver.get_best_move(engine)
        solver_stats = dict(self.solver.last_search_stats)
        self.last_move_stats = self._build_stats(
            move=move,
            strategy="Alpha-beta search",
            used_random=False,
            candidate_moves=solver_stats.get("candidate_moves", 0),
            elapsed_ms=solver_stats.get("elapsed_ms", 0.0),
            nodes_visited=solver_stats.get("nodes_visited", 0),
            search_depth=solver_stats.get("search_depth", 0),
            best_score=solver_stats.get("best_score"),
        )
        return move
