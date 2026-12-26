# Lantern

Software that turns music into films.

Give it a song. It listens, finds the beat, the drums, the tune, the quiet parts and the big parts, and builds a night around it: a village on a frozen lake, people with lanterns, northern lights, and fireworks that go off exactly when the drums do. Or it leaves the village behind and turns the song into pure light and shadow. You get back a finished video with your song on it.

This is the tool, not the videos. Every film it makes can be made again, or made differently, from what is in here.

Made by Christopher (Noise Productions) and Claude, December 2026.

## How to use it (no code needed)

Open a chat with Claude, attach this repo and an audio file, and say something like:

> Make a Lantern film to this song. Title: "Our Song".

Any common audio file works: mp3, wav, m4a, flac, ogg, or a video with sound in it. Claude reads `CLAUDE.md` in this repo, which explains how to run everything.

Things you can ask for:

- a title, a name under it, and words at the end
- the elk of light walking across the sky at a moment you choose
- the storm look, the fireworks look or the shadows look
- another version of the same song (every number gives a different show)
- a small, quick draft first, to see if you like it
- only a part of the song

## The looks

It picks between fireworks and storm by listening, or you can say which you want. The others you ask for by name.

- **Fireworks.** A New Year's show over the frozen lake. For most music.
- **Storm.** For heavy music. The sky turns red, lightning lands on the big hits, the ice cracks open into jaws, and a giant elk with burning antlers rises behind the mountains and nods to the beat. When the song drops out, the whole world freezes: the snow hangs still, everything turns to ice, and he turns his head to look at you. Then the drop breaks it open again.
- **Shadows.** No place and nobody in it. One lamp, haze, a wet concrete floor, and a harp made of light. Every plucked note bends its own string and lets a beam out. It starts small and dark. At the first big storm the harp turns out to be as big as a hall, with walls of strings and searchlights to the ceiling. A violin or a singer becomes a gold string stretched across all the others, and it pulls the lamp apart into colours, so every beam and every shadow is in colour. Made for harp, violin, piano, guitar: anything plucked, with a deep bass under it.

- **The angel and the Maw.** Cosmic horror, for heavy songs with long silences. A wheel of blades and eyes fills the sky, and the whole lake turns out to be rings of teeth. The quiet belongs to the sky, the heavy belongs to the lake, and at the end you find out what they really are. Say "use the duel look".
- **The whale.** A deep-water studio with a whale made of bones and harp strings, built for *Harp and Grime*.
- **The forest.** Honeysuckle Hollow with real light: sun through the leaves, haze, wet stones, glass dew. The whole place can be crushed into blocks, big or small, and healed again, on the beat. Built for *Bitcrushed Terror*, with the little monster from its cover.

## What it hears (fireworks look)

| In the song | On the lake |
|---|---|
| Low drums | Big bursts high in the sky |
| Sharp drums, claps | White fans of fire from the ice |
| Small bright sounds (cymbals, shakers) | Comets running along the ice |
| The tune | Little lights: the higher the note, the higher the light |
| Quiet parts | Snowflakes, slow gold, brighter northern lights |
| The biggest part | One long take, fire along the whole lake |
| The last big sound | The golden crown |
| A chorus that comes back | Comes back in the same colours |

The great tree breathes with every beat, and the camera only cuts on the first beat of a bar.

## What it hears (shadows look)

| In the song | In the light |
|---|---|
| Every plucked note | Its own string bends, shines and swings its beam. Low notes left, high notes right. C strings are red and F strings are blue, as on a real harp |
| Deep bass hits | The lamp goes off like a shell behind a black disc, the strings whip, the floor glows in its cracks |
| Fast runs of bass | The light holds instead of blinking |
| Sharp drums | The wheel of shadow in front of the lamp jumps round a step |
| The long voice (violin, singer) | A gold string that bends up and down with the tune. More join it |
| Silence before a drop | Black |
| The last big hit | Everything at once, then the light closes to a ring, to a point, to nothing |

## How long it takes

About one second of work per picture, 30 pictures per second of film, shared between the processors. On a small two-processor cloud machine a 3½-minute song takes about an hour. A draft takes about a third of that.

## What it can't do

- Songs with no beat at all (slow, drifting strings) still work, but the timing follows the notes instead of a steady pulse.
- Very slow or very fast songs are sometimes counted at double or half speed. The film still lands on the beat. If it feels wrong, say how fast the song is.
- It shows what it was built with: nine winter places, the village people, the walker in the red cloak, the elk, the fireworks, the harp of light. New places have to be modelled first, in `blender/`.
- The storm and shadows looks have strong flashing light. They are tested against the usual safety guideline (no more than three big flashes in any second), but people who are sensitive to flashing light should still be warned.
- If you put a film online, make sure you are allowed to use the song.

## What is in here

| Folder | What it is |
|---|---|
| `lantern.py` | The one command that does everything |
| `engine/` | The listener, the choreographers, the painter, the fireworks, the storm, the light and shadow, the music maker |
| `places/packed/` | Nine finished places, every lamp stored as its own layer of light |
| `films/` | Two films made by hand: *The Light Comes Back* and *Midnight on the Ice* |
| `creatures/` | A whale: her skeleton bone by bone, 47 harp strings, and the body of light they wake |
| `blender/` | How the places, trees, houses and people were modelled |
| `data/` | The people, the elk, the lettering |

## For anyone at a keyboard

```
sh setup.sh
python3 lantern.py song mysong.mp3 --title "My Song" --draft
python3 lantern.py song mysong.mp3 --title "My Song"
python3 lantern.py song mysong.mp3 --style shadows
python3 lantern.py help
```

Needs Linux, Python 3, gcc and ffmpeg. No graphics card.

## Credits

Light and grain removal in the deep-water studio: Intel Embree and Open Image Denoise, both Apache 2.0 (fetched by `build_deep.sh`, not stored here). Lettering: Cormorant Garamond and Marcellus, both under the SIL Open Font License (see `data/fonts/licenses`). Everything else, the pictures, the music and the code, was made for this project.
