# Many hands: several conversations, one video

One computer would have needed about 21 hours to draw a two-minute film. Four of them (three helpers and the main conversation) did it in a little over 5 (*Honeysuckle Hollow*, 31 December 2026). This is how.

**The idea:** the *main conversation* makes the film with Christopher. When he likes the rough draft, *helpers* draw it: other conversations that each take a share. The finished pieces meet in the *drop box*, a private repo on GitHub made only for this film (nothing to do with the Dropbox app). The main conversation puts them together with the song.

---

## For Christopher

### Drawing a film faster

When you like the rough draft, write to the conversation that made it:

> I like the draft. Make the finished film with 3 helpers. Get the newest lantern-engine first and read many_hands.

**What you do:** it needs a new repo. If a form appears, check that it says **Private** and tap Create. If Claude asks to be allowed something else, read it and decide.

**What Claude does:** it starts the helpers, checks on them, joins the film and sends it to you. Normally you never open a helper. If one is waiting for your OK, the main conversation tells you which.

**How long?** *Honeysuckle Hollow* took almost 7 hours from the new repo to the finished video. You can close the app, the work goes on. Look in now and then in case a question is waiting. If a film takes only an hour or two to draw, you don't need helpers.

### Good to know

- **Write only to the main conversation.** Helpers only draw, they can't change anything.
- **Decide first.** Look at the rough draft until you are happy. You can still change something later, but that part is drawn again.
- **How many helpers?** Three is a good number. They all count towards your Claude plan, but each uses little: its computer draws while Claude waits. If you reach your limit, the finished pieces are safe. Write *"Carry on"* when you can use Claude again.
- **Keep your song.** It never goes into the drop box, so you may have to send it again later.
- **Save the finished film** as soon as you get it, and keep the drop box until you like the film. Claude's computers are cleared after a while.
- **Afterwards** write *"Close the helpers"*. The drop box can stay where it is. To delete it, open it on github.com in your browser: Settings, at the very bottom.

### If Claude can't start the helpers itself

1. Write: *"Prepare the drop box for 3 helpers and give me the text for each."*
2. Go to **Code** (not a normal chat), start a new conversation and choose the **drop box repo**. If you can choose a mode, take **Auto**, so it doesn't stop to ask. Do this once for each helper.
3. Copy the text for helper 1 into the first one, the text for helper 2 into the second, and so on. Each text is different.
4. When a helper writes ALL DONE, or that something is wrong, copy its message into the main conversation.

### Several conversations inventing scenes

This is another way to share a film: each conversation makes one scene. **We have not tried it yet**, so start with something short. Write to one conversation, it becomes the main one:

> Split this film into 3 scenes, one conversation for each. You are the main one. Read the end of many_hands in lantern-engine.

You get one rough draft of the whole film from the main conversation.

---

## For the main conversation

Read all of this before the first step. The tools are here: `box/` goes into the drop box, `pieces.py` stays with you (it needs numpy, cv2 and ffmpeg).

### 1. Is the film ready to be shared out?

- Christopher has seen a rough draft of the whole film and said yes. Helpers are never started before that.
- **Any picture can be drawn alone.** The same number must give the same picture on every machine, in any order. Randomness hangs on the picture's number or a fixed seed, never on the clock. Nothing may remember the picture before it (an eye that gets used to light, smoke that drifts on, springs). Where a painter does remember, cut the pieces only at real cuts of the film, for example whole shots in `drive/`.
- One command draws pictures A to B-1 as `f00000.png`, skips those that exist, writes each under another name first and renames it when it is whole.
- You know how long a picture takes, and **where the slow stretches are**. Measure: in the Hollow, still water took twice as long and nearly cost an hour.

### 2. The drop box

It is always **private**: these are pieces of an unreleased film. With the tool `offer_new_repository` Christopher makes it himself in a form; without it, and only when he asked for a repo: `gh api user/repos -f name=NAME -F private=true`. Then attach it to this conversation (`add_repo`, access push) and check that it really is private.

Put in: `box/work.sh`, `box/film.conf` (fill it in), `box/CLAUDE.md`, `box/gitignore` as `.gitignore`, a copy of everything the film needs, and a `setup.sh` that gets an empty machine ready, ffmpeg included, and says READY at the end. Never the song, never a password. GitHub takes no file over 100 MB. Things that take long to work out (baked light) go in as a file, with a checksum that `setup.sh` tests.

**Test it from nothing:** clone it into an empty folder, run `setup.sh`, draw one picture with `bash work.sh helper-test 650 651`. Not with the name of a real helper: the name becomes a branch, and that helper would later start from this old state. The first time, this test found a missing place that would have stopped every helper.

### 3. Share the work out

```
python3 pieces.py BOX plan 4 24 684:967:46              # 4 machines, 24 s a picture, a slow stretch with 46 s
```

BOX is your clone of the drop box. It prints one `work.sh` line for each machine, in pieces of about half an hour: if a machine stops, no more than that is lost.

Your own machine can be one of them, but then run nothing else on it, and **draw in a second clone**: `work.sh` switches its folder to the helper's branch, and a recipe change you commit there never reaches `main`.

### 4. Start the helpers

Only when `main` of the drop box is final: their branches are made from it. One conversation each (`create_session`), with the drop box as its repo, a branch `helper-N` of its own, your permission mode, and a small, fast model: it only starts a command and waits. The first message has everything (your own session id: `get_session` without an id):

> You are helper-2. Read CLAUDE.md in this repo and follow it. The main conversation is session_…: tell it things with send_message. First `bash setup.sh`, then the test pictures `bash work.sh helper-2 650 651 1284 1285`, tell me, and go on right away with `bash work.sh helper-2 1130 1200 1200 1270 …`.

If Christopher starts them by hand, write him this text for each helper, without the session id.

**Everybody draws the same two or three test pictures**, taken from different scenes. You too.

```
python3 pieces.py BOX same 650 1284
```

If one is DIFFERENT, stop that helper and find out why before it draws for hours. After the repair compare another picture: the old one is not drawn a second time.

### 5. While they draw

- `python3 pieces.py BOX check` says what is missing and who was last heard of when. Set yourself a reminder every 45 to 60 minutes, don't ask in a loop.
- A helper that looks idle is usually fine: its command runs in the background. Silent for longer than a piece and a half: write to it.
- Background commands end after two hours at most. Every helper starts its line again, and it carries on.
- **Look at pictures from every new piece at full size.** `check` puts the pieces into `BOX/out/pieces/`; `ffmpeg -i PIECE -vf fps=1 look_%02d.png` takes one picture a second out of one. Faults that a small draft hides show up now, while there is time.
- **Drawing a stretch again:** as a piece with a pair of numbers this helper has not had yet (94 110 instead of 95 110), at least two pictures long. The newer upload counts. Pieces of one picture are tests and never get into the film.
- **Changing the recipe on the way:** commit it to `main` of the drop box, tell each helper the file, its checksum and from which picture on it counts (they know what to do: point 6 of their page). Pieces from there on that are already uploaded must be drawn again.
- **Whoever is finished first takes pieces from the slowest.** Tell both: the slow one stops and starts again with a shorter line. A piece drawn twice does no harm as long as both have the same recipe. The last upload counts, even one with the old recipe, so let everybody confirm the checksum first. `check` shows what was drawn more than once.
- Before you ask for anything to be drawn again: can it be repaired on the finished picture? That took a second a picture instead of half a minute (`terror/films/hollow_flight/flight/repairs.py`, `flow.py`).

### 6. Put it together

```
python3 pieces.py BOX join song.wav film.mp4
```

It refuses while something is missing and marks joins where the picture jumps. If a film needs more (words on top, repairs, a melt between two painters), write its own, as `terror/films/hollow_flight/flight/assemble.py` does, and **try it on a finished stretch while the helpers still draw**. Two mistakes were found that way.

Then check the whole film: number of pictures, length, song in time, `terror/tools/flash.py` (3 a second at most), every join, all words. Send 1080p and a phone copy.

### 7. Afterwards

Close the helpers only when Christopher says so, and delete nothing he has not told you to. Things only your machine has (a sky, a title) go into the drop box too, as a backup. Write into the film's STORY.md what the next one should know.

---

## Several conversations inventing scenes

Not tried yet. One rule more than above: **no file has two owners.**

- The main conversation owns what everybody shares: the clock of the film (which second belongs to which scene), the song's hits, the look, the words, the painter. It writes them down first.
- Every other conversation gets one scene, one file, one branch, its seconds from A to B, and what the picture must look like at A and at B, so that scenes fit together.
- They send stills and a rough strip to the main conversation, not finished pictures. Christopher talks to the main conversation only, or he gets three different answers.
- The main conversation joins the scenes into one rough draft. After his yes, it goes on with step 1 above.

Write down here how it went.
