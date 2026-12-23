# Web version: slides and live demos in one page

Live at https://coinchange.deeznust.com. Written in Python with Streamlit; the slides follow the Figma deck, the charts are drawn from `data/` and `results/`, and the demos run the real algorithms in `src/coinchange`.

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r web/requirements.txt
cd web && streamlit run app.py
```

| Key | Does |
|---|---|
| Right arrow, Page Down | Next click |
| Left arrow, Page Up | Back one click |

Click the slide name at the bottom to jump. `?slide=14` opens the change maker, `?slide=15` the timing race.

| File | Holds |
|---|---|
| `slides.py` | Every slide, in order (`SECTIONS`) |
| `app.py` | Navigation and the two demos |
| `engine.py` | Runs the algorithms in a separate process |
| `draw.py` | SVG drawing helpers |

Limits on the web demo: amounts up to 100,000, coins up to 10,000, exhaustive search stops after 1 second.
