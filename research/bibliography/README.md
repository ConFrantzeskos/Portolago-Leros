# Everything ever written about Portolago

One row for each work, in any language, that mentions the town: scholarship, histories, theses, papers, guides, encyclopaedias, handbooks, memoirs. `builder.csv` and `codex.csv` are made **without either looking at the other**. Then they are laid side by side, and what only one of them has shows how much both may still be missing. The method is in [mission.md](../mission.md#how-to-go-deep).

Columns: `author, year, title, published_in, kind, language, about, pages, where_to_read, state, found_through`. `kind` is secondary, tertiary or primary. `state` is read, opened in part, found but not readable here, refused by the site, or a book that isn't online. No row from memory.

`merge.py` lays the lists together and compares them. The builder's list came from eight desks, each with its own shelf: Italian, Greek, other languages, works of reference, the makers, the war, people's own voices, and the Associazione Italiana Amici di Lero's shelf at Issuu. A second round and a part of a third followed, on the press, the trade papers, the web and works that could not be opened at first. **On 1 January 2027 the list has 2,992 works** (2,638 the day before): 540 read, 1,230 opened in part, 1,222 held already, found but unread, or seen only in an extract. What the first round's desks read is in [round-one](round-one/), by subject, with the page and the number of witnesses. **Those notes are finds, not facts.** Text recognition and search extracts went into them, so nothing moves into a dossier, a model or a page until somebody has looked at the printed page and a second, unrelated source agrees.

**The search isn't finished.** A desk may only stop after two whole rounds in a row, of at least 25 different searches each, that bring nothing new. Library catalogues have reached that point for most desks, and so has the full text at archive.org for the years 1922 to 1950. The open web hasn't.

What the newspapers of the time said is in [dossier 28](../dossiers/28-the-press-of-the-time.md).

**When you merge, look at what was split.** `merge.py` keeps works apart unless title, date and issue agree, or one web page gives both and the titles share two weighty words. Translations and shortened titles therefore come in twice and wait for a reader. It used to join whatever shared a web address, and five books on one page became one (Codex, 1 January).
