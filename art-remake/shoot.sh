G=../../../work/engine/Godot_v4.8-stable_win64_console.exe
[ "$2" = import ] && timeout 50 "$G" --path game --headless --import 2>&1 | grep -iE "error|warn"
timeout 50 "$G" --path game --audio-driver Dummy --script ../shots.gd -- $1 2>&1 | grep -vE "^$|Godot Engine" | head -20
