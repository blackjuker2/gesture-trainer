# Gesture Trainer

Timed gesture-drawing practice with random pose references from Danbooru.

- Pick the time per pose (30 s – 10 min, or custom) and session length
- Choose pose tags (dynamic pose, action, fighting stance, jumping, foreshortening, …)
- Add tags the image must include or exclude; solo / full-body / rating / minimum-score filters
- When the timer hits 0 it moves to the next image
- Keys: `Space` pause · `→` skip · `←` previous · `F` flip · `G` grayscale · `Esc` end

## Use it

**Online:** https://blackjuker2.github.io/gesture-trainer/ (nothing to install)

## Run locally (optional)

Needs Python 3.8+ only (standard library, nothing to install).

1. Download [`gesture_trainer.py`](gesture_trainer.py) (open it, then use the download button)
2. Run `python gesture_trainer.py`
3. The app opens at http://127.0.0.1:8765 (reachable only from your own PC)

The local version proxies Danbooru through a small server, which helps if your network or browser blocks direct requests to Danbooru.

### Optional: Danbooru account

Without an account, Danbooru searches accept only 2 tags. The app sends what Danbooru accepts and checks the rest locally. With an account, more filtering happens on Danbooru's side and results come faster:

```powershell
$env:DANBOORU_LOGIN="name"; $env:DANBOORU_API_KEY="key"; python gesture_trainer.py
```
