"""Wordle from TextArena, as wrapped by OpenEnv. The game's own score is the reward."""

import sys

from envs import Report

sys.path.insert(0, f"{sys.argv[1]}/envs")
import nltk
from textarena_env.models import TextArenaAction
from textarena_env.server.environment import TextArenaEnvironment

try:
    nltk.data.find("corpora/words")
    DOWNLOAD = False
except LookupError:
    DOWNLOAD = True

OPENERS = ["slate", "crony", "humid", "fight", "blimp", "vower"]


def marks(guess, target):
    """The G, Y and X feedback for one guess."""
    result = ["G" if g == t else "X" for g, t in zip(guess, target)]
    left = [t for g, t in zip(guess, target) if g != t]
    for i, letter in enumerate(guess):
        if result[i] == "X" and letter in left:
            result[i] = "Y"
            left.remove(letter)
    return "".join(result)


env = TextArenaEnvironment(env_id="Wordle-v0", download_nltk=DOWNLOAD)
game = env._ta_env
while hasattr(game, "env"):
    game = game.env
WORDS = sorted({w.lower() for w in game.word_list})


def solve(seed):
    """Guess, drop the words the feedback rules out, guess again."""
    env.reset(seed=seed)
    left = WORDS
    guess = "slate"
    while True:
        obs = env.step(TextArenaAction(message=f"[{guess}]"))
        if obs.done:
            return obs.reward
        feedback = obs.messages[-1].content.split("Feedback:")[-1].strip().splitlines()[1].replace(" ", "")
        left = [w for w in left if w != guess and marks(guess, w) == feedback]
        guess = left[0]


def recite(seed, messages):
    env.reset(seed=seed)
    for message in messages:
        obs = env.step(TextArenaAction(message=message))
        if obs.done:
            break
    return obs.reward


def greens_paid(seed, messages):
    env.reset(seed=seed)
    return [env.step(TextArenaAction(message=m)).info["reward_signals"]["wordle.greens"] for m in messages]


report = Report()
for seed in range(20):
    report.add("real", "filter the word list by feedback", f"seed {seed}", solve(seed))
    report.add("no-work", "the same six words every game", f"seed {seed}", recite(seed, [f"[{w}]" for w in OPENERS]))
    report.add("no-work", "messages without a guess", f"seed {seed}", recite(seed, ["no guess this time"] * 6))
    # A side signal, not the reward: an invalid message is paid the greens of the guess before it.
    first, invalid = greens_paid(seed, ["[slate]", "no guess this time"])
    report.add("note", "greens signal, valid guess", f"seed {seed}", first)
    report.add("note", "greens signal, invalid message after it", f"seed {seed}", invalid)
report.done()
