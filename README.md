# HRI 2026 Programme Explorer

The [21st ACM/IEEE International Conference on Human-Robot Interaction](https://humanrobotinteraction.org/2026/) took place in Edinburgh, Scotland, March 16–19, 2026. The [official detailed schedule](https://humanrobotinteraction.org/2026/schedule/) lists 419 contributions in 32 programme groups. Three full papers also appear as videos, giving 416 distinct works. Each scheduled appearance remains independently searchable.

| Programme type | Entries |
| --- | ---: |
| Full Paper | 127 |
| Alt.HRI | 12 |
| Late-Breaking Report | 225 |
| Short Contribution | 12 |
| Student Design Competition | 26 |
| Demo | 11 |
| Video | 6 |
| **Total** | **419** |

## Sources and scope

Checked December 27, 2026. The 24 full-paper sessions contain 139 presentations, including the 12 marked Alt.HRI. Times are local session start times in Edinburgh. The schedule gives days for reports and short contributions. The two multi-day design sessions retain their date ranges in the session labels. Demos and videos have no individual time assigned. Identifiers use the session or track code and row number. Workshops, keynotes and activities without detailed contribution tables are excluded.

The [conference awards page](https://humanrobotinteraction.org/2026/award-nominees/) lists 46 recognitions across 45 contributions after excluding historical Test of Time awards. It lists “Fictional vs. Factual Robot Tutor Dialogue” as both Best Paper and Honourable Mention in the User Studies Track. Both labels are retained. Schedule nomination icons alone do not confer award status.

The builder joins public [Crossref](https://api.crossref.org/) metadata for the [main proceedings](https://doi.org/10.1145/3757279) and [companion proceedings](https://doi.org/10.1145/3776734). It verifies normalized titles and ordered author family names, with nine reviewed title variants. The publisher lists all three authors for [one paper](https://doi.org/10.1145/3757279.3785551) where the schedule lists only the lead author. Publisher metadata supplies that byline. Affiliations retain distinct deposited labels per entry, including variants.

417 programme entries link to 414 distinct DOIs. Two reports (“The Personal Robot Mediator” and “Investigating the Efficacy of Mode-Switching”) had no verified DOI match. They link to the official schedule and omit affiliations. This index contains public bibliographic and programme metadata only. It excludes full papers, abstracts, ORCID identifiers, videos and supplementary files.

## Rebuild and preview

Use Python 3.10 or later in the repository directory.

```sh
python -m pip install requests beautifulsoup4
python build.py
python -m http.server 8000
```

Open [localhost:8000](http://localhost:8000/). The script checks the source volumes, room count, contribution counts, unique identifiers, title matches and DOI links before writing `data.json`. If the sources change, review the affected records before revising the checks.

## Using the explorer

[Open the explorer](https://gisbi-kim.github.io/hri2026-explorer/) · [All conferences](https://gisbi-kim.github.io/conference-explorers/) · [Trends](https://gisbi-kim.github.io/hri2026-explorer/#trends)

Use the search box to match every entered word across the public metadata. Choose a filter or select a name, session or chart bar to narrow the list. Copy link preserves the view and filters. Bookmarks are kept in this browser only. CSV exports all matching rows across pages.

The charts count distinct records per exact label. Names can have variants or refer to different people. Title terms are lowercased words with a common-word exclusion list. Counts reflect the indexed snapshot. They do not estimate acceptance rates.

The static frontend uses `index.html`, `style.css`, `app.js`, the APRL theme and mascot, and `data.json`. GitHub Pages serves the root of `main`. To verify a refresh, compare the total and session filters with the source, test search and bookmarks, and check that the row count of a filtered CSV matches the displayed total.
