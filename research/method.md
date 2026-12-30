# How to investigate one question about Leros

**Claude’s archive is the first place to look.** Ask which lists he searched, how far, in which languages and what could not be indexed. Preserve his identifiers. The public register supplies a route from question to source to decision. It has no authority over the private catalogue or the [verification standard](../pipeline/vision/standards/verified.md).

## Scope of the first review

On 28 December 2026 UTC three groups of searches used ranked web or image results, including domain filters. The [log](searches.csv) reconstructs the expressions, limits as recorded, number of hits screened and selection decisions from the searchers' reports. The war search was already in progress when the builder limited current work to Q01–03. Its leads are parked.

| Route | Expressions | Hits including repeats | Files kept from this route |
|---|---:|---:|---|
| Greek collections and scholarship | 13 | 70 | X0001, X0003 |
| Italian planning and finding aids | 14 | 73 | X0004–X0007, X0054 |
| War images and films | 23 | 36 | X0008–X0010 |
| Total | 50 | 179 | 10 |

A hit is a search result shown to a reader. Some were duplicates or inaccessible. The log lacks an itemised list of every rejected hit and a second independent screen. The 179 hits cannot yield a unique publication count or a recall estimate. Search ranking and language coverage can change. Direct checks, citation tracing, the builder's return, earlier project finds, catalogue records and methods references entered separately. Eight REF rows describe direct checks outside the ranked counts. The original 49 queries returned 174 hits. IT14 sought the remaining part of Mangione and added five. [Receipts](receipts.csv) count local files. The [catalogue](catalogue/codex.csv) also identifies individual objects reproduced in books and archival files known only by inventory. [The leads](leads.md) include failed opens and useful exclusions.

This is a pilot review. It samples parts of sources and has no claim to exhaust the physical archives or even a single web catalogue. A zero in the log means that query returned no results within its recorded scope. It says nothing about an unindexed box, reverse of a photograph or missing scan.

## A repeatable search

1. **Frame the question before searching.** Specify place, date range, feature or practice, what would contradict the current account, minimum resolution and the decision at risk. Split a compound question into claims. Record any change of scope with its reason. Keep the original [question](questions.csv) and the old review available.
2. **Check what is held.** Search the eleven indexes through the builder, then the public evidence desk, canon and bibliography. Compare public shelf marks, plate numbers, authors and titles in the original script. Record the branch revision. Search terms in OCR, captions and finding aids independently. A facsimile with no text layer needs visual inspection.
3. **Search across languages and institutions.** Try each place against one feature and one record type at a time. Log the actual expression, interface, collection filters, date, sort order, pages or result limit and count, including failed opens. Record the institutional catalogue separately from a web search restricted to its domain. Follow names of designers, firms, custodians and historic offices. Check neighbouring plates, enclosures, reverse sides and successive editions. Trace references backwards to the earliest accessible object and forwards to corrections.
4. **Screen twice.** For future rounds retain the result URL or call number and disposition for each candidate before deduplication. Independently screen title and catalogue description, then the full item. Accept material that can test the question, clarify provenance or disprove an attribution. Keep unresolved candidates pending with the reason. Reconcile divergent inclusion decisions against the stated scope and preserve disagreements. A snippet alone cannot supply a finding.
5. **Extract the smallest defensible observation.** Preserve original wording where permitted, plus a separately attributed working translation for disputed terms. Record page in print and in file, figure, revision, object ID, date basis, source family, condition and uncertainty. Keep observation, caption, inference and consequence separate. Trace cropped or mirrored views, reprints, newsreel edits and copied text back to the same ancestor. File hashes establish byte identity only.
6. **Review blind and compare.** Give another reader a neutral prompt and appropriately credited raw item, with no marked overlay, answer, desired date or discussion. Have them record what could disprove their reading and submit it before comparison. Check agreement on the same original separately from corroboration by an unrelated original. An unresolved ancestor, conflicting passage or scale too coarse to decide keeps the claim open. The software tests necessary conditions. The evidence desk must still explain why the roots are independent and the observations comparable.
7. **Close a pass, then revisit.** List repositories covered and missed, adverse evidence, alternative interpretation, outstanding requests, and the exact decision the evidence permits. Stop the pass when the planned collections and citation trails are checked or specific barriers are recorded. Repeat after an accession, a correction, a new source or before the relevant layer is locked. Reopen dependent claims and alert the builder and evidence desk when a reading changes. Keep the project's weekly blind spot check.

We adapt search reporting from [PRISMA-S](https://doi.org/10.1186/s13643-020-01542-z) and preserve collection, series, file and item context following [ISAD(G), section 2](https://www.ica.org/app/uploads/2024/01/CBPS_2000_Guidelines_ISADG_Second-edition_EN.pdf#page=12). The project has its own historical questions and verification rules.

### Search vocabulary to extend

| Question | Place and feature variants | Record types to try |
|---|---|---|
| Shore | Λακκί, Λακκίου, Λέρου, Lero, Leros, Porto Lago, Portolago, Laki, Lepida, Λέπιδα | αποξήρανση, προκυμαία, bonifica, fognatura, banchina, piano quotato, collaudo, sounding sheet, survey fair copy |
| Shops and market | Via Querini Stampalia, Querini, αγορά, καταστήματα, mercato coperto, botteghe | concessione, affitto, ruoli, capitolato, libretto delle misure, μισθωτήριο, numbered stall plan |
| Harbour and daily life | Λιμάνι, Δωδεκάνησα, Dodecaneso, Ägäis, Leros Hafen | ακτοπλοΐα, barcaioli, tariffario, Hafenplan, Kriegstagebuch, Wochenschau, sortie log, contact sheet, passenger timetable |

Keep official and local place names together. Check variant spellings and OCR errors. An island, a bay, a naval base and the civilian town can share an index entry. Military, colonial and tourist collections disproportionately feature ceremonial fronts and institutions. Deliberately seek counterviews through Greek scholarship, municipal records, trades, family collections, workers, passengers, local press and consented oral histories. Silence in a government series cannot establish the absence of a community or practice.

### Tests specific to the material

- **Design and construction.** Record drawing versus revision, contract, completion, occupied condition, damage or restoration. For levels record datum, units, benchmark, scale and survey date. For photographs separate what is visible from when and where it is said to be. No backdating from a modern façade without evidence of continuity.
- **Film and photographs.** Record repository and original item number, rights, capture date range and publication or upload date separately. For film include edition, reel, source time base, in and out frames and adjacent shots. Record edits and reversals. A catalogue description alone cannot establish shot content. For IIIF objects preserve the manifest and canvas identifiers, region or time interval, accompanying credit and access date. [IIIF Presentation 3](https://iiif.io/api/presentation/3.0/)
- **Daily life and testimony.** Compare stated rules or tariffs with dated accounts of actual use. Distinguish exile, imprisonment, medical care and reform by place, period and institution. Protect identities and consent. Keep private material with the authorised custodian. Contemporary visions of renewal belong to Q10 and stay separate from historical claims.

## Which system fits?

Use [the project library](README.md). Claude works in the cloud, reads GitHub and retrieves originals from the public links provided. The machine acquiring a copy keeps its bytes. Send changes via the project handover. Private holdings stay with the authorised custodian and have no public record. Use stable source IDs in notes even when an importer reassigns local keys. Public field names can map to identifier, title, creator, language, issued, source, relation, provenance and rights in [DCMI terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/).

| Need | Recommendation if there is a gap | Acceptance check |
|---|---|---|
| Citations, scholarly publications and persistent identifiers | [Zotero](https://www.zotero.org/support/kb/importing_standardized_formats) can import the CSL JSON generated by the project. Trial it once in an empty local library with sync off. | Check Greek titles, source IDs, author strings, archive references, public URLs and rights notes. The basic export leaves dates in notes and keeps authors as literal names. Preserve the CSV files including links to secondary copies and their checksums. |
| Sequences of archival photographs | [Tropy](https://docs.tropy.org/) can organise several photos as one item with archival metadata, selections and transcriptions. Use only if the existing index lacks that ability. | Test one front and back pair with its series, box, folder, local credit and order intact. Retain original bytes independently. |
| A curated public exhibition | [Omeka S](https://omeka.org/s/docs/user-manual/content/items/) supports linked items, media and item sets. Defer until publication is authorised. | Trial only cleared public descriptions and media. Check credit, rights and item relationships. |

The first combined export had 1,181 entries from 1,362 records, omitting those marked `same_as`. This counts unlinked records, including distinct pages and catalogue descriptions. It cannot be used as a count of independent sources. The file was validated against the [CSL input schema](https://github.com/citation-style-language/schema/blob/master/schemas/input/csl-data.json). A live Zotero import remains untested. If a shared group is considered later, review [group permissions](https://www.zotero.org/support/groups) and [attachment limits](https://www.zotero.org/support/attaching_files) first. Linked files are unavailable in group libraries. No group, service, account, sync or public exhibit was created.
