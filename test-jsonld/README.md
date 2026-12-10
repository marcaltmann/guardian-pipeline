# test-jsonld

Scratch prototype for a planned JSON-LD (schema.org) export of the canon-list data. Nothing here is part of the pipeline yet.

## Goal

A general format that can hold data from several canon projects, such as:
- the Guardian poll
- similar lists such as "The Best Hundred Books"
- polls taken during a lecture

Its main target is Canon Shelf. The lists there are kept as TSV for now, for lack of a better format. Every list that has been checked more than once will be converted to this format. A frontend comes later, once the format is settled.

Requirements so far:
- JSON, published as JSON-LD with schema.org types
- largely normalized
- our own ids, with Wikidata ids only as extra links

## Kinds of lists

The format has to cover these kinds of list:

1. **All ballots public**: every voter's ballot is known. Examples: Guardian 2026, [Ten Great Novels](https://lehkost.github.io/ten-great-novels/index.html), and the [Seminarkanon 2026–27](https://lehkost.github.io/seminarkanon-2026-2027/), where voter names are pseudonymized.
2. **Some ballots public**: only part of the voters' ballots is known. Example: New York Times 2024.
3. **Jury list**: a named jury of several people publishes a best-of list, with no individual votes known. Examples: `2024-spiegel-canon` and `2025-spiegel-canon-international` in Canon Shelf.
4. **Personal list in a major publication**: one person publishes their list, for example Marcel Reich-Ranicki or Robert McCrum.
5. **Personal favourites without a publication context**: lower priority.

Ballots can be ranked (the Guardian has ten ranked votes per voter) or unranked (Ten Great Novels), and the number of votes per ballot varies.

## Proposed vote model

Proposed, not yet agreed. The aim is to keep the model as simple as possible.

- **A vote** always has three fields, none of them optional:
  - the voter id
  - the work id
  - the canon id, meaning the list or poll the vote belongs to
- **Rank:** a vote has a rank if and only if its canon is ranked. In a ranked canon every vote has a rank; in an unranked canon no vote has one, and the key is left out rather than set to null. So there are exactly two shapes of vote, and a canon never mixes them.
- **One voter per vote**, always. The voter can be a person or a group.
- **Jury lists (kind 3):** the jury itself is the voter, an `Organization` with the jurors as `member`s. A jury whose members are unknown, or only partly known, works the same way.
- **Personal lists (kind 4):** the list has a single voter.

Why the model looks like this:
- **No null rank:** if `rank` could be null on any vote, everything that reads the data would have to handle that case. Here the canon decides once whether ranks exist.
- **No dummy rank for unranked votes:** an earlier draft gave every unranked vote rank 1. That rank carries no meaning, yet still reads as "first place", for example when points are given by position.
- **No copied jury votes:** an earlier draft copied a jury's votes to every juror. That would record individual choices nobody made. It would also make the jurors identical nodes in the voter–work graph, and give a list five times the weight just because its jury had five members. With the jury as voter, the data stays true, and how much a jury counts is decided in the analysis.

## Contents

Example data: Adam Roberts's ballot in the Guardian 2026 poll, taken from the pipeline data. The prefix `cl:` expands to `https://w3id.org/canonlists/` and `clv:` to `https://w3id.org/canonlists/vocab/`.

| File | What it shows |
| --- | --- |
| `adam-roberts.jsonld` | The voter: a schema.org `Person` with the id `cl:p1fkf94q5v` and `sameAs` Wikidata `Q350734` |
| `authors.jsonld` | The ten authors on his ballot, as `Person`s with `p1` ids and Wikidata links |
| `works.jsonld` | The ten works, as `Book`s with `w1` ids, an `author` link and Wikidata links. Earthsea is a `BookSeries`, because its Wikidata entry is the series |
| `guardian-2026.jsonld` | The canon: an `ItemList` and `clv:Canon` with the readable id `cl:guardian-2026`, published by The Guardian, ranked, of the kind `clv:AllBallotsPublic` |
| `votes-adam-roberts.jsonld` | The ten votes as flat records (`voter`, `work`, `canon`, plus `rank` because the canon is ranked) |
| `ballot-adam-roberts.jsonld` | The same ballot as a schema.org `ItemList` of `ListItem`s, with Adam Roberts as `author` and the canon as `isPartOf` |
| `main.py` | Loads all the files into one graph, prints it as Turtle and runs the checks below |
| `mint.py` | Mints new ids and validates existing ones |

The scripts use the root project's environment. Their one extra dependency, `rdflib`, is in the root `dev` dependency group, which `uv run` installs by default. Run them from the repository root:

```sh
uv run test-jsonld/main.py           # print the graph and check it
uv run test-jsonld/mint.py w1 5      # mint five work ids
uv run test-jsonld/mint.py --check p1fkf94q5v
```

`main.py` exits with an error if:
- a minted id has a wrong check character
- an id is referenced but described nowhere
- a canon has no known list kind or no known `itemListOrder`
- a vote in a ranked canon has no rank, or a vote in an unranked canon has one
- a vote's rank differs from its list item's position

## Design choices in the examples

These are suggestions to discuss, not decisions.

- **Canon type:** a canon is both a schema.org `ItemList` and a `clv:Canon`. Every kind of canon ends in a list of works, and `ItemList` is not a `CreativeWork`, so canons can't be mistaken for works. `clv:Canon` tells canons apart from ballots, which are `ItemList`s too. When the published result is known, it goes into the canon's `itemListElement`, the same way a ballot's entries do. The Guardian example doesn't include it yet.
- **Canon properties:**
  - `itemListOrder` says whether the canon is ranked: `ItemListOrderAscending` or `ItemListOrderDescending` for ranked, `ItemListUnordered` for unranked. These are schema.org's own values, so no flag of our own is needed. Unranked ballots use `ItemListUnordered` and `ListItem`s without `position`.
  - `clv:listKind` names one of the five kinds of list: `clv:AllBallotsPublic`, `clv:SomeBallotsPublic`, `clv:JuryList`, `clv:PublishedPersonalList` or `clv:PersonalFavourites`. This also records whether all ballots are known.
- **Canon vs. dataset:** the canon is what was published, for example by the Guardian. Our compiled data about it (ballots, votes, ids) would be a separate schema.org `Dataset`, with `about` pointing to the canon and its own `creator`, `license` and `distribution`. This keeps credit apart: the Guardian published the list, and the research group made the dataset. A `Dataset` is also what makes the data findable and citable.
- **Work types by kind:**

  | Kind | Type |
  | --- | --- |
  | Single work | `Book`, or `CreativeWork` for anything that isn't a book |
  | Series | `BookSeries` |
  | Collection or oeuvre, e.g. "all poems by Shakespeare" | `Collection`, with an optional `hasPart` for parts that have entities of their own |
- **Vote vocabulary:** schema.org has no type for a vote in a poll; `VoteAction` is meant for elections. The votes therefore use their own small vocabulary (`clv:Vote`, `clv:voter`, `clv:work`, `clv:rank`, `clv:canon`). The JSON keys stay plain, and the mapping lives in the `@context`.
- **Votes and ballots share ids:** each vote has the same id as the matching `ListItem` in the ballot. Loaded together, they become one node that is both a `clv:Vote` and a `schema:ListItem`. So the flat vote records can be the stored data, and the `ItemList` a published view of the same votes.
- **Vote ids come from the work, not the rank:** a vote's id is `<canon>/<voter>/<work>`, for example `cl:guardian-2026/p1fkf94q5v/w19h89cwhp`. That way unranked votes, which have no rank, still get unique ids.
- **Ballot ids:** a ballot's id is `<canon>/<voter>`.
- **Mentions vs. entities:** a list item's `name` is the title as the voter wrote it. Its `item` points to the work entity. A mention that can't be matched to Wikidata still gets a work entity with a minted id.

## How it fits the plan

- **Ids** follow the NOID style: the betanumeric alphabet `0123456789bcdfghjkmnpqrstvwxz`, a shoulder (`w1` works, `p1` persons, `v1` pseudonymous voters), a random blade of seven characters and a final NCDA check character computed over the local part. In `p1fkf94q5v`, `p1` is the shoulder and `v` is the check character.
  Plain sequential ids like Wikidata's (`W1`, `W2`, …) were the alternative.
- **Canons** keep readable slugs such as `guardian-2026` instead of minted ids.
- **IRIs** take the form `https://w3id.org/<namespace>/<id>`, for example `https://w3id.org/canonlists/p1fkf94q5v`. The namespace is registered with w3id.org, and opening the IRI in a browser redirects to the JSON document, hosted for example on GitHub Pages. The namespace `canonlists` is a working choice, not final.
- **External links** such as Wikidata are optional `sameAs` properties. They are not the entity's id.

## Not done yet

- A jury example (kind 3), which needs a Canon Shelf jury list or placeholder members
- An unranked example (for example Ten Great Novels)
- A `Dataset` example
- The Guardian's published top 100 in the canon's `itemListElement`
- Work kinds beyond `Book` and `BookSeries` in the examples: a `Collection` with `hasPart`
- A shared pad with these examples for discussion
- The manual registry of minted ids
- A JSON-LD output stage in the pipeline

## Open questions

- **Counting juries:** whether a jury counts once or once per member in the analysis. The data leaves this open on purpose.
- **Canon vs. poll:** for now one entity stands for both the published list and the poll behind it. The poll may need to become an entity of its own if it ever needs details such as dates or instructions to voters.
- **`isPartOf`:** schema.org defines it between `CreativeWork`s, but ballots and canons are `ItemList`s. schema.org treats such definitions as hints, but a strict validator may complain. `clv:canon` would be the alternative on ballots.
- **Work types:** which types other kinds of work need, beyond the table above.

## Further reading

- The schema.org page for each type used here, e.g. [ItemList](https://schema.org/ItemList), [ListItem](https://schema.org/ListItem), [Collection](https://schema.org/Collection), [Dataset](https://schema.org/Dataset)
- [The full type hierarchy](https://schema.org/docs/full.html) and [the data model](https://schema.org/docs/datamodel.html)
- R. V. Guha, Dan Brickley, Steve Macbeth: "Schema.org: Evolution of Structured Data on the Web", *Communications of the ACM*, 2016
- Dean Allemang, James Hendler, Fabien Gandon: *Semantic Web for the Working Ontologist*, 3rd edition, 2020
- [JSON-LD Playground](https://json-ld.org/playground/), for seeing what a `@context` turns a file into
