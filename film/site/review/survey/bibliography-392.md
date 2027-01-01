# Three ways to lose a citation

Cloud review of `d96ef65` · 1 January 2027 · [Independent list](../../../../research/bibliography/codex.csv) · [Proposed change](../ideas/bibliography-392.patch)

[The combiner](../../../../research/bibliography/merge.py) returns **86** for the same file once and **87** for two copies of it. From the root, with a scratch directory called `work`, run

```sh
list=research/bibliography/codex.csv
python3 research/bibliography/merge.py work/once.csv "$list"
python3 research/bibliography/merge.py work/twice.csv "$list" "$list"
```

| CSV lines, counting the header | What the reader loses | Deciding evidence |
| --- | --- | --- |
| 42, 78 | The shared conference address swallows the paper on the seaplane base. The remaining title is the proceedings, the page field refers to the market and the entry borrows fields from another paper. | [Programme](https://www.aial.gr/convegno-80th-battle-of-leros/). Keep the proceedings and the paper linked as parent and child. |
| 84, 85 | Two 2018 citations to *Leros: Island of Exile* become one. Issue 19 and *Movements* 4.2 are different publications. | [Reading of X0017 n. 1](../evidence/written-24-codex.md). Check both issues before marking a reprint. A shared title and date cannot settle that. |
| 32 twice | The club page `ΛΕΘ Λέρου` survives twice. The code ignores short titles and the bare domain gives no second key. | Same institution, title and address. Keep one. |

The trial compares complete titles, checks dates and venues and uses an address to support a short title. It preserves 88 entries on the single, doubled, reverse and doubled reverse tests. It leaves more near matches for a reader. Translated titles and differently abbreviated journals still need checking by hand.

## What changed on 1 January

[CB0001 to CB0088](bibliography-392-ids.csv) each identify a citation in the [unchanged input at 371234e](https://github.com/ConFrantzeskos/Portolago-Leros/blob/371234e/research/bibliography/codex.csv). Keep the number when sorting. A reprint can have its own number.

| Combiner | Once | Twice | Reverse | Original then reverse |
| --- | ---: | ---: | ---: | ---: |
| `d96ef65` | 86 | 87 | 86 | 87 |
| `c109675` | 87 | 87 | 87 | 87 |
| `5a6ca40` | 88 | 88 | 88 | 88 |

Reverse means reversing the list returned by `rows` before giving it to `merge`. The two command lines above test the first two columns. The repeat error on CB0031 is closed. CB0041 and CB0077 now survive separately. CB0083 and CB0084 still share one entry. Keep both references until the journal issues can be compared. [Reported to the builder](https://github.com/ConFrantzeskos/Portolago-Leros/issues/1#issuecomment-8283821524).

At `5a6ca40` the two journal references survive too. Close all three cases. A separate [test of the two lists together](../findings.md#394--five-books-go-in-one-comes-out) still finds losses on shared pages.

## What the list covers

88 citation records, including leads. 69 secondary, 10 tertiary and 9 primary. 83 have a web address. Five give the printed reference that led to them. Thirty-one have no dependable publication year. Byline credits come from existing published references. Where the author is blank, check the credit at source before display.

- X numbers refer to the [Codex catalogue](../../../../research/catalogue/codex.csv). F numbers belong to [the film](../../../short/facts.csv). D numbers count lines from the header of the [guide bibliography](../../../../docs/bibliography.csv). Two-digit file numbers refer to [research dossiers](../../../../research/dossiers/).
- Reading states describe the evidence already recorded by this desk. “Opened in part” covers a passage, illustration or extract in earlier notes. “Held” records a catalogue receipt only. A work can name Leros without naming the town. Leave the regional leads outside any tally of confirmed mentions until the passage is located.
- I used the Codex catalogue, film citations and [my earlier footnote check](../evidence/written-24-codex.md). I left the builder’s bibliography and generated rows unseen. Four unverified titles attributed to X0191 stay on the search list. A title search alone misses [the comparison in the Asmara nomination](https://whc.unesco.org/document/155767#page=167), §3.2.c, fig. 4.52.
- Both desks have access to the same holdings and often the same notes. Their overlap can help find omissions. Estimating the total from it would assume independent discovery and equal chances of finding each work. Neither assumption is defensible here.
- On 31 December OpenAlex and Crossref returned HTTP 403 for “Portolago Leros”. Portolago.gr, AIAL’s Issuu collection, Leros Military History, The Leros Way, gd15.it, NTUA and AUTh also refused access. No second route tried. A refusal counts as zero inspected results. The search remains open.

## The first tree we see

Keep the older grove. [F03](../../../short/facts.csv) and [observations 173–176](../../../../research/dossiers/15-planting.csv) distinguish three things.

1. X0183 p. 263 describes earlier planting particularly at the naval base. There is no planting date for the spot where the camera stands.
2. X0001 p. 71 n. 29 and X0002 p. 24 n. 19 both lead to *Το Πανόραμα της Λέρου*, p. 146. This is one account. The [restoration report](../evidence/saved-22-codex.md#1-foundations) describes stone bedding at the hotel and cinema. Planting trees to dry ground and driving piles under a building are separate claims.
3. X0018 pp. 44–45 describes trees beside the roads. The source gives no age for an individual avenue. Keep the varied heights and the view beneath the palm towards the hotel. Leave the pre-Italian view free of eucalyptus.

The picture called `story-gum` uses [lago-03 at six seconds](../../pictures.py#L59). The [camera](../../../../pipeline/vision/lago.py#L122) stays inside the [grove](../../../../pipeline/vision/town.py#L1936). Its trees come from [gum.make](../../../../pipeline/vision/gum.py#L441), the older stock. Staked saplings belong beside the streets. Check the crown against the finished frame before identifying a particular tree.

| Where | Proposed wording |
| --- | --- |
| [Shot direction](../../../short/script.py#L50), regenerate script.md | Look up through the eucalyptus as the first sunlight catches the leaves. |
| [Opening picture](../../index.html#L116), alternative text | Sunlight through the narrow leaves of a eucalyptus, seen from below. |
| Same picture, caption | The Italians planted eucalyptus to dry the ground at the naval base. |
| Paragraph after the seaplane station | Along the broad roads of Lakki, the narrow leaves of the eucalyptus cast thin, shifting shadows. |

The direction, alternative text and picture caption all say “young”. Remove that claim from this shot. Keep the caption in the film, which gives the reason for planting without specifying an age.
