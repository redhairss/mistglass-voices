# Mistglass Voices

An optional extra for the [Mistglass](https://github.com/redhairss/mistglass) add-on: it reads quest and mission lines aloud, with a voice for each race.
**You don't need it.** Mistglass works exactly the same without it.

**[Download the voices](https://github.com/redhairss/mistglass-voices/releases/latest)** (`mistglass-voices-0.1.0.zip`, 346 MB)

## What you need
- Mistglass 0.38.0 or newer
- 64-bit Windows, or Linux with Proton
- About 450 MB of disk space and 700 MB of free memory

## How to set it up
1. In the game, type `/mist` and go to **Chat**, **NPC speech**, **Voices**. Turn on **Read quests and missions aloud**, then click **Open their folder**.
   (It is `VanaCore\settings\addons\mistglass\voices` in your game folder.)
2. Unzip the download. Put everything that is **inside** its `voices` folder into the folder that opened. You did it right if `helper.py` and `pythonw.exe` are directly in there.
3. Wait about ten seconds, until the page says "The voices are ready."
4. Talk to someone with a quest.

There is nothing to install. Mistglass starts it, and it closes by itself after the game does.

**Next line by itself:** the same page has "Go to the next line by itself". It waits until the voice is done and never answers a question for you. It works without this download too.

**Commands:** `/mist speak` voices on or off, `/mist auto` next line by itself on or off.

## If something is wrong
- *"To use the voices, get the free extra download"*: the files are in the wrong folder, see step 2.
- *"The voices could not start"*: look in `log.txt` in that folder.
- A name is said wrong: add it to `my-words-us.txt` or `my-words-gb.txt`. The end of `README.txt` says how.
- To remove it: turn it off in Mistglass, close the game and delete the `voices` folder.

## Good to know
- The voices are made by a computer (the [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) voice model). None is a copy of an actor from the game.
- Everything happens on your PC. It doesn't use the internet.
- No game text or sound is in the download. A fan project, not connected to Square Enix.

## For the curious
`helper.py` is the program, `voices.py` says who sounds like what, and `build.py` puts the download together from Kokoro v1.0 for [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx), its Windows packages and Python for Windows.
Our code is under the GNU GPL version 3 (`pack/GPL-3.0.txt`); `pack/CREDITS.txt` lists everyone else's work.
