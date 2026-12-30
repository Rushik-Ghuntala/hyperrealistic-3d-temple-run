# Hyperrealistic 3D Temple Escape
An original 3D endless runner for the browser. All models, characters and sounds are original.

Build output:
- `dist/` is the website: page, game code, 3D data, icons, `robots.txt`, `sitemap.xml`. Vercel serves this folder as it is.
- `offline/hyperrealistic-3d-temple-escape.html` is the whole game in one file; it opens without internet.
- The web address is the `SITE` line at the top of `build.mjs`. Change it there and rebuild; every tag, robots.txt and sitemap follow.

Controls: left/right (or swipe) change lane and turn at walls · up jump · down slide · E (or tap the gauge) ember rush · P pause.

- `node build.mjs` builds both
- `sh art/all.sh` resculpts every mesh in Blender (about 20 s); `art/tex.py` then `art/pack.sh` remake the stone, cloth and leather textures
- `src/course.js` road, obstacles, scenery · `src/hero.js` run cycle and sash · `src/beast.js` the Undermason · `src/lib.js` surface shaders · `src/film.js` sky, water, camera effects · `src/sfx.js` sound and music · `src/main.js` rules, camera, input
- Leaf, moss and bark textures come from the earlier Flappy Bird project; everything else was made for this game
- Testing: open with `#hold`, then `__e.soak(20)` lets the bot run 20 random courses

## Lands, runners and menus
- `src/worlds.js` holds the light, air, ground cover, water and weather of the five lands. New runs open on the High Causeway. The road changes land every four straights.
- `src/runners.js` holds the four runners: outfit, colours, perk and price. Outfits are the `h0`-`h3` meshes from `art/hero.py`.
- `art/start.py` sculpts the High Causeway: paved road tiles, carved parapet, the Ember Gate, lantern arches, beacons, gatehouse, crags and jars. `gate()` and `high()` in `src/course.js` decide what stands where.
- The rope slide: `art/rope.py` sculpts the timber frames, the running handle and the broken road ends; `src/rope.js` holds the rope's curve and the ride's numbers; `slide()` in `src/course.js` places it (always the second straight of a run that opens here, then about half the later ones, never two in a row); `hang()` and `swing()` in `src/main.js` do the catch, ride, release and pendulum.
- The giant works: `art/grand.py` sculpts the city fronts, colossi, sky gates, chain bridges and far citadels; `grand()` in `src/course.js` places them. Far copies (`...L`) are swapped in by distance.
- The gauge, plaques and coin icon are sculpted and rendered by `art/hud.py` (`WHAT=gauge|gaugeon|plate|coin`) and saved to `src/tex/hud_*.webp`. Coins fill the gauge; `rush()` in `src/main.js` starts the ember rush, which never ends at a gap, turn or rope.
- `bakeClouds()` in `src/film.js` works out the clouds once per land; the road reflections are `shine()` in the same file.
- `src/high.js` holds the sea of cloud, the birds, and the coins (relief, gold, glints and pickup flash are all generated from one height function, `relief`). Large coins are worth five.
- `src/pack.js` packs the meshes without loss; `build.mjs` stops if a single corner would change.
- `art/more.py` sculpts the moving hazards (bell, millstone, fire vent) and the pieces that dress each land.
- Clothing in `art/hero.py` is draped with Blender's cloth simulation; results are cached in `art/out/drape_*.npy`.
- Music and sound have separate switches (buttons, or the M and N keys).
- Each runner in `src/runners.js` has a `build` (height, chest, waist, shoulders, arms) applied to the shared skeleton in `src/hero.js`.
- Skin, eyes, hair, weave and leather are drawn in the material shader in `src/lib.js`.
- Hair is three kinds of mesh, told apart by the material value in `aC.a`: flat locks (`RIB`, drawn as fine strands by the shader), stacked shells for cropped hair and beards (`SHELL`), and braids (`ROPE`). `swept`, `fuzz` and `strand` in `art/hero.py` make them.
- Eyelids melt into the face through `o.melt` (see `finish` in `art/kit.py`), so they share its normals and shade.
- The nearest person casts from a separate 1024 px shadow map (`heroShadow` in `src/main.js`, `heroSh` in `src/lib.js`), on themself and on the ground.
- `Hero.face` moves the eyes and blinks. The lid heights it uses are the last two numbers of each `dye`.
- `FACES` in `art/hero.py` holds every measurement of the four heads (bone structure, eyes, brows, nose, mouth, ears, age). Freckles, age, eye and lip colours are the last entries of each `dye` in `src/runners.js`.

## Running and world realism
- `src/hero.js`: longer, heavier strides at speed; each runner has a `gait` in `src/runners.js` (cadence, bounce, sway, arm swing, lean).
- `src/main.js`: `foot()` places a boot print and kicks up snow, ash, spray or dust at each step; `prints` holds the last 28 prints.
- `src/lib.js` (`ENVF`): close-up stone grain, lichen, angular Kiln cracks, snow lumps and crystals; `heroSh()` also carries drifting cloud shade.
- `src/film.js`: short-shutter motion blur, soft far distance, heat haze in the Kiln.

## The Undermason
- `art/beast.py` sculpts it on real centipede anatomy: `seg` (one body ring), `legU`/`legL`/`legT` (leg parts), `feel` (one bead of a feeler), `bhead`, `mand` (venom claw).
- `src/beast.js` bends one curve through all the rings, solves each leg to a foot that stays locked where it landed, and reports landings in `hits` for dust.
- `BEASTF` in `src/lib.js` draws stone hide, joint skin, horn, eyes and throat.

## Obstacles and coins
- `art/obst.py` sculpts every obstacle (fallen column, lintel, ember shrine, fire bowl, rubble, bell and frame, millstone, fire vent) and the broken edges of gaps (`lip`, `lipA`, `lipB`). Each is made at full detail, then slimmed; `name_` is the light version used beyond 19 m. The older versions in `world.py` and `more.py` are blanked by `build.mjs`.
- `OBSF` in `src/lib.js` draws worn stone, oak, iron, bronze, charred stone and coals. The wear channel is baked from where edges stick out.
- `coinSet` in `src/high.js` strikes, scratches and dents the coins; nearby coins cast shadows.
