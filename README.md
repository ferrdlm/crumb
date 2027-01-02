# crumb
![crumb sourdough tracker dashboard](screenshot.png)

a minimalist, bento style sourdough tracker built for the terminal with [textual](https://textual.textualize.io/).

inspired by editorial design, **crumb** tracks your starter live fermentation state, feeding history, recipes, and baking timers, all inside a calm cream and espresso dark terminal interface.

## features

- **splash screen** — 3 second ascii logo intro on launch (click or press any key to skip).
- **toffee dashboard** — animated starter jar reflecting live fermentation stage (`recien alimentada`, `subiendo`, `en pico`, `con hambre`), peak progress bar, and a live 12 hour fermentation curve.
- **dual theme (`t`)** — toggle instantly between *crema editorial* (`#F8F6F2`) and *espresso nocturno* (`#1B1615`).
- **feeding log** — view and delete feeding entries (`d`), plus one click export to markdown (`toffee_log.md`).
- **recipes & calculator** — baker's % calculator with `0.5x` / `1x` / `2x` scaling buttons and persistent custom recipe saving.
- **studio timers** — giant ascii block countdown timer for stretch & folds with round tracker dots (`● ○ ○ ○`), cold proofing time calculator, and a persistent baking checklist.

## keyboard shortcuts

| key | action |
| --- | --- |
| `1` | toffee dashboard |
| `2` | feeding log |
| `3` | recipes & calculator |
| `4` | baking timers & checklist |
| `t` | toggle cream / espresso night theme |
| `d` | delete selected log row |
| `?` | open help modal |
| `q` | quit |

## run locally

```bash
git clone https://github.com/ferrdlm/crumb.git
cd crumb
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```
