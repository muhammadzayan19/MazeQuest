"""Play MazeQuest in the terminal: a simple text version of the same game."""
# =============================================================================
# WHAT THIS FILE IS
# -----------------------------------------------------------------------------
# A second way to play the game, using plain text instead of a pygame window.
# It has no rules of its own: it uses the normal Maze and Game objects, so the
# walls, key, gate, treasure and timer work exactly like the real game.
#
# The map is printed with the same letters maze.py uses:
#   #  wall      .  floor     S  start     E  exit
#   K  key       D  gate      T  treasure  @  you
#
# Run it with:   python terminal_player.py
# Type a letter and press Enter:
#   w = up, s = down, a = left, d = right, h = hint, q = quit
# You can type several letters at once, e.g. "wwd" = up, up, right.
# =============================================================================

# The level map and the rules of a play-through (shared with the pygame version).
from maze import Maze
from game_logic import Game

# Which direction each letter means, as (row change, column change).
# Row numbers grow DOWNWARDS, so "up" is -1 in the row.
MOVES = {"w": (-1, 0), "s": (1, 0), "a": (0, -1), "d": (0, 1)}


def draw(game):
    """Print the map and a status line."""
    # Shorter name for the map.
    maze = game.maze
    # An empty line separates this picture from the previous one.
    print()
    # Go through the map one row at a time, top to bottom.
    for r in range(maze.rows):
        # The text of this row is built up tile by tile.
        line = ""
        # Go through the tiles of the row, left to right.
        for c in range(maze.cols):
            # Start with the letter stored in the grid ('#', '.', 'S', 'K'...).
            tile = maze.grid[r][c]
            if (r, c) == game.position:
                # The hero stands here.
                tile = "@"
            elif (r, c) == game.hint_position:
                # The hint points at this tile.
                tile = "*"
            elif tile == "K" and game.keys:
                # The key has been picked up, so show plain floor.
                tile = "."
            elif tile == "T" and (r, c) in game.collected_treasures:
                # This chest has been opened, so show plain floor.
                tile = "."
            # Add the tile plus a space (the space makes the map look square).
            line += tile + " "
        # Print the finished row.
        print(line)
    # Whole seconds left on the timer.
    seconds = int(game.remaining)
    # Status line: time as minutes:seconds, steps taken, key and gold.
    # // is whole-number division, % is the remainder, :02d pads to two digits.
    print(f"Time {seconds // 60}:{seconds % 60:02d}   Moves {game.stats.moves}   "
          f"Key {'yes' if game.keys else 'no'}   Gold {game.stats.treasure_score}")
    # The game's own message (objective, pickups, bumping into a wall).
    print(game.current_message)


def main():
    """Run the game until the player wins, runs out of time, or quits."""
    # Build the map and start a play-through on it.
    game = Game(Maze.handcrafted())
    # Keep going until the run is over.
    while not game.won and not game.expired:
        # Show the map.
        draw(game)
        # Wait for the player to type something and press Enter.
        # strip() removes spaces and lower() makes "W" the same as "w".
        try:
            command = input("w/a/s/d = move, h = hint, q = quit > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            # Ctrl+C or a closed input: treat it as quitting.
            command = "q"
        # Handle each typed letter in turn.
        for letter in command:
            if letter == "q":
                # Say goodbye and stop the program.
                print("Goodbye.")
                return
            elif letter == "h":
                # Ask the solver for the next tile and mark it on the map.
                game.hint_position = game.request_hint()
            elif letter in MOVES:
                # Unpack the (row change, column change) pair with * and let
                # the game rules decide whether the step is allowed.
                game.move(*MOVES[letter])
    # The loop ended, so the run is over: show the final map and the result.
    draw(game)
    if game.won:
        # Compare the player's steps with the shortest possible number.
        print(f"VICTORY! {game.stats.moves} moves (shortest possible: {game.stats.optimal_moves}).")
    else:
        print("TIME IS UP.")


# This is True only when the file is run directly (python terminal_player.py),
# not when another file imports it.
if __name__ == "__main__":
    main()
