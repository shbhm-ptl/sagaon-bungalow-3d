#!/bin/sh
# One script for the whole project. Works on a Mac with Blender installed, and on a Linux machine without a screen.
#   ./run.sh setup      get what is missing
#   ./run.sh model      plan -> 3D shapes            (needs Node)
#   ./run.sh blend      3D shapes -> bungalow_plan_10.blend
#   ./run.sh open       open the model in Blender    (Mac)
#   ./run.sh pictures   render pictures into renders/   e.g.  ./run.sh pictures --cam 10,21 --samples 512
#   ./run.sh video mac  render the 2-minute walkthrough. Up to three Macs can share it: ./run.sh video mac, video work, video mini
#   ./run.sh join       put the frames together into one video. Name the other Macs or folders to copy frames from first: ./run.sh join mini ~/Downloads/video
#   ./run.sh measure    measure the finished model and compare it with the plan
#   ./run.sh web        make the browser version, out/Sagaon_Bungalow_Plan_10.html
#   ./run.sh film       film the quick 720p walkthrough of Plan 10 from the browser version (needs Google Chrome and ffmpeg)
#   ./run.sh drawings   make the drawing set for the engineer, plans/Plan_10.pdf
#   ./run.sh options    draw Plans 10, 11 and 12, plans/Plans_10_11_12.pdf
#   ./run.sh all        model + blend + web
set -e
cd "$(dirname "$0")"
APP=/Applications/Blender.app/Contents/MacOS/Blender
blender_run() {   # script, then its arguments
  s=$1; shift
  if [ -n "$BLENDER" ]; then "$BLENDER" -b --python-exit-code 1 --python "$s" -- "$@"
  elif [ -x "$APP" ]; then "$APP" -b --python-exit-code 1 --python "$s" -- "$@"
  elif command -v blender >/dev/null; then blender -b --python-exit-code 1 --python "$s" -- "$@"
  else python3 "$s" "$@"; fi
}
case "$1" in
  setup)
    npm install
    if [ "$(uname)" = Darwin ]; then
      [ -x "$APP" ] || echo "Install Blender 5.3 from https://www.blender.org/download/ and put it in Applications."
    else python3 -m pip install bpy==5.3.1 pillow scipy fonttools brotli; fi
    python3 -m pip install numpy opencv-python-headless reportlab pillow   # for the drawings
    ;;
  model) model/build.sh ;;
  blend) blender_run blender/build_blend.py ;;
  open) open -a Blender bungalow_plan_a.blend ;;
  pictures) shift; blender_run blender/render.py "$@" ;;
  video)
    shift; [ -x "$APP" ] || [ "$(uname)" != Darwin ] || { echo "Blender is not in Applications yet. Get it from https://www.blender.org/download/"; exit 1; }
    if command -v caffeinate >/dev/null; then caffeinate -i -s -w $$ & fi   # keeps the Mac awake while this runs
    blender_run blender/video.py "$@" | grep --line-buffered -E '>>>|^Using|rror|Traceback|  File |Use:|not fully' ;;
  join)
    shift; mkdir -p renders/video
    for from in "$@"; do   # a folder on this Mac, or the network name of another Mac
      echo ">>> Copying frames from $from"
      if [ -d "$from" ]; then cp "$from"/f*.jpg renders/video/
      else rsync -a --include='f*.jpg' --exclude='*' "$from:code/sagaon-bungalow-3d/renders/video/" renders/video/; fi
    done
    blender_run blender/join.py | grep -E '>>>|rror' ; [ "$(uname)" != Darwin ] || open -R renders/Sagaon_Bungalow_Plan_A_walkthrough.mp4 2>/dev/null || true ;;
  measure) blender_run blender/measure.py ;;
  web) python3 web/bake.py 01 && python3 web/patch.py light && node web/export.mjs && python3 web/pack.py ;;
  film) python3 web/film.py run && python3 web/film.py join ;;
  drawings)
    FOR=drawing node model/scene.mjs && python3 tools/drawings/views.py
    if [ "$PLAN" = plan_9 ]; then python3 tools/drawings/sheets.py; else python3 tools/drawings/set10.py; fi ;;
  options) python3 tools/drawings/options.py pictures ;;
  all) model/build.sh && blender_run blender/build_blend.py && "$0" web ;;
  *) sed -n 2,15p "$0" ;;
esac
