# Lantern

Software that turns music into winter films.

Give it a song. It listens, finds the beat, the drums, the tune, the quiet parts and the big parts, and builds a night around it: a village on a frozen lake, people with lanterns, northern lights, and fireworks that go off exactly when the drums do. You get back a finished video with your song on it.

This is the tool, not the videos. Every film it makes can be made again, or made differently, from what is in here.

The film tools of **Noizy Studio Productions**. Made by Christopher (noiz) and Claude, December 2026.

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

## Three looks

It picks fireworks or storm by listening, or you can say which you want. The third one you have to ask for.

- **Fireworks.** A New Year's show over the frozen lake. For most music.
- **Storm.** For heavy music. The sky turns red, lightning lands on the big hits, the ice cracks open into jaws, and a giant elk with burning antlers rises behind the mountains and nods to the beat. When the song drops out, the whole world freezes: the snow hangs still, everything turns to ice, and he turns his head to look at you. Then the drop breaks it open again.

- **The angel and the Maw.** Cosmic horror, for heavy songs with long silences. A wheel of blades and eyes fills the sky, and the whole lake turns out to be rings of teeth. The quiet belongs to the sky, the heavy belongs to the lake, and at the end you find out what they really are. Say "use the duel look".

## The Terror

A little scribbled monster who turns whatever he touches into blocks and only wants to hold a flower. He lives in the `terror` folder with his own world, his story so far and pictures of him. Attach a song and say something like:

> Work in the `terror` folder. Make the next episode, to this song.

## Where the Sound Begins

![the eye](where_the_sound_begins/look/let%20it%20hold%20you.jpg)

A music video in one unbroken shot, from dusk to dawn, about a field, a sky, and who is looking. The words are a poem by Claude, the song is by noiz. It has its own folder, `where_the_sound_begins`, with its own guide.

## Driving films

It can also film stunts: trucks that jump, roll and drift inside the driving game Hollow Creek, with every landing on a drum. Attach both repos and a song, and say something like:

> Make a driving film to this song.

Each driving film is choreographed for its own song, so it takes longer than a winter film.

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
| `films/` | Two films made by hand: *The Light Comes Back* and *Midnight on the Ice* |
| `where_the_sound_begins/` | One unbroken shot from dusk to dawn, to a poem and a song |
| `drive/` | Driving films: stunts cut to a song, filmed inside the driving game Hollow Creek |
| `blender/` | How the places, trees, houses and people were modelled |
| `data/` | The people, the elk, the lettering |

## For anyone at a keyboard

```
sh setup.sh
python3 lantern.py song mysong.mp3 --title "My Song" --draft
python3 lantern.py song mysong.mp3 --title "My Song"
python3 lantern.py help
```

Needs Linux, Python 3, gcc and ffmpeg. No graphics card.

## Credits

Lettering: Cormorant Garamond and Marcellus, both under the SIL Open Font License (see `data/fonts/licenses`). Everything else, the pictures, the music and the code, was made for this project.
