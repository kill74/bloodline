#!/bin/bash
# Record bloodline's TUI via tmux capture-pane, render frames, build a GIF.
set -euo pipefail
SESSION=bloodrec
BIN=/tmp/opencode/bloodline-bin
COLS=88
ROWS=30
DUR=11
FPS=4

tmux kill-session -t "$SESSION" 2>/dev/null || true
tmux new-session -d -s "$SESSION" -x "$COLS" -y "$ROWS"
tmux set-environment -t "$SESSION" BLOOD_TERM_TRUECOLOR 1
tmux set-environment -t "$SESSION" COLORTERM truecolor
tmux send-keys -t "$SESSION" "env -u NO_COLOR BLOOD_TERM_TRUECOLOR=1 COLORTERM=truecolor TERM=xterm-256color $BIN --demo" Enter
sleep 1.2

mkdir -p /tmp/opencode/frames
rm -f /tmp/opencode/frames/*.png

# One capture per interval; keep raw ANSI so colors survive.
interval=$(python3 -c "print(1.0/$FPS)")
for i in $(seq 0 $((DUR * FPS))); do
	ts=$(printf "%03d" "$i")
	tmux capture-pane -p -e -t "$SESSION" >"/tmp/opencode/frames/$ts.ansi" || true
	sleep "$interval"
done

tmux send-keys -t "$SESSION" 'q' 2>/dev/null || true
sleep 0.3
tmux kill-session -t "$SESSION" 2>/dev/null || true
echo "captured $(ls /tmp/opencode/frames/*.ansi | wc -l) frames"

# Render frames to the README GIF. Needs Pillow (pip install pillow) and the
# JetBrains Mono font; edit paths in this script if yours differ.
python3 tools/render-demo-frames.py
