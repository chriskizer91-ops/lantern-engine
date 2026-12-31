# One flight through Honeysuckle Hollow (no title yet)

**Finished and sent to Christopher on 31 December 2026** (1080p and a 720p phone copy, 2:00, 2,880 pictures). He has not said yet what he thinks of it.

Two minutes, one unbroken camera flight from high over Aethermoor down into the Hollow and up again to the stars. **No character. No voice.** A few narrator words hang in the wood beside what they name, so that the song leads. A nature documentary.

## What Christopher said (30 December 2026)

- "Let's actually remove the little bit crush crawler guy and have it just be a narrated exploration of the woods … graceful zooming in and swooping around, kind of like camera flight through the woods … if we have a narrator text the song can shine more … text on the environment, like what's being seen."
- The song piece is 0:33.4 to 2:33.4 of "8-Bit Évasion" (second version). 1080p, every picture drawn much bigger. He knows it takes about 24 hours to draw.
- He saw the rough draft on 30 December 2026 and said: "Yes, go to final".

## The way

| Film time | Where we fly | Words |
|---|---|---|
| 0:00 | All of Aethermoor from 37 km, one long turning drift; leaning over in the near-silence | Aethermoor. 166 islands. We are looking for one wood. |
| 0:14.1 | the giant blow lets go: a banking fall into a white cloud | |
| 0:18.7 | sinking between pink and gold leaves | |
| 0:22.3 | the second blow: out of the leaves, the dive, the long pull-out over the creek | Honeysuckle Hollow |
| 0:30 | low over the water | Duckweed. One of the smallest flowering plants there is. |
| 0:40.2 | through the surface, round the fish | Shiners have no eyelids. They never blink. |
| 0:48.2 | out again, up to the honeysuckle, slowly closer to the moth; it flies ahead at 0:56.5 | A grown moon moth never eats. It has about a week. |
| 1:00 | after it, under the glowing gills, the held breath | A toadstool is only the fruit. The rest lives underground. |
| 1:10.6 | the second wave: one whole turn up and round the great tree, and down again | An old trunk is mostly dead. Its life is skin-deep. |
| 1:22.5 | the velvet fungus in the shade; the light climbs it with the voice: 1:25.2, 26.0, 26.8, 27.8 | Bracket fungus. The gold dust is its spores. |
| 1:27.8 | the peak: back and up into the whole Hollow full of gold beams | |
| 1:33 | a breath of wind carries us down the creek, gold turns to blue | The wood goes on, day and night, whether anyone looks or not. |
| 1:41 | night. Everything glows, a little more with each of four heartbeats | |
| 1:47.9 | under water once more | The shiners sleep with their eyes open. |
| 1:52 | out, up the tree, through the violet crown, stars on 1:56 | NOIZY STUDIO PRODUCTIONS |

Every fact was checked. "Thirty billion spores a day" was taken out: it belongs to another, much bigger fungus.

## Added by us, tell him

The Hollow is not on his Aethermoor map: the fall goes to the big honeysuckle wood near x 16200, z 10700. Its pink, seen from high up, is a tint of ours.

## How it is made

- `flight/`: `path.py` + `seg1…5.py` are the way (seconds, eye, looks at, lens angle), `rig.py` smooths it, leans into turns and clears the plants the lens would touch, `stage.py` is light from morning to night, fish, moth, dust, spores, beams, stars, the surface of the water and the words. `python3 fly.py check | strip A B step | film A B out.mp4`. `draft.py` draws numbered pictures and carries on where it stopped, `join.py` puts sky, wood, words and song together. `BRIEF.md` holds the song's times and the measures of the place.
- `sky/`: the dive in his Aethermoor page. `node draw.js --from 0 --to 18.1 --w 1920 --fps 24 --n 5 --dir out/final`, keys in `keys.js`. `lib-cloud.js` is our copy of `cloud.js`; the cloud maps come from `../aether/mkcloud.py`; `film.js` and `look.js` are the ones in `voyage/film/lib` of the Digital studio.
- `hollow/`: the Hollow without blocks and the water one can go under. `sketch/`, `aether/`: the earlier tests.

`sh prepare.sh` gets a fresh machine ready (libraries, the Hollow, our painter). `flight/` then runs as it is; `SONG=two_minutes.wav` names the cut of the song. `Stage.fine` is the finished quality: several moments in every picture, each a part of a pixel aside.

**The finished film:** `final.py` draws the pictures (number = seconds x 24, the Hollow is 430 to 2879, the sky 0 to 430). `assemble.py REPO SKYDIR SONG.wav OUTDIR [check]` takes the pieces from the helpers, says what is missing, and joins everything with the words over the sky and the song; `PART=1130:1410` makes only that stretch. `flow.py` belongs to it: where the lens or the moth's wings are fast, four moments show as four ghost copies, so it smears each point by exactly the way it moves between two moments. That takes a third of a second a picture and nothing has to be drawn again. `repairs.py` holds the small repairs on the finished pictures (spray, a toadstool's stem, a strand's end, gold dust, the night crossings, an even night sky).

**Still in it, known and small:** fast violet leaves near the end (1:54 to 1:55) show a fine weave if one stops the film; the tip of a petal lies over the moth's wing for a tenth of a second at 0:56.8.

**How long it takes:** 20 to 25 seconds a picture on four processors, about 45 where the lens looks down into still water (pictures 684 to 967 and 2484 to 2577). Give those to the fastest machine first.
 The older tests in `sketch/`, `aether/` and `hollow/` still carry the folder names of the computer they were made on.

**Many hands:** several sessions can draw different parts at once. The finished pieces travel through the private repo `hollow-flight-pieces` (Christopher said yes on 30 December 2026). The song never goes in there. No songs, pictures or films are kept here.
