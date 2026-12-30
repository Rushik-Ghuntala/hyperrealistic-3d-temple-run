#!/bin/sh
cd "$(dirname "$0")/out"
for f in stone cloth leather;do cwebp -quiet -q 86 ${f}_c.png -o ../../src/tex/$f.webp;cwebp -quiet -q 90 ${f}_n.png -o ../../src/tex/${f}n.webp;done
