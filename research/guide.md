# Following a source from discovery to review

[The library](README.md) is the source of identifiers and the master bibliography. [The builder's reply](https://github.com/ConFrantzeskos/Portolago-Leros/blob/4d66da4/film/site/review/briefs/codex.md#L22-L30) confirms the route. Claude can retrieve the public originals through the links in the catalogue. GitHub carries the public references and checksums. The collecting machine keeps the files. No external service or account is required.

## Read blind

A reader who must work blind gets a question and the authorised unmarked source with its credit. In a fresh session use `python3 -B research/review.py blind Q01`. It emits a neutral prompt. Someone else supplies the material separately. Submit the reading before opening the claims, other readings, model, images with markings or search results. Stop here until then.

## Start with a question

Use [the research questions](questions.csv) and the [current board](../pipeline/vision/canon/board.md). The first pass concerns Q01 shore, Q02 market and Q03 shops. [The mission](mission.md) opens Q04–10. [File 04](dossiers/04-air.md) addresses aerial coverage and includes Q05. [File 03](dossiers/03-ground.md) follows Q01 and [the File 23 readings](../film/site/review/evidence/repeats-23-codex.md) use Q11 to trace repeated claims. See the [shared receipt register](archive.md) before repeating any retrieval. Check the latest brief and [wanted list](wanted.md) before starting a new search.

Run the following from the Git checkout with Python 3.9 or later.

```sh
python3 -B research/catalogue.py find Portolago
python3 -B research/review.py review Q01
python3 -B research/review.py find 'Λακκί' --limit 15
python3 -B research/review.py find 'C002' --json --limit 0
python3 -B research/review.py find Faccioli --pages --limit 0
```

The catalogue command looks for all the given terms within a record. The review command gathers the current question, assessments, readings and Codex search runs. Use `find` for one phrase or ID, folding case, accents and punctuation. A short list of aliases covers common place and building names. Check other forms manually. Hit counts are lines. They can include the same witness many times.

The review search covers tracked public research files, bibliography, photographs, market sources and dimensions, archive list, film facts, canon and survey notes. It includes the evidence desk’s Markdown and CSV files from the fetched `origin/antigravity/evidence` snapshot, excluding correspondence. The revision or coverage gap is printed to the terminal. The optional pages search adds local historical source PDFs from the [Codex receipts](receipts.csv) and requires Poppler's `pdftotext`. Files served without a PDF extension are recognised by the PDF header in held books, documents and articles. Check page images separately. Scans may lack a text layer or have corrupt characters.

## Keep one library

1. Match the publication, plate, file or version to the existing public records. Check the item number, credit, edition, page, crop and parentage. Reserve a fresh identifier on your own desk's list. Changes to a different desk's list go back to its maintainer. No private items, paths or personal details.
2. Follow the [library instructions](README.md) for originals, metadata and the [search log](searches.csv). For a Codex copy record its byte count, initial ID if any, and date in [receipts.csv](receipts.csv). The catalogue alone holds the URL and SHA-256. Give earlier copies with unknown acquisition dates an explicit note. A catalogue snapshot and a film are different things. Keep the actual files on the collecting machine. Never execute archived HTML.
3. Put the reading with the survey or evidence notes. Link a discrete observation in [readings.csv](readings.csv) to its question, source, page or frame, family and limits. Give related reprints the same family. Set the family to `unknown` if unresolved. Use [assessments.csv](assessments.csv) for the precise proposition, readings for and against, consequences and next test. These are working evaluations. Only the builder changes the authoritative tables and locks layers.
4. A second reading of one item can agree. Verification needs an independent source and a reader who did not know the first answer. The code checks for common catalogue ancestors, shared bytes, shared family, missing evidence and open conflicts. A person must assess the actual independence, uncertainty, scope and agreement.
5. Report new IDs, missing holdings, contrary readings and affected decisions in [findings](../film/site/review/findings.md). Preserve earlier versions through Git. See [method](method.md) for the search protocol and the limits of the first round.

## Check a handover

```sh
python3 -B research/catalogue.py
python3 -B research/review.py check
python3 -B research/test_review.py
python3 -B research/review.py audit
```

The first three work without original files. Each held X record needs one receipt and each receipt needs a held record. Audit is for the collecting machine. It lists missing or changed receipts. For an authorised public source, `python3 -B research/review.py restore X0015` uses curl and the catalogue URL to recover a missing copy. It requires HTTPS, accepts only the recorded bytes and never overwrites. A legacy HTTP address can identify an existing local file for search and audit. It cannot trigger a download. Live HTML can change with each request. Record a new version separately or use the saved original where permitted. Catalogue-only leads have no recoverable bytes here.

For a new export run `python3 -B research/catalogue.py csl` locally. The resulting `catalogue.json` is disposable. Keep the lists in Git and use them for copy-specific URLs, rights, ancestry and checksums.
