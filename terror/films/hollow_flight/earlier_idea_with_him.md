# Earlier idea, dropped by Christopher on 30 December 2026: the Hollow with the little furball as guide

A two-minute nature documentary about Honeysuckle Hollow. **Being talked through with Christopher: nothing here is decided until he says so, and nothing of the film is drawn yet.**

## What Christopher said (30 December 2026)

- The woods, their detail and his exploring are the focus. He is the reason the camera looks where it looks. It should feel like a nature documentary.
- Start very high over Aethermoor and zoom down into Honeysuckle Hollow. He is by the creek, looking at the water and the fish. Words like a silent film. Sometimes the camera is his eyes, very close: fish, a moth or butterfly, the fungus on the bark. Then he goes and does a thing.
- He is a little furball, **not a dog**. No straight front arms, no paw, no sniffing.
- The song piece is 0:33.4 to 2:33.4 of "8-Bit Évasion" (second version): he agreed.
- Finished film in 1080p, every picture drawn much bigger and shrunk.

## The idea

A calm narrator knows every living thing in the Hollow except one: a small black furball with one known habit. He looks. He goes so close to the bracket fungus that his own shadow covers it and he can see nothing. He notices, and moves over. The sun comes in and shows what goes on there all the time: spores pouring down like gold smoke. A second habit is written down. (True: falling spores can be seen in a low beam of light against something dark.)

## Picture by picture (film time)

| | Time | What we see | Words |
|---|---|---|---|
| 1 | 0:00 | All of Aethermoor from 36 km up, early sun | Aethermoor. 166 islands. We are looking for one stream. |
| 2, 3 | 0:10.7 | We hang, then fall on the big blow at 0:14.1, into a white cloud | |
| 4 | 0:18.7 | Through pink leaves, down to a small black ball by the creek | Honeysuckle Hollow. Early morning. |
| 5 | 0:22.3 | From hiding: him on his stone, only his eyes move | This animal is not in any field guide. |
| 6 | 0:30 | Through his eyes: the fish under the water | Known habits: one. He looks. |
| 7 | 0:37 | From under water: a staring contest. The song blinks at 0:40.2 and 0:44.3, and so does he | Shiners have no eyelids. He cannot win. |
| 8 | 0:44.3 | Among the fish. A shadow slides over, they are gone | |
| 9 | 0:48.2 | The whole ball tips back to look up | |
| 10 | 0:52.4 | What made the shadow: a moon moth, resting on mossy bark. A long look | A grown moon moth never eats. It lives about a week. |
| 11 | 1:00.4 | He follows it, under toadstools taller than he is | |
| 12, 13 | 1:04.5 | Through his eyes: glowing gills, then a web with dew. The song holds its breath | |
| 14 | 1:10.6 | The great old tree | |
| 15 | 1:14.6 | Through his eyes: velvet fungus on the bark | One big bracket can drop thirty billion spores a day. |
| 16 | 1:19.4 | His huge eyes, seen from the fungus | He cannot see a single one. |
| 17 | 1:23.4 | Through his eyes: his own round shadow lies on it. He moves over, the light slides in with the four climbing notes | |
| 18 | 1:27.8 | The peak: the whole Hollow full of gold in the sunbeams | |
| 19 | 1:33 | The dust pours and drifts out over the creek | This goes on day and night, whether anyone looks or not. |
| 20 | 1:41 | Him, one furball to the side | Known habits: two. He moves out of the way. |
| 21 | 1:47.9 | Night under water | The shiners are asleep now, with their eyes open. |
| 22 | 1:52 | The Hollow glows at night. His two eyes close at 1:56 and he cannot be told from the wood | NOIZY STUDIO PRODUCTIONS |

## Ask him

- Is "he moves out of the way" the thing he does? The other ideas: hold a claw up for a young vine that is looking for something to hold (close to Film 1), or lift a wet moth out of the creek (more adventure).
- Where on the map the Hollow lies. It is not on his Aethermoor map. The sketch uses the honeysuckle woods near x 14405, z 9938.
- The pink of those woods seen from high up is a tint added here. On his map they turn pink only below about 1 km.

## What was built for the test pictures

- `hollow/`: the Hollow without blocks, fish that can be lifted out and placed, water you can go under (`wood_underwater.patch` for `engine/wood.cpp`), a new velvet bracket fungus. `shots.py` lists every kept camera.
- `sketch/`: `spore.py` falling dust that shows only where light reaches it, `fin.py` and `gold.py` the last test pictures, `sketch.py` the moving storyboard with the words and his furry eyelids.
- `aether/`: the fall over Aethermoor in morning light (`pose.js` gives the camera for any height), clouds, blossom tint. Goes with `voyage/film` in the Digital studio and `Aethermoor-Tidemark.html` in Thariea-system-maps.

The scripts still carry the folder names of the computer they were made on (`/tmp/claude-0/...`): change those first. No pictures, films or songs are kept here.

## Measured

- One 1080p picture: 10 s the usual way, 39 s with light at 1080p and edges at 4K, 100 to 170 s with everything at 4K (four processors, partly shared). The middle way looks almost the same as the last; use the last only for water and the closest looks. Rough guess for the whole film: about a day.
- Not tested yet: anything moving (swimming, ripples, a blink, falling dust, leaves at the lens).

## To mend before drawing

The fish's side fins are flat plates. Closed eyes look like black goggles: fine for a blink, not for long. A grey seam under his mouth when he tips back. Dew on leaves looks like dark beads (the web is fine). Below about 1 km the map looks like a game: be in the cloud by then.
