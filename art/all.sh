#!/bin/sh
# runs every sculpting script; the world is split in 4 parts baked side by side
cd "$(dirname "$0")";BL=/Applications/Blender.app/Contents/MacOS/Blender
run(){ $BL -b -t 2 --python-exit-code 1 --python $1 2>&1|grep -vE '^$|^Blender|quit|^Saved'; }
for p in 0 1 2 3;do PART=$p PARTS=4 run world.py & done;for p in 0 1 2 3 4;do PART=$p PARTS=5 run hero.py & done;for p in 0 1 2 3;do PART=$p PARTS=4 run start.py & done;for p in 0 1 2;do PART=$p PARTS=3 run obst.py & done;run more.py & run rope.py & run beast.py & wait
for p in 0 1 2 3;do PART=$p PARTS=4 run grand.py;done
for w in gauge gaugeon plate coin;do WHAT=$w run hud.py;cwebp -quiet -q 87 -alpha_q 90 out/$w.png -o ../src/tex/hud_$w.webp;done
