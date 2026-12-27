"""Build the HRI 2026 schedule index from public HRI HTML and Crossref metadata."""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from unicodedata import normalize

import requests
from bs4 import BeautifulSoup

SOURCE = "https://humanrobotinteraction.org/2026/"
PROGRAMME = SOURCE + "schedule/"
AWARDS = SOURCE + "award-nominees/"
CROSSREF = "https://api.crossref.org/works"
HERE = Path(__file__).resolve().parent
# The programme and publisher differ in title wording or subtitle handling.
# These nine reviewed matches also require the same ordered author surnames.
VARIANTS = {
    "Dull, Dirty, Dangerous": "3757279.3785574",
    "Robot Tutors or Peers?": "3757279.3785594",
    "On Being Guided:": "3757279.3785592",
    "Immersive Social Teleoperation Interface": "3757279.3785614",
    "SCOPE: Real-Time Natural-Language": "3757279.3785641",
    "How Can Signs on Public Robots": "3776734.3794365",
    "Solution-Focused Embodied Conversational Agent": "3776734.3794479",
    "Telepresence Robots in Industrial Environments": "3776734.3794509",
    "G.A.U.D.I.: Generative": "3776734.3794616",
}


def key(s):
    return "".join(c for c in normalize("NFC", s.casefold()) if c.isalnum())


def tidy(s):
    return " ".join(s.split())


def read(url, **kwargs):
    r = requests.get(url, timeout=80, **kwargs)
    r.raise_for_status()
    return r


def page(url):
    return BeautifulSoup(read(url).content.decode("utf-8"), "html.parser")


def bibliography():
    params = {
        "filter": "prefix:10.1145,type:proceedings-article,from-pub-date:2026-03-16,until-pub-date:2026-03-16",
        "query.container-title": "21st ACM/IEEE International Conference on Human-Robot Interaction",
        "rows": 1000,
        "select": "DOI,title,author,type",
    }
    docs = read(CROSSREF, params=params).json()["message"]["items"]
    dois = {x["DOI"]: x for x in docs if x["DOI"].startswith(("10.1145/3757279.", "10.1145/3776734."))}
    titles = {key(x["title"][0]): x for x in dois.values()}
    assert len(dois) == len(titles) == 465
    return titles, dois


def add_citation(row, titles, dois):
    title = row["title"]
    doc = titles.get(key(title))
    if not doc:
        for prefix, doi in VARIANTS.items():
            if title.startswith(prefix):
                doc = dois["10.1145/" + doi]
                break
    if not doc:
        assert title.startswith(("The Personal Robot Mediator:", "Investigating the Efficacy of Mode-Switching"))
        return
    authors = doc["author"]
    if doc["DOI"] == "10.1145/3757279.3785551":
        # Only the lead author appears on the conference schedule.
        row["authors"] = [tidy(au["given"] + " " + au["family"]) for au in authors]
    assert len(row["authors"]) == len(authors)
    for name, au in zip(row["authors"], authors):
        assert key(au["family"]) in key(name), (name, au["family"])
    institutions = [tidy(a["name"]) for au in authors for a in au.get("affiliation", []) if a.get("name")]
    if institutions:
        row["affiliations"] = list(dict.fromkeys(institutions))
    row["url"] = "https://doi.org/" + doc["DOI"]


def add_awards(rows):
    labels = defaultdict(list)
    for group in page(AWARDS).select("ul.wp-block-list"):
        if group.find_parent("li"):
            continue
        category = group.find_previous("h2").text.strip()
        if category == "Test of Time Awards":
            continue
        award = tidy(group.find_previous_sibling().text)
        award = {"Best Papers": "Best Paper", "Honourable Mentions": "Honourable Mention"}.get(award, award)
        if category == "Full Papers":
            award += " · " + tidy(group.find_previous("h3").text)
        if category == "Sustainability Recognitions":
            award = "Sustainability · " + award
        for li in group.select(":scope > li"):
            if li.strong:
                title = li.strong.text
            elif award == "Best Video":
                title = li.find(string=True)
            else:
                # The WAFFLE byline is a separate item in the official markup.
                assert li.text.startswith("Akhil Padmanabha,")
                continue
            matches = [r for r in rows if key(r["title"]) == key(title)
                       and (r["type"] == "Video") == (award == "Best Video")]
            assert len(matches) == 1, title
            labels[matches[0]["id"]].append(award)
    for r in rows:
        if r["id"] in labels:
            r["award"] = " / ".join(labels[r["id"]])
    print("Awarded entries:", len(labels), "recognitions:", sum(map(len, labels.values())))


def build():
    schedule = page(PROGRAMME)
    titles, dois = bibliography()
    rooms = {}
    for td in schedule.select(".hri-program td"):
        match = re.search(r"\(([^)]+)\)\s*Session (\d+[AB]):", td.get_text(" ", strip=True))
        if match:
            rooms[match[2].zfill(3)] = match[1]
    assert len(rooms) == 24
    rows = []
    for t in schedule.select(".schedule-day-content table"):
        heading = t.find_previous(["h2", "summary"]).get_text(strip=True)
        session = heading
        fields = {}
        if heading[:2].isdigit():
            code, session = heading.split(" – ", 1)
            text = t.find_previous("p", class_="session-datetime").contents[0]
            day, start = re.search(r"March (\d+) · (\d+:\d+)", text).groups()
            fields.update(date="2026-03-" + day, time=start.zfill(5), room=rooms[code])
            kind = "Full Paper"
        elif heading.startswith(("Tuesday,", "Wednesday,", "Thursday,")):
            day = heading[-2:]
            code, kind, session = "LBR" + day, "Late-Breaking Report", "Late-Breaking Reports · " + heading
            fields["date"] = "2026-03-" + day
        elif heading.startswith("Short Contributions"):
            code, kind, fields["date"] = "SC", "Short Contribution", "2026-03-17"
        elif heading.startswith("Session 0"):
            code, kind = "SDC" + heading[8:10], "Student Design Competition"
            session = "Student Design · " + heading
        elif heading in ("Demos", "Videos"):
            code, kind = heading[:-1].upper(), heading[:-1]
        else:
            raise ValueError(heading)
        for i, tr in enumerate(t.select("tr"), 1):
            title = tidy(tr.select_one(".paper-title").text)
            authors = tidy(tr.select_one(".authors, .paper-authors").text)
            row = dict(id=f"{code}.{i:02}", title=title, authors=re.split(r",\s*(?:and )?| and ", authors),
                       code=code, session=session, type="Alt.HRI" if tr.select_one(".alt-hri-badge") else kind,
                       url=PROGRAMME, **fields)
            add_citation(row, titles, dois)
            link = tr.select_one(".doi-link")
            if link:
                assert link["href"] == row["url"]
            rows.append(row)
    assert len(rows) == len(schedule.select(".paper-title")) == len({r["id"] for r in rows}) == 419
    assert len({key(r["title"]) for r in rows}) == 416
    assert len({r["session"] for r in rows}) == 32
    assert Counter(r["type"] for r in rows) == {
        "Full Paper": 127, "Alt.HRI": 12, "Late-Breaking Report": 225,
        "Short Contribution": 12, "Student Design Competition": 26, "Demo": 11, "Video": 6,
    }
    assert sum(r["url"] != PROGRAMME for r in rows) == 417
    add_awards(rows)
    return rows


if __name__ == "__main__":
    result = build()
    payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    assert not re.search(r"@|\.pdf\b|\ufffd|<script", payload, re.I)
    (HERE / "data.json").write_text(payload, encoding="utf-8", newline="\n")
    print(len(result), "programme entries")
