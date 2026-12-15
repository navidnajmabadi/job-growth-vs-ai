# Job growth: human vs. machine work

An interactive one-page chart of 158 jobs: projected net job growth for 2027–2032 on the vertical axis. The horizontal axis can show any of three measures:

- **Human ↔ Machine** (default): how much a job works with people versus with computers and machines.
- **AI usage**: how much people in the job actually use AI at work.
- **AI exposure**: how many of the job's tasks a language model could speed up.

**Live:** https://navidnajmabadi.github.io/job-growth-vs-ai/

Made by [@navidn94](https://x.com/navidn94).

## Features
- Fits one screen on desktop and phone; light and dark mode
- Search with typo tolerance and regex; picking a job disables the rest
- Onboarding guide (skippable, reopen with **Guide**)
- Share card for X

## Data sources
| Measure | Source | License |
|---|---|---|
| Net job growth 2027–2032 | World Economic Forum, *Future of Jobs Report 2027*, Figure 2.2 | Cited |
| Human ↔ Machine | O*NET 29.1 Work Activities, US Department of Labor (`onet_work_activities_subset.csv`) | CC BY 4.0 |
| AI usage | Tomlinson et al., *Working with AI*, Microsoft Research ([github.com/microsoft/working-with-ai](https://github.com/microsoft/working-with-ai), `ms_ai_applicability_scores.csv`) | CC BY 4.0 |
| AI exposure | Eloundou et al., *GPTs are GPTs* (OpenAI, 2023), task exposure scores | Cited |

Each WEF job is matched by hand to one or more US occupations (see `data.json`). Method details are in the page's **Sources** panel.

## Build
`index.html` and `og.png` are generated:

```bash
python3 build.py
```

`template.html` is the page source; `usage.py` and `orientation.py` compute the AI usage and Human ↔ Machine scores. The share image uses macOS system fonts.
