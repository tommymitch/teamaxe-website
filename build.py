#!/usr/bin/env python3
"""Fill template.html from the lab site's folder and write index.html.

Project names and pictures, and the newest papers, are read from
../micalab-website. Nothing is copied: pictures and PDFs stay on micalab.org.
Run it again after the lab site changes:  python3 build.py
"""
import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent / "micalab-website"
URL = "https://micalab.org"
PAPERS = 5

# The eight projects in the 3 x 3 grid, in order: (lab folder name, a few words).
# The ninth square is always "All projects".
PROJECTS = [
    ("outside-in", "My fellowship"),
    ("mimu", "The gloves project"),
    ("bridge-studios", "At UWE"),
    ("danceroom-spectroscopy", "Dancing with atoms"),
    ("equalmotion", "Accessible mocap"),
    ("isomorph", "Molecular sonification"),
    ("virtually-there", "Sonification in hazardous environments"),
    ("soma", "Dance and VR"),
]

# Software: (section on the lab's software page, name, a few words). Icons are in icons/.
SOFTWARE = [
    ("webcam-pose-to-osc", "WebcamPoseToOsc", "Webcam motion tracking"),
    ("molecular-synth", "Molecular Synth", "Playing molecules"),
    ("glover", "Glover", "Music from gestures"),
    ("oscpp", "oscpp", "OSC library for C++"),
    ("slink", "Slink", "A synth made of springs"),
]



def find(pattern, text, what):
    m = re.search(pattern, text, re.S)
    if not m:
        sys.exit(f"build.py: could not find {what} in the lab site. Has its HTML changed?")
    return m.group(1).strip()


def absolute(html):
    return re.sub(r'(href|src)="/', rf'\1="{URL}/', html)


def tiles():
    page = (LAB / "projects/index.html").read_text()
    out = []
    for slug, line in PROJECTS:
        tile = find(rf'<a class="ptile" href="/projects/{slug}/">(.*?)</a>', page, f"project {slug}")
        img = find(r'<img src="([^"]+)"', tile, f"picture for {slug}")
        name = find(r'<span class="pname">(.*?)</span>', tile, f"name of {slug}")
        out.append(f'''          <li><a class="tile" href="{URL}/projects/{slug}/">
            <img src="{URL}{img}" alt="" width="800" height="800" loading="lazy">
            <strong>{name}</strong> <span>{line}</span></a></li>''')
    out.append(f'''          <li><a class="tile more" href="{URL}/projects/">
            <span class="box" aria-hidden="true"><img class="mica" src="{URL}/images/logos/mica-lab-grey.svg" alt="">more<b>&rarr;</b></span>
            <strong>All projects</strong></a></li>''')
    return "\n".join(out)


def software():
    page = (LAB / "software/index.html").read_text()
    out = []
    for slug, name, line in SOFTWARE:
        find(rf'(<section id="{slug}")', page, f"software {slug}")
        icon = (HERE / "icons" / f"{slug}.svg").read_text().strip()
        out.append(f'''          <li><a class="tool" href="{URL}/software/#{slug}">
            {icon}
            <strong>{name}</strong> <span>{line}</span></a></li>''')
    return "\n".join(out)


def papers():
    page = (LAB / "publications/index.html").read_text()
    rows = re.findall(r'<article class="srow".*?</article>', page, re.S)
    rows = [r for r in rows if "Mitchell" in r][:PAPERS]
    if not rows:
        sys.exit("build.py: no papers found in the lab site")
    out = []
    for r in rows:
        href = find(r'<a class="ti" href="([^"]+)"', r, "paper link")
        title = find(r'<a class="ti"[^>]*>(.*?)</a>', r, "paper title")
        img = find(r'<img src="([^"]+)"', r, "paper picture")
        # Long author lists: keep the lab's short form ("first five … and last")
        authors = find(r'<div class="au">(.*?)</div>', r, "authors")
        authors = re.sub(r'<span class="more".*?</span>|<button.*?</button>', "", authors, flags=re.S)
        authors = re.sub(r"<[^>]+>", "", authors).strip()
        venue = find(r'<span class="venue">(.*?)<span class="vy">', r, "venue")
        year = find(r'<div class="yr">(.*?)</div>', r, "year")
        badge = re.search(r'<span class="badge"><i[^>]*></i>(.*?)</span>', r)
        badge = f' <span class="badge">{badge.group(1)}</span>' if badge else ""
        out.append(absolute(f'''        <li>
          <img src="{img}" alt="" loading="lazy">
          <div><a href="{href}">{title}</a>
          <p>{authors} ({year})</p>
          <p><i>{venue}</i>{badge}</p></div>
        </li>'''))
    return "\n".join(out)


html = (HERE / "template.html").read_text()
for key, value in {"projects": tiles(), "software": software(), "papers": papers()}.items():
    if "{{" + key + "}}" not in html:
        sys.exit(f"build.py: {{{{{key}}}}} is missing from template.html")
    html = html.replace("{{" + key + "}}", value)
(HERE / "index.html").write_text(html)
print("Wrote index.html")
