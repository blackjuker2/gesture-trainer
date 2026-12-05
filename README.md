# Gesture Trainer

Timed gesture-drawing practice with random pose references.

**Use it online:** https://blackjuker2.github.io/gesture-trainer/ (nothing to install)

## Features

- **Sources:** Danbooru and Safebooru (anime art), and Openverse (free-licensed photos of real people). Mix any of them.
- **Content rating:** General and Sensitive toggles, on or off independently. Questionable and Explicit content is never shown. Photos come from Openverse with mature results excluded.
- **Timer:** time per pose (30 s – 10 min, or custom) and session length. When the timer hits 0 it moves to the next image.
- **Poses and filters:** pose tags (dynamic pose, action, fighting stance, jumping, foreshortening, …), tags the image must include or exclude, solo, full-body and minimum-score filters.
- **Photo credit:** each Openverse photo shows its title, creator and license, linked to the original.
- **Keys:** `Space` pause · `→` skip · `←` previous · `F` flip · `G` grayscale · `Esc` end

## Notes

- Danbooru limits anonymous searches to 2 tags. The app sends what each site accepts and checks the remaining filters in your browser.
- If an image server refuses direct loading, the app falls back to the free [wsrv.nl](https://wsrv.nl) image proxy.
- An ad or tracker blocker can block the image sites; allow `blackjuker2.github.io` if images don't load.

## Local Python version

`gesture_trainer.py` is the earlier Danbooru-only version that runs as a local server (`python gesture_trainer.py`, Python 3.8+, no installs). The online version above has more features.
