# Internet Friends: an animated short

Adapted from **xkcd 3338, "Internet Friends"**, by **Randall Munroe**: https://xkcd.com/3338/
Used under the Creative Commons Attribution-NonCommercial 2.5 licence: https://creativecommons.org/licenses/by-nc/2.5/
This is an unofficial, non-commercial adaptation. Changes: animated, re-staged for 16:9, scored. Keep this credit and stay non-commercial if you share it.

**[Watch it and read how it was made](https://prince-sharma.github.io/internet-friends-film/)**

This is version 1 of an ongoing project. What comes next is on the [website](https://prince-sharma.github.io/internet-friends-film/#next), and help with design, music and ideas is very welcome: [say hello in an issue](https://github.com/prince-sharma/internet-friends-film/issues).

Directed by Prince Sharma. Story breakdown, code and score made with Claude.

## Watch
- [On the website](https://prince-sharma.github.io/internet-friends-film/#film), in 720p
- [Download it in 1080p](https://github.com/prince-sharma/internet-friends-film/releases/latest): 15:20, 24 fps, stereo

## Read
- [How to make a comic move](https://prince-sharma.github.io/internet-friends-film/making-of.html): the making-of page, with every shot and a live puppet to play with
- `docs/production_book.html`: breakdown, panel inventory, storyboard, shot list, style guide, music and sound
- `docs/shot_list.csv`, `docs/cue_sheet.csv`

## Set up
You need Python 3.12 or newer, Node and ffmpeg.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
npm install --prefix project
.venv/bin/python project/audio/poc_audio.py
.venv/bin/python project/audio/film_score.py
```

The last two lines make the sound. The film, sound files and stems are too big for git, so the scripts remake them.

## Edit
| To change | Edit | Then run, from this folder |
|---|---|---|
| Order, length or camera of a shot, or the reading speed (`RATE`) | `project/story/storyboard.py` | 1, 2, 3, 4 |
| What happens inside a shot | `project/src/specials.js` | 2, 3, 4 |
| Camera, worlds and transitions | `project/src/director.js` | 2, 3, 4 |
| Music, Foley or balance | `project/audio/film_score.py` | 3, 4 |
| Chapter 1 and the big pull-back in chapter 9 | `project/src/poc.js`, `project/audio/poc_audio.py` | 4 |

1. `.venv/bin/python project/story/storyboard.py`
2. `node project/src/cues.mjs`
3. `.venv/bin/python project/audio/film_score.py`
4. `cd project && node src/film-render.mjs`

For 4K: `cd project && node src/film-render.mjs renders/internet_friends_2160p.mp4 2160`. For one passage: add start and end seconds, for example `node src/film-render.mjs renders/test.mp4 720 140 170`.
Every frame is a pure function of its time, so a render always comes out the same.

## Audio
`project/audio/film_stems/` holds nine 48 kHz/24-bit stems before the mix limiter: piano, playful, organ, strings, synth and bass, dialogue pencil, dialogue voices, Foley, ambience. `project/audio/film_mix.wav` is the finished mix. Everything is synthesised by `project/audio/synth.py`; there are no samples or quoted songs.

## What is original and what is redrawn
- Taken from the published comic: every line of lettering, the figures, props, maps and worlds. Figures are bent at the joints from the comic's own ink.
- Redrawn: the child and the man in the first and ninth chapters as jointed figures on the original pose; bubble walls and sky extended to fill 16:9.
- Left out: the online service's logo in the first row.

## The website
`site/` is a plain website with no build step. `tools/build_site.py` cuts its pictures and sound out of the finished film, `tools/web_video.sh` makes its copy of the film, and `tools/build_font.py` makes its font from the comic's own lettering. Pushing to `main` publishes it.

`poc_*` files are the earlier proof of concept, which still draws chapter 1.

## Sharing
The comic is by Randall Munroe and CC BY-NC 2.5. Everything here that adapts it stays under the same terms: credit xkcd, credit this adaptation, and don't use it commercially.
