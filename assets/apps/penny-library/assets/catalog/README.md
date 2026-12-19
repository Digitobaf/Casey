# Literary catalog sources and active collection

The original CSVs are unchanged reference data: `literary-canon-2012.csv` contains 1,001 title/author records in the 2012 source edition, and `literary-canon-all-editions.csv` contains 1,318 pairs across editions. They are not an objective popularity ranking.

Source: [Temporal Communities — 1001 Books](https://github.com/temporal-communities/1001-books), compiled by Jonas Rohe, Viktor J. Illmer, Lisa Poggel and Frank Fischer from Peter Boxall’s reading-list editions. The metadata is CC0 1.0; the original license is in `CC0-1.0.txt`, and retrieval/checksum details remain in `catalog-provenance.json`.

The active collection is now editorial rather than the exact 2012 subset. `assets/real-books.js` has 1,001 lending titles. `assets/data.js` has 334 less familiar missing-book titles. The combined 1,335 title identities are unchanged, so catalog reclassification does not reset draw history. All 80 earlier nonfiction selections and familiar literary authors are protected in the lending collection. Source list positions break ties when choosing the remaining less familiar missing works. Familiarity is subjective; the lists are plain and editable.

`collection-balance.json` records promoted/demoted works, protected titles, checked-out titles and missing-work author metadata. Bibliographic author names for the original 80 nonfiction selections are manually curated; no publication date is invented where one was not already sourced. The original fictional compatibility titles remain accepted for older saved requests. They are not used as a small fallback draw catalog.

`missing-pool-provenance.json` documents the previous missing list and is retained as historical provenance; `collection-balance.json` defines the current list. The source CSVs and all original title/author identities are preserved.

`publication-years-provenance.json` retains the work IDs and dates retrieved from Wikidata P577 on 2026-12-14. These use the earliest recorded publication date, which can reflect an edition or serialization; they have not all been independently verified. The known Thérèse Raquin later-edition discrepancy is corrected to the original 1867 publication. Dates follow their works when collections change; missing years remain blank. The provenance file records current active date coverage separately from its original retrieval scope.

All metadata ships locally. There are no runtime catalog queries or AI requests.

The post-rebalance date repair adds 192 linked Wikidata dates and reviewed work/author bibliography dates. The active collection now has 993 dates; the remaining eight ancient or collectively authored works show “Not recorded” rather than an invented modern publication year. Later English editions and search results were checked against original-language publication dates; ranges and uncertainty are retained where appropriate. Exact title/author matches in Open Library were supporting metadata, not blindly accepted dates.
