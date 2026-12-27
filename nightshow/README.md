# Night Show

Film tools for a night sky, a mirror of still water, and everything that can happen between them. Made by Christopher (noiz) and Claude for **Noizy Studio Productions**, December 2026. The New Year countdown film *Reality Puts On A Show* was filmed with them.

Everything is worked out by arithmetic on an ordinary processor. No graphics card, no Blender, no stock footage.

| | |
|---|---|
| ![](look/1%20mirror.jpg) **The mirror.** Water that really moves, and stars that fall on it | ![](look/2%20lanterns.jpg) **Lanterns.** Real paper, a real flame, and the true moon of one night on each |
| ![](look/3%20birds.jpg) **Birds.** Feathered wings, in flocks that turn as one | ![](look/4%20whale.jpg) **The whale.** The harp whale from *Harp and Grime*, with the night sky inside her |
| ![](look/5%20northern%20lights.jpg) **Northern lights**, and stars that turn | ![](look/6%20truck.jpg) **The truck** from Hollow Creek, with spray that turns to light |
| ![](look/7%20number.jpg) **Numbers and words** that light writes slowly | ![](look/8%20family.jpg) **A family** in winter clothes, and small flowers of fire |

It also has a **listener** that writes down every beat of a song, a **film machine** that films in pieces and carries on where it stopped, and a **checker** that finds mistakes with numbers.

## Using it

Tell Claude which song and what you want to see, and point it at `GUIDE.md` in this folder.

```
sh setup.sh                                               # once, about 2 minutes
python3 examples/looks.py still 3 8 13 17.5 23 28.5 34.6 37.2    # the eight pictures above
```
