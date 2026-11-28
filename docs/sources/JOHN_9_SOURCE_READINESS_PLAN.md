# John 9 (`JHN 9`) exact-edition and source-readiness plan

Date: 2026-11-28. Status: bounded readiness analysis from existing repository
evidence only. **Zero cleared sources, zero admitted verses, zero owner text
approvals, and zero fabricated scholarly or historical claims.**

This plan answers the documented next content-readiness task for
[the John 9 reading-desk pilot](../JOHN_9_READING_DESK_PILOT.md): identifying the
exact metadata, passage-locator, attribution, versification, adapter, and
jurisdiction-rights gaps that must be resolved before real `JHN 9` text or
sourced evidence records can enter the workspace. Scope remains strictly
`GEN, MAT, MRK, LUK, JHN` under [the rights policy](../RIGHTS_POLICY.md) and
`config/edition.yaml` (`corpus_kind: historical`, `jurisdictions: [DE]`).

## 1. Current admission baseline (`sources/lock.json` & `jeb sources audit`)

`jeb sources audit` reports `admitted_count: 0` across three registered sources
and an empty production lock (`sources/lock.json`):

| Registered source ID | Status | Configured DE rights | Evidence-linked assessment | Primary blocking gaps for `JHN 9` |
| --- | --- | --- | --- | --- |
| `crosswire-srkdijekav` | `needs_review` | `unresolved` | `sources/assessments/crosswire-srkdijekav.json` | Missing `edition.year`, `publication_place`, `transcriber`; absent `TextSource` and unexpanded `Br` upload credit; uninventoried component rights; unverified Calvin `JHN` mappings; no production SWORD adapter evaluation; no `DE` clearance; no corpus lock. |
| `ebible-srp1865` | `needs_review` | `unresolved` | None (`missing_source_assessment`) | Missing `edition.year`, `publication_place`, `transcriber`, `versification`; `FRT` describes Cyrillic Ekavianized 1868 text while `GEN01.htm` is Latin Ekavian and `INT` credits a 1996 work (`Branko Bjelajac, Sveto pismo u Srba, chapter VIII`); no `sources/assessments/ebible-srp1865.json`; no `DE` clearance; no corpus lock. |
| `ebible-hrv-saric` | `excluded` | `excluded` | None | Supplied 1960 Šarić death year conflicts with provider public-domain tag under German life-plus-70 rules (earliest year-end entry 2031-01-01, with no automatic unlock and unresolved later revisions/apparatus). Remains excluded. |

## 2. Candidate witness & scan matrix for `JHN 9`

Only candidates already recorded in repository research documents are tracked
below. **None has been collated for `JHN 9` yet.**

| Candidate | Already inspected in repo | Exact `JHN 9` metadata & locator gaps | Attribution, script & component gaps | Rights & admission path |
| --- | --- | --- | --- | --- |
| **Pešta 1868 (BFBS) scan**<br>`svetopismostaro00daniuoft` | Title pages `n4.jpg`, OT contents `n6.jpg`, `GEN 1:1–5` (`n8.jpg` / printed p. 1), NT title `n740.jpg` (`Pest, British and Foreign Bible Society, 1868`; Latin Ijekavian). | Locate exact NT contents leaf and exact `JHN 9` leaf/page numbers (`n...` and printed page) after `n740.jpg`; verify no missing, blank, or 404 leaves (earlier audit saw `n975` blank and `n980` HTTP 404 despite `imagecount=984`). | Separate printed translation lines from modern library handwriting, generated ABBYY FineReader 8.0 OCR, and repository metadata (`chu`, degraded names). Preserve Karadžić (NT, d. 1864) and Daničić (OT, d. 1882) credits plus Pest 1868 BFBS edition identity. | Preferred first direct-scan witness ([SOURCE_COMPARISON_2026-10-31.md](SOURCE_COMPARISON_2026-10-31.md)). Still requires completed `DE` (and target-jurisdiction) check on digitization/BFBS corporate/edition facts, a new `sources/registry.yaml` entry, an evidence-linked `sources/assessments/` dossier, and a `JHN` coverage manifest in `sources/lock.json`. |
| **Škarić 1858–1861**<br>`svetopismostarogainovogauvitaslog1-12ivanmatijaskaric` | Slog 1 (1858, Vienna) PDF title p. 12 (`IVANU MATIJU SKARICH`) and `GEN 1:1–5` (PDF pp. 48–50 / printed pp. 1–3); `slog 10 (1861)` noted in file list for `JHN`. | Inspect `slog 10 (1861)` title/imprint pages and locate exact PDF pages and printed pages for `JHN 9` (continuing the already-queued `slog 10` check for `JHN 1:1–5`). | Visually verify `JHN` text above the rule and keep Škarić's commentary below the rule strictly separate; exclude modern Google introduction/watermarks; do not conflate with Šarić (`BOSSPS` metadata error noted in [LANGUAGE_ENTRY_BATCH_2026-10-31.md](LANGUAGE_ENTRY_BATCH_2026-10-31.md)). | Useful comparative ikavski witness (`svitlost` vs `svjetlost`, preserving owner literal `svjet` separately). Requires exact `slog 10` artifact hash, `DE` assessment of Google-sourced scan/public-domain mark, and separate registry/assessment/lock entries before ingestion. |
| **Katančić 1831 (Budim)**<br>`Sveto pismo Novog' zakona` | Title-page image on Wikimedia Commons (`Vol. I`); bibliographic records from Zagreb KBF and IHJJ confirming 1831 parallel Latin + Croatian text edited posthumously by Grgur Čevapović, and a `Hrcak` secondary article citing `JHN 1:1–5`. | Locate an inspectable facsimile of the exact 1831 `Novi zavjet` Volume I pages covering `JHN 9` (no `JHN` scan inspected yet). | Separate Katančić's 1831 text from parallel Latin Vulgate text, Čevapović's editorial notes, and the 2016 revised edition (KBF item 870 explicitly distinguishes 1831 from 2016). | Currently a bibliographic comparison lead only until a verifiable 1831 scan/facsimile and exact page locators are obtained and assessed under `DE` rules. |
| **CrossWire `SrKDIjekav` 1.0**<br>(`crosswire-srkdijekav`) | `srkdijekav.conf` (910 bytes, SHA-256 `67d1b323...`) and 2017/2014 `sword-devel` archive snapshots (`sources/evidence/crosswire-submission-research.json`); synthetic SWORD 1.9.0 evaluation ([SWORD_TOOLCHAIN_EVALUATION.md](SWORD_TOOLCHAIN_EVALUATION.md)). | All five `sources/assessments/crosswire-srkdijekav.json` checks remain `unresolved`: exact print edition, digital provenance (`TextSource` absent, `Br` unexpanded), component rights (`OSISHeadings`, `NoParagraphs`, notes), `Calvin` versification for `JHN 9`, and real-module adapter behavior. | Cannot assume `SrKDIjekav` matches Pest 1868 (`n4`–`n740`), cannot borrow `Tomas` credit from `SrKDEkavski`, and cannot drop/alter linked or empty entries via stock `mod2imp`/`mod2osis`. | Comparison evidence only unless provider/archive lineage answers the six open questions in [CROSSWIRE_SUBMISSION_HISTORY.md](CROSSWIRE_SUBMISSION_HISTORY.md) and a link-aware production SWORD adapter is evaluated and locked. |
| **eBible `srp1865`**<br>(`ebible-srp1865`) | Downloaded private USFM/USFX ZIPs inspected at FRT/INT/copyright level (`SOURCE_COMPARISON_2026-10-31.md`); `GEN01.htm` sample observed as Latin Ekavian. | Missing `sources/assessments/ebible-srp1865.json`; missing `edition.year`, `publication_place`, `transcriber`, `versification`; `JHN 9` file/versification not inventoried. | `FRT` claims Cyrillic/Ekavianized/modernized 1868 base while files are Latin; `INT` credits Branko Bjelajac (1996); component permissions and exact 1868 witness remain undocumented. | Not a direct Ijekavian base; at most comparison evidence unless `sources/assessments/ebible-srp1865.json` and component/transcriber provenance are established. |

## 3. Readiness requirements per John 9 pilot destination

[The John 9 usability pilot](../JOHN_9_READING_DESK_PILOT.md) defines seven
reader destinations and four distinct evidence categories (`textual_witness`,
`event`, `context`, `interpretation`) alongside exact passage `wording` in
`reading-view-v1` / v3 bank records. Each requires a separate verified input
track before replacing the current honest planned-study state (`john-9` with
`source_ref: null`):

1. **Passage text (`JHN 9` exact wording & `wording` spans)**:
   - Blocked until at least one historical source passes `jeb sources inspect`
     for `DE` and provides a `sources/lock.json` entry covering `JHN` chapter `9`
     with explicit verse labels, absences, and `exact_edition` / `transcriber`
     attribution.
   - Any future modernization proposal remains separate from the faithful
     normalized source transcript and must respect literal owner choices
     (`svjet`, `vrjeme`, `covik`, `razumit` — no inferred inflections or
     automatic transliteration).
2. **Related blindness stories (`shared_motif` / comparison connections)**:
   - Cross-references stay strictly within `GEN, MAT, MRK, LUK, JHN` unless
     stored purely as external bibliographic metadata.
   - Each connection requires an explicit basis (`shared_motif`, `commentary`,
     `context`, or `mention_candidate`) and must not conflate shared motifs
     with identical characters or single events.
3. **Jesus as a character & Pharisees in historical context (`context` / entity dossiers)**:
   - Character/group records in `historical` or `bank` (`entity_type: person` /
     `organization`) keep narrative portrayal inside `JHN 9` separate from
     sourced historical-background works (`context`) and from unreviewed
     surface-grouping candidates.
   - No automatic alias merging or unreviewed original-name transliterations.
4. **Meaning, religious blindness & symbolism (`interpretation`)**:
   - Every explanation or symbolic reading requires an identified author/work,
     edition, exact `JHN 9` passage anchor, and explicit `unreviewed` /
     attributed status. No AI-generated exegesis or theological consensus claim.
5. **Textual witnesses / fragments (`textual_witness`)**:
   - Requires verified repository/edition identifiers, stated dating with
     uncertainty source, exact preserved verse/word coverage within `JHN 9`,
     and separation of fragment text preservation from historical event proof.
6. **Independent historical evidence (`event`)**:
   - Requires an explicit historical assertion, dated/provenanced external
     evidence, dependency tracking (non-independent witnesses do not multiply
     corroboration), and clear empty-state wording whenever no verified record
     is attached to this collection.

## 4. Ordered next concrete research actions (before any ingestion)

1. **Inspect Pešta 1868 (`svetopismostaro00daniuoft`) NT leaves for `JHN 9`**:
   Locate the NT table of contents after `n740.jpg` and the exact `JHN 9` scan
   leaf numbers/printed pages, recording any missing or unreadable leaves
   without transcribing verses into the corpus.
2. **Inspect Škarić `slog 10 (1861)` title and `JHN 1:1–5` / `JHN 9` page numbers**:
   Continue the open task from [LANGUAGE_ENTRY_BATCH_2026-10-31.md](LANGUAGE_ENTRY_BATCH_2026-10-31.md)
   so both 19th-century Latin Ijekavian/Ikavian scan witnesses have exact
   locator tables.
3. **Resolve `ebible-srp1865` assessment parity (optional comparison track)**:
   Create an evidence-linked `sources/assessments/ebible-srp1865.json` from the
   already inspected `FRT`/`INT`/`copr.htm` evidence so `jeb sources inspect
   --source ebible-srp1865` exposes the same structured five-check gaps as
   `crosswire-srkdijekav`.
4. **Complete `DE` exact-edition rights review for the chosen scan witness**:
   Obtain human review of exact-edition, digitization, and related-rights checks
   under [the rights policy](../RIGHTS_POLICY.md) before authoring a registry
   record or `sources/lock.json` entry.

## Related documents

- [John 9 reading-desk pilot](../JOHN_9_READING_DESK_PILOT.md)
- [Source comparison — 2026-10-31](SOURCE_COMPARISON_2026-10-31.md)
- [JHN 1:1–5 initial source candidates](JHN_1_1_5_CANDIDATE_RESEARCH_2026-11-18.md)
- [Language entry batch — 2026-10-31](LANGUAGE_ENTRY_BATCH_2026-10-31.md)
- [CrossWire provenance follow-up](CROSSWIRE_PROVENANCE.md)
- [CrossWire submission history](CROSSWIRE_SUBMISSION_HISTORY.md)
- [Rights policy](../RIGHTS_POLICY.md)
