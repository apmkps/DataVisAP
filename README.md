# Doris Duke Foundation co-funders network

An interactive map of the funders that share grant programs with the Doris Duke Foundation: 13 programs and 80 other funders, each program checked against a public source on Dec. 17, 2026.

By Andrés Pérez. Class assignment (network visualization built with an AI assistant) for DPI-851M, Harvard Kennedy School.

Live site: https://apmkps.github.io/DataVisAP/

- `index.html`: the network, a chart of programs by year, the source table and the limits of the data.
- `how-claude-built-this.html`: the tools, every prompt in order, the methods, the mistakes that were caught and the limits.

## Where the data comes from

The list of 13 programs started from Prof. Hong Qu's reference site, [DDF Funders Network](https://ddf-constellation.vercel.app/). Each program's funders, year and amount were then checked against the press release, foundation page or article linked in the table on the site. Four values differ from the reference and two records are marked uncertain; `source/log/data-log.md` lists every check and every difference.

Dot size is the funder's endowment. Those 24 figures are the ones shown on the reference site and were not re-checked; funders without a figure are drawn hollow. Line width is the dollar size of the program, not what a funder gave.

## What is in this repository

| Path | What it is |
|---|---|
| `index.html`, `how-claude-built-this.html` | The published pages |
| `d3.min.js` | D3 7.8.5 (ISC license, see `LICENSE-d3.txt`) |
| `fonts/` | Big Shoulders Display and IBM Plex Sans (SIL Open Font License, license texts included) |
| `source/data/programs.json` | The checked data: programs, funders, years, amounts, sources |
| `source/build/` | The script that builds both pages from the data, the page templates, and the scripts that test the pages and recount every number |
| `source/log/` | The data log, the color check and the record behind the process page |

The build script expects the folders `data/`, `build/` and `log/` side by side and writes the pages to `public/`.

## Limits

Sources were read through an automated reader that summarizes pages, so a wording detail can be off. The list of programs was not researched from zero. Dollar amounts measure different things from one program to the next and are not compared.
