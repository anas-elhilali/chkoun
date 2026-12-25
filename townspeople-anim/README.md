# Townspeople animation set
All clips share one skeleton (`rig.py`, bone names follow Godot's humanoid profile), run at 30 fps and play on the spot.

| Clip | Frames | Notes |
|---|---|---|
| idle | 120, loops | breathing, change of leg, rock onto the toes |
| walk | 40, loops | approved. 2.55 m/s |
| run | 32, loops | panicked. 5.2 m/s |
| start | 17 | idle frame 0 to walk frame 0, moves 0.39 m |
| stop | 36 | walk frame 0 to idle frame 0, moves 0.39 m |
| turn_left / turn_right | 26 / 28 | 90 degrees, idle to idle; the game turns the body |
| look_around | 96 | idle to idle |
| caught | 70 | from idle; frames 56-70 repeat for a hold |

- `clips.py`, `walk.py`, `run.py`: the pose tables to tune. `motion.py`: shared curves, leg solving, baking.
- `townspeople_clips.blend`: rig with all nine actions. The `Mover` empty moves the body for preview only.
- `./check.sh name "idle stop"` runs the checks. `clip=demo` is everything joined; `./present.sh` turns its frames into sheets and the video.
