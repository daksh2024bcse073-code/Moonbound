# Moonbound

## How to play

Press H on the title screen or during a run for an illustrated guide. H or Esc closes the guide and returns to the previous screen. The game freezes while you read.

Press Enter to start running automatically. Tap Space to leap over green zombies and fast red sprinters. Press Space again in the air for extra height. Run under ghosts and hold S to duck under bats. One collision ends your run. Press R to retry or Esc to choose another runner.

The mint bar shows progress to the next level. Try to beat your distance record while collecting stars for a separate score.
Survive as far as you can in a moonlit forest. Jump over green zombies and faster red sprinters. Stay on the ground to pass under ghosts. Your longest distance is saved in ~/.moonbound-best when writable.

## Run

With Python 3.10–3.13 installed, open a terminal in the extracted Moonbound folder and run

```
python -m pip install -r requirements.txt
python game.py
```

Use python3 if needed. The dependency is Pygame Community Edition, imported as pygame. All graphics are drawn in code.

Choose Ember or Frost with A/D or the arrow keys and press Enter. Both have the same abilities. Move with A/D or left/right. Press Space, W or Up to jump and press again in midair for a second jump. P pauses or resumes. R retries after a collision. Esc returns to character selection.

## Code

Game controls the round and score. Player handles movement and jumping. Sprinter and Ghost inherit from Zombie, with Ghost overriding update for floating movement. Night renders the scrolling forest.

Run tests with `python -m unittest`.

## Night flight update

Hold S or Down to duck under purple bats. In midair the same control dives toward the ground. Release it before jumping. Watch for paired green zombies from level 3 onward. One well-timed jump can clear both.

Collect gold stars for 10 points times your streak multiplier, up to 5x. A missed star resets the streak once it leaves the screen. Star points and longest streak are per run. The saved record still measures distance. Levels advance every 100 m up to level 6.
