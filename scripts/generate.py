"""Generate the RV.AI course site pages from data/curriculum.json.

Run from the repo root:  python scripts/generate.py
It rewrites mkdocs.yml (nav), docs/modules/*.md and the module grid on the home page.
Hand-written pages (episode pages in docs/episodes/, start-here.md, tracks.md) are left alone.
To publish an episode: add its YouTube video id to data/published.json and, optionally,
write docs/episodes/ep-NNN.md. The module tables pick both up on the next build.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
data = json.loads((ROOT / "data/curriculum.json").read_text())
published = json.loads((ROOT / "data/published.json").read_text()) if (ROOT / "data/published.json").exists() else {}

ICON = {"T": ":material-lightbulb-on-outline:", "M": ":material-pencil-outline:", "S": ":material-chart-bell-curve-cumulative:",
        "N": ":material-language-python:", "F": ":material-layers-triple-outline:", "H": ":material-chip:", "P": ":material-hammer-wrench:"}
BLURB = [
    "What AI actually is, where it came from, and the tools you'll use for the rest of the course.",
    "The linear algebra, calculus and probability that every AI model is built on, worked by hand and in code.",
    "Search, planning, fuzzy logic and evolutionary algorithms: intelligence before machine learning.",
    "Regression, classification, trees, SVMs and how to evaluate a model honestly.",
    "Finding structure in data with no labels: clustering, PCA and anomaly detection.",
    "Neurons, activations, backpropagation and optimisers, built from scratch and run on a microcontroller.",
    "CNNs, RNNs, LSTMs, attention and the Transformer.",
    "Autoencoders, GANs, diffusion models and how large language models are built and used.",
    "Agents that learn by trial and error, from Q-learning to PPO and real robots.",
    "Gymnasium, PyBullet, MuJoCo, Gazebo and MATLAB: testing AI in simulation first.",
    "NumPy, Pandas, scikit-learn, PyTorch, Keras, Hugging Face and deploying models.",
    "Quantisation, TinyML, STM32, ESP32, Raspberry Pi and Jetson: AI on real hardware.",
    "FFT, filters, biosignals (EMG, EEG, ECG), robotics, speech and language.",
    "Fairness, explainability, privacy, safety and how to build an AI career.",
]

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

# number every episode in plan order
episodes, ep = [], 0
for mi, m in enumerate(data["modules"]):
    m["slug"] = f"{mi:02d}-{slug(m['name'])}"
    m["eps"] = []
    for t in m["topics"]:
        for k in data["track_order"]:
            if k in t["tracks"]:
                ep += 1
                e = dict(n=ep, topic=t["topic"], track=k, module=mi)
                episodes.append(e); m["eps"].append(e)
TOTAL = ep

def ep_page(n): return DOCS / "episodes" / f"ep-{n:03d}.md"

def status(e):
    if str(e["n"]) in published: return f"[:material-youtube: Watch](https://www.youtube.com/watch?v={published[str(e['n'])]})"
    if ep_page(e["n"]).exists(): return "Notes ready"
    return "Coming soon"

def ep_link(e, prefix):
    title = f"{e['topic']} ({data['tracks'][e['track']]['suffix']})"
    if ep_page(e["n"]).exists():
        return f"[{title}]({prefix}episodes/ep-{e['n']:03d}.md)"
    return title

# ---- module pages ----
(DOCS / "modules").mkdir(parents=True, exist_ok=True)
for old in (DOCS / "modules").glob("*.md"): old.unlink()
for mi, m in enumerate(data["modules"]):
    lines = [f"# Module {mi}: {m['name']}", "", BLURB[mi], "",
             f"**{len(m['topics'])} topics · {len(m['eps'])} episodes** "
             f"(Episodes {m['eps'][0]['n']}–{m['eps'][-1]['n']})", "",
             "| Ep | Episode | Track | Status |", "|---:|---|---|---|"]
    for e in m["eps"]:
        tr = data["tracks"][e["track"]]
        lines.append(f"| {e['n']} | {ep_link(e, '../')} | {ICON[e['track']]} {tr['name'].split(' (')[0]} | {status(e)} |")
    nav = []
    if mi > 0: nav.append(f"[:material-arrow-left: Module {mi-1}: {data['modules'][mi-1]['name']}]({data['modules'][mi-1]['slug']}.md)")
    if mi < len(data["modules"]) - 1: nav.append(f"[Module {mi+1}: {data['modules'][mi+1]['name']} :material-arrow-right:]({data['modules'][mi+1]['slug']}.md)")
    lines += ["", " · ".join(nav), ""]
    (DOCS / "modules" / f"{m['slug']}.md").write_text("\n".join(lines))

# ---- modules overview ----
ov = ["# All modules", "", f"{len(data['modules'])} modules, {sum(len(m['topics']) for m in data['modules'])} topics, {TOTAL} episodes.", "",
      '<div class="grid cards" markdown>', ""]
for mi, m in enumerate(data["modules"]):
    ov += [f"-   **[Module {mi}: {m['name']}]({m['slug']}.md)**", "", "    ---", "",
           f"    {BLURB[mi]}", "", f"    *{len(m['eps'])} episodes*", ""]
ov += ["</div>", ""]
(DOCS / "modules" / "index.md").write_text("\n".join(ov))

# ---- home page module grid (between markers) ----
home = DOCS / "index.md"
grid = ['<div class="grid cards" markdown>', ""]
for mi, m in enumerate(data["modules"]):
    grid += [f"-   **[{mi}. {m['name']}](modules/{m['slug']}.md)**", "", f"    {BLURB[mi]}", ""]
grid += ["</div>"]
h = home.read_text()
h = re.sub(r"<!-- MODULES START -->.*<!-- MODULES END -->", "<!-- MODULES START -->\n" + "\n".join(grid) + "\n<!-- MODULES END -->", h, flags=re.S)
h = re.sub(r"<!-- COUNT -->.*?<!-- /COUNT -->", f"<!-- COUNT -->{TOTAL}<!-- /COUNT -->", h)
home.write_text(h)

# ---- nav in mkdocs.yml ----
eps_written = sorted(p.name for p in (DOCS / "episodes").glob("ep-*.md"))
nav = ["nav:", "  - Home: index.md", "  - Start here: start-here.md", "  - The 7 tracks: tracks.md",
       "  - Modules:", "      - modules/index.md"]
for mi, m in enumerate(data["modules"]):
    nav.append(f"      - \"{mi}. {m['name']}\": modules/{m['slug']}.md")
if eps_written:
    nav.append("  - Episodes:")
    for name in eps_written:
        n = int(name[3:6]); e = episodes[n - 1]
        nav.append(f"      - \"Episode {n}: {e['topic']}\": episodes/{name}")
yml = (ROOT / "mkdocs.yml").read_text()
yml = re.sub(r"\nnav:\n(?:  .*\n?)*", "\n", yml).rstrip() + "\n\n" + "\n".join(nav) + "\n"
(ROOT / "mkdocs.yml").write_text(yml)
print(f"generated {len(data['modules'])} module pages, {TOTAL} episodes, {len(eps_written)} episode pages")
