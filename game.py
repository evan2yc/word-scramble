#!/usr/bin/env python3
import random
import time
import json
import os

WORDS = [
    "python", "scramble", "keyboard", "puzzle", "terminal",
    "penguin", "dolphin", "cactus", "algebra", "blanket",
    "chicken", "dolphin", "eclipse", "frisbee", "glacier",
    "hammock", "igloo", "jigsaw", "kayak", "lantern",
    "muffin", "noodle", "octopus", "pretzel", "quartz",
    "rocket", "sphinx", "torpedo", "ukulele", "vortex",
    "walrus", "xylophone", "yogurt", "zeppelin", "cobalt",
    "dagger", "elbow", "fudge", "goblin", "hobbit",
    "inkwell", "jester", "knapsack", "lemon", "mango",
    "nectar", "orbit", "parrot", "quarry", "radish",
]

SCORES_FILE = os.path.join(os.path.dirname(__file__), "scores.json")
GAME_DURATION = 60


def load_high_score():
    if os.path.exists(SCORES_FILE):
        with open(SCORES_FILE) as f:
            return json.load(f).get("high_score", 0)
    return 0


def save_high_score(score):
    current = load_high_score()
    if score > current:
        with open(SCORES_FILE, "w") as f:
            json.dump({"high_score": score}, f)
        return True
    return False


def scramble(word):
    letters = list(word)
    while True:
        random.shuffle(letters)
        scrambled = "".join(letters)
        if scrambled != word:
            return scrambled


def clear():
    os.system("clear" if os.name == "posix" else "cls")


def draw(scrambled, score, seconds_left, message=""):
    clear()
    bar_total = 30
    filled = int((seconds_left / GAME_DURATION) * bar_total)
    bar = "█" * filled + "░" * (bar_total - filled)

    print("╔══════════════════════════════════════╗")
    print("║         WORD SCRAMBLE BLITZ          ║")
    print("╠══════════════════════════════════════╣")
    print(f"║  Time: [{bar}] {seconds_left:>2}s  ║")
    print(f"║  Score: {score:<29} ║")
    print("╠══════════════════════════════════════╣")
    print(f"║                                      ║")
    print(f"║   Unscramble:  {scrambled.upper():<22} ║")
    print(f"║                                      ║")
    if message:
        print(f"║  {message:<36} ║")
    else:
        print(f"║                                      ║")
    print("╠══════════════════════════════════════╣")
    print("║  Type your answer (or 'skip'):       ║")
    print("╚══════════════════════════════════════╝")
    print("> ", end="", flush=True)


def play():
    pool = WORDS[:]
    random.shuffle(pool)
    score = 0
    word_index = 0
    message = ""

    current_word = pool[word_index % len(pool)]
    scrambled = scramble(current_word)
    start_time = time.time()

    import select
    import sys
    import tty
    import termios

    # Use line-buffered input with a timeout loop
    old_settings = termios.tcgetattr(sys.stdin)
    try:
        # Restore terminal for normal input
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)

        user_input = ""
        last_draw = -1

        while True:
            elapsed = time.time() - start_time
            seconds_left = max(0, int(GAME_DURATION - elapsed))

            if seconds_left != last_draw:
                draw(scrambled, score, seconds_left, message)
                sys.stdout.write(user_input)
                sys.stdout.flush()
                last_draw = seconds_left

            if seconds_left == 0:
                break

            # Check for input with short timeout
            ready, _, _ = select.select([sys.stdin], [], [], 0.1)
            if ready:
                char = sys.stdin.read(1)
                if char == "\n":
                    guess = user_input.strip().lower()
                    user_input = ""
                    if guess == "skip":
                        message = f"Skipped! It was: {current_word}"
                        word_index += 1
                        current_word = pool[word_index % len(pool)]
                        scrambled = scramble(current_word)
                    elif guess == current_word:
                        score += len(current_word)
                        message = f"✓ Correct! +{len(current_word)} pts"
                        word_index += 1
                        current_word = pool[word_index % len(pool)]
                        scrambled = scramble(current_word)
                    else:
                        message = f"✗ Try again!"
                    last_draw = -1
                elif char in ("\x7f", "\x08"):  # backspace
                    user_input = user_input[:-1]
                    draw(scrambled, score, seconds_left, message)
                    sys.stdout.write(user_input)
                    sys.stdout.flush()
                    last_draw = seconds_left
                elif char.isprintable():
                    user_input += char
                    sys.stdout.write(char)
                    sys.stdout.flush()
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)

    return score


def main():
    high_score = load_high_score()
    clear()
    print("╔══════════════════════════════════════╗")
    print("║         WORD SCRAMBLE BLITZ          ║")
    print("╠══════════════════════════════════════╣")
    print(f"║  High Score: {high_score:<24} ║")
    print("║                                      ║")
    print("║  Unscramble as many words as you     ║")
    print("║  can in 60 seconds!                  ║")
    print("║                                      ║")
    print("║  Longer words = more points.         ║")
    print("║  Type 'skip' to skip a word.         ║")
    print("║                                      ║")
    print("╚══════════════════════════════════════╝")
    print("\nPress ENTER to start...")
    input()

    score = play()

    is_new_high = save_high_score(score)
    high_score = load_high_score()

    clear()
    print("╔══════════════════════════════════════╗")
    print("║            TIME'S UP!                ║")
    print("╠══════════════════════════════════════╣")
    print(f"║  Your Score:  {score:<23} ║")
    print(f"║  High Score:  {high_score:<23} ║")
    if is_new_high:
        print("║                                      ║")
        print("║  ★ NEW HIGH SCORE! Nice work!  ★    ║")
    print("╠══════════════════════════════════════╣")
    print("║  Play again? (y/n)                   ║")
    print("╚══════════════════════════════════════╝")
    print("> ", end="")
    again = input().strip().lower()
    if again == "y":
        main()


if __name__ == "__main__":
    main()
