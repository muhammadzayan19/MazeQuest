"""Key-aware recursive DFS path finding (BFS has been removed)."""
# =============================================================================
# WHAT THIS FILE IS
# -----------------------------------------------------------------------------
# Path-finding. Given the maze, it answers "what is a route from here to the
# exit?".
#
#   DFS (depth-first search)    - follows one corridor as far as it can, and only
#       backs up ("backtracks") when it hits a dead end. It finds A route, not
#       necessarily the shortest. The game uses it for hints and to check that
#       the level can be finished (Maze.validate).
#
# "Key-aware" means the search remembers which keys it has collected, because a
# locked gate is only passable once its key has been picked up. So the thing the
# search tracks is not just WHERE it is, but WHERE it is plus WHICH KEYS it has.
# =============================================================================

# Lets type hints refer to names defined later in the file.
from __future__ import annotations

# Used to raise Python's recursion limit (DFS calls itself once per tile).
import sys

# Only for describing types to readers/editors; no effect when the game runs.
from typing import FrozenSet, List, Optional, Set, Tuple

# Maze is the level map; Position is "a (row, column) pair".
from maze import Maze, Position

# The map has a few hundred tiles, so the default limit (1000) is close to the
# deepest possible path; raise it to be safe.
sys.setrecursionlimit(10000)

# A search "state" = (where we are, the keys we hold). A frozenset is a set that
# cannot change, which means it can be used inside a tuple that is itself used as
# a dictionary key or stored in another set (regular sets cannot).
State = Tuple[Position, FrozenSet[str]]


def _next_state(maze: Maze, position: Position, keys: FrozenSet[str]):
    """Generate every state reachable in ONE step from (position, keys)."""
    # maze.neighbours gives the up/down/left/right tiles we are allowed to enter
    # (not walls, and not gates we lack the key for).
    for nxt in maze.neighbours(position, keys):
        # Is there a key lying on the tile we step onto? (None if not.)
        found = maze.keys.get(nxt)
        # `yield` hands back one result at a time instead of building a whole list.
        # New keys = the old keys plus the key found here (if any), as a frozenset.
        yield nxt, frozenset(set(keys) | ({found} if found else set()))


def solve_dfs(maze: Maze, start: Optional[Position] = None, goal: Optional[Position] = None,
              initial_keys=()) -> List[Position]:
    """Recursive depth-first search with explicit path backtracking."""
    # Default to the maze's own start and goal.
    start = maze.start if start is None else start
    goal = maze.goal if goal is None else goal
    # States already tried, so we never repeat the same (tile, keys) combination.
    visited: Set[State] = set()
    # The route being built right now. Tiles are added while going forward and
    # removed again when backing out of a dead end (backtracking).
    path: List[Position] = []
    # Keys held at the start, plus a key lying on the start tile if present.
    initial = frozenset(initial_keys) | ({maze.keys[start]} if start in maze.keys else set())

    # A function defined inside another function can use the outer variables
    # (maze, goal, visited, path). "Recursive" means visit() calls itself.
    def visit(position: Position, keys: FrozenSet[str]) -> bool:
        state = (position, keys)
        # Already explored this exact state: give up on this branch.
        if state in visited:
            return False
        # Mark it explored and add the tile to the current path.
        visited.add(state)
        path.append(position)
        # Found the goal: tell every caller up the chain to stop searching.
        if position == goal:
            return True
        # Try each neighbouring state in turn, going deeper before trying the next.
        for nxt, new_keys in _next_state(maze, position, keys):
            if visit(nxt, new_keys):
                return True
        # Every option from here was a dead end: undo this tile and report failure
        # so the caller tries a different direction.
        path.pop()
        return False

    # Start the search; if it succeeded, `path` holds the route, otherwise [].
    return path if visit(start, frozenset(initial)) else []


class MazeSolver:
    """A tiny namespace that exposes the function as MazeSolver.dfs."""

    # staticmethod = a plain function stored on a class (it gets no `self`).
    dfs = staticmethod(solve_dfs)