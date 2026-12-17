# Data log — Assignment 3, DDF funders network

Snapshot date: 2026-12-17 (ET). File: `data/programs.json`. All text in this log is factual; interpretation is labelled.

## Method
- Starting list: the 13 programs on Prof. Hong Qu's reference site (ddf-constellation.vercel.app), read from the tab the student opened in his own browser.
- Each program was then checked against a public source (press release, foundation page or trade press). Pages were read with Claude's web reader, which returns a summary written by a small model, not the page text. A wording detail can therefore be off; every source is linked on the page.
- Not used from the reference site: endowment figures (24 funders had one), funder websites, line widths based on dollar amounts.

## Result of the check, program by program
| Program | Funders incl. DDF | Checked against | Result |
|---|---|---|---|
| Humanity AI | 10 | MacArthur press release, Oct. 14, 2025 | Match: $500M, five years, 10 members, pooled fund managed by Rockefeller Philanthropy Advisors |
| Artists Make Technology | 6 | DDF announcement Jan. 7, 2026; Mozilla page | Match. January release names 4 funders and $6.5M committed toward an $11M three-year goal; MacArthur and Omidyar appear on Mozilla's page |
| DDF and Ford technology grants | 2 | DDF announcement and American Theatre, July 6, 2026 | Match: more than $4M over five years; split not stated |
| Mosaic Network and Fund | 26 | NY Community Trust page; Philanthropy New York, Feb. 4, 2020 | Match on roster (27 entries, two of them Doris Duke entities) and on $4.5M first grants. Established 2018 |
| Artist Relief | 24 | Launch release PDF (Joan Mitchell Foundation site); copy on poets.org | CONFLICT: poets.org copy lists Open Society Foundations among the matching funders (24 names); the PDF does not (23 names). Site follows the PDF |
| MAP Fund regranting | 2 | American Theatre, Dec. 13, 2024 | Match: DDF $21.8M since 2008, Mellon $6.8M since 2010; sum $28.6M |
| National Dance Project | 2 | NEFA, Sept. 9, 2025 | Match on lead funders. Source also names the Aliad Fund at the Boston Foundation (special initiatives) |
| Tribal Nations Conservation Pledge | 15 | Chronicle of Philanthropy, March 29, 2023 | Match: $102.5M over five years, 15 grant makers. No per-funder amount |
| Landscape Conservation Catalyst Fund | 2 | Launch news Jan. 10, 2019; 2019 grant descriptions PDF | Funders match. No fund total in either source |
| OPT-In for Families | 3 | DDF announcement, March 11, 2024 | Match: $33M over three years |
| Think of Us | 5 | Inside Philanthropy, May 22, 2024 | Funders and $47.5M Audacious Project award (2023) match; source does not say the four foundations paid part of that award |
| Collective to Strengthen Pathways for Health Research | 8 | DDF article, Oct. 18, 2024 | Match on 8 members; no amount; no launch year |
| COVID-19 Fund to Retain Clinical Scientists | 6 | DDF press release, Nov. 2021 | Match: $12.1M to 22 medical schools, 6 funders. The release is internally inconsistent on the size of each grant ($500,000 vs $550,000) |

## Differences from the reference site (decisions taken by Claude; the student can reverse any of them)
1. **Catalyst Fund amount.** Reference: $2.5M. Not found in either source. Site shows "At least $1M" (launch announcement: amount to be distributed in the first three years).
2. **Mosaic year.** Reference: 2020 (first grants). Site uses 2018 (year the fund was established, per the NY Community Trust page) and states the 2020 date in the note.
3. **National Dance Project amount.** Reference: not found. Site shows $2M (2025 production awards), labelled as what the program awarded, not what funders gave.
4. **Tribal pledge.** Reference notes "DDF's share about $32M". Not in the source checked; not shown.
5. **Dot size.** Same as the reference since 2026-12-17 02:15: the funder's endowment, using the 24 figures shown on the reference site (the foundation and 23 of the 80 co-funders). Not re-checked. Funders without a figure are drawn hollow at one small size. Earlier versions sized dots by the number of shared programs; the student asked for the reference's encoding.
6. **Lines.** Width is the dollar size of the program on a log scale, dotted when no amount is stated, as on the reference. Unlike the reference, a line stands for one program membership (foundation to ring, or repeat funder to ring), not for a pair of funders. Widths use the amounts checked here, so two differ from the reference (Catalyst Fund, National Dance Project).
7. **Funder names.** Site uses fuller names (e.g. "Hewlett Foundation"). "Doris Duke Charitable Foundation" and "The Andrew W. Mellon Foundation" in older sources are treated as today's Doris Duke Foundation and Mellon Foundation (Claude's assumption, not checked against a source).

## Counts (from `build/stats.json`, recounted independently by `build/verify.py`)
13 programs; 80 funders besides DDF; 69 share one program, 8 share two, 1 shares three (Hewlett), 2 share five (Ford, Mellon).
Same totals as the reference site (80 funders, 13 programs).

## What the data cannot show
- How much each funder gave: stated only for MAP Fund.
- Whether money was pooled: stated for Humanity AI; MAP Fund and National Dance Project are parallel grants to one program.
- Completeness: the list starts from the reference site's 13 programs. No new search for other DDF co-funded programs was run.
