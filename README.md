# Lantern

Software that turns music into winter films.

Give it a song. It listens, finds the beat, the drums, the tune, the quiet parts and the big parts, and builds a night around it: a village on a frozen lake, people with lanterns, northern lights, and fireworks that go off exactly when the drums do. You get back a finished video with your song on it.

This is the tool, not the videos. Every film it makes can be made again, or made differently, from what is in here.

Made by Christopher (Noise Productions) and Claude, December 2026.

## How to use it (no code needed)

Open a chat with Claude, attach this repo and an audio file, and say something like:

> Make a Lantern film to this song. Title: "Our Song".

Any common audio file works: mp3, wav, m4a, flac, ogg, or a video with sound in it. Claude reads `CLAUDE.md` in this repo, which explains how to run everything.

Things you can ask for:

- a title, a name under it, and words at the end
- the elk of light walking across the sky at a moment you choose
- the storm look or the fireworks look
- another version of the same song (every number gives a different show)
- a small, quick draft first, to see if you like it
- only a part of the song

## Three looks for a whole film

It picks fireworks or storm by listening, or you can say which you want. The third one you have to ask for.

- **Fireworks.** A New Year's show over the frozen lake. For most music.
- **Storm.** For heavy music. The sky turns red, lightning lands on the big hits, the ice cracks open into jaws, and a giant elk with burning antlers rises behind the mountains and nods to the beat. When the song drops out, the whole world freezes: the snow hangs still, everything turns to ice, and he turns his head to look at you. Then the drop breaks it open again.

- **The angel and the Maw.** Cosmic horror, for heavy songs with long silences. A wheel of blades and eyes fills the sky, and the whole lake turns out to be rings of teeth. The quiet belongs to the sky, the heavy belongs to the lake, and at the end you find out what they really are. Say "use the duel look".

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

## Pieces: ways of seeing music

The three looks above are whole films in one winter world. **Pieces** are smaller and freer: each one is a way of seeing music that works with *any* song, in *any* shape (wide for a film, square, or tall for a phone), and they can be mixed. They hear every single note, not only the beat. If you have the MIDI file of the song (your music program can export it), put it beside the song with the same name and they know every note exactly.

| | Piece | What the music does |
|---|---|---|
| <img src="docs/pieces/window.jpg" width="220"> | **window** | A cathedral rose window that is secretly a keyboard. The sun finds one pane for every note |
| <img src="docs/pieces/sand.jpg" width="220"> | **sand** | Sand on a singing metal plate. Every note draws its own figure, drums throw the sand up |
| <img src="docs/pieces/water.jpg" width="220"> | **water** | Black water at night. Every note is a drop, and the rings break the moon into light |
| <img src="docs/pieces/ink.jpg" width="220"> | **ink** | Coloured inks fall into clear water, a drop for every note, and the water remembers them all |
| <img src="docs/pieces/land.jpg" width="220"> | **land** | The song is a country. You fly over its mountains and see what is coming |
| <img src="docs/pieces/frost.jpg" width="220"> | **frost** | Ice ferns grow on a night window, one for every note |
| <img src="docs/pieces/flock.jpg" width="220"> | **flock** | Ten thousand starlings at dusk fly as one thing. The tune lifts them, strong beats run through them |
| <img src="docs/pieces/clock.jpg" width="220"> | **clock** | Inside an astronomical clock far too big to understand. At midnight everything lines up |
| <img src="docs/pieces/sparks.jpg" width="220"> | **sparks** | Sixty thousand sparks that gather into words, a countdown, a photo, a logo or the lyrics |
| <img src="docs/pieces/night.jpg" width="220"> | **night** | Any other piece, hung in the sky over the frozen lake and mirrored in the ice |

Things you can ask Claude for:

- *"Make a programme of my song with ink, then flock, then clock."* One piece after another; they change when the song does.
- *"Make a tall version for my phone."*
- *"Make a loop of sand from the chorus, four bars."* It plays for ever without a seam. Good behind a stage, on a screen at a party, or on a song page.
- *"Make a cover picture from window, with the title."*
- *"Count down from ten over the lake and write 2027 at midnight."*
- *"Show the lyrics in sparks."* Send the lyrics with times (an `.lrc` file).
- *"Write our names in sparks, then turn into this photo."*

`PARTS.md` lists every other part in the box.

## How long it takes

About one second of work per picture, 30 pictures per second of film, shared between the processors. On a small two-processor cloud machine a 3½-minute song takes about an hour. A draft takes about a third of that.

## What it can't do

- Songs with no beat at all (slow, drifting strings) still work, but the timing follows the notes instead of a steady pulse.
- Very slow or very fast songs are sometimes counted at double or half speed. The film still lands on the beat. If it feels wrong, say how fast the song is.
- It shows what it was built with: nine winter places, the village people, the walker in the red cloak, the elk, the fireworks. New places have to be modelled first, in `blender/`.
- The storm look has lightning and strong red light. It is tested against the usual safety guideline (no more than three big flashes in any second), but people who are sensitive to flashing light should still be warned.
- If you put a film online, make sure you are allowed to use the song.

## What is in here

| Folder | What it is |
|---|---|
| `lantern.py` | The one command that does everything |
| `engine/` | The listener, the two choreographers, the painter, the fireworks, the storm, the music maker |
| `places/packed/` | Nine finished places, every lamp stored as its own layer of light |
| `pieces/` | The pieces: ways of seeing music that work with any song and any shape |
| `films/` | Films made by hand: *The Light Comes Back*, *Midnight on the Ice*, *Eight Pieces*, which shows the pieces, and *The Final Note*, a New Year countdown |
| `blender/` | How the places, trees, houses and people were modelled |
| `data/` | The people, the elk, the lettering |

## For anyone at a keyboard

```
sh setup.sh
python3 lantern.py song mysong.mp3 --title "My Song" --draft
python3 lantern.py song mysong.mp3 --title "My Song"
python3 lantern.py pieces
python3 lantern.py piece sand mysong.mp3 --shape tall
python3 lantern.py programme mysong.mp3 --pieces ink,flock,clock
python3 lantern.py help
```

Needs Linux, Python 3, gcc and ffmpeg. No graphics card.

## Credits

Lettering: Cormorant Garamond and Marcellus, both under the SIL Open Font License (see `data/fonts/licenses`). Everything else, the pictures, the music and the code, was made for this project.
