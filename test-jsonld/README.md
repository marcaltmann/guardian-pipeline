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

- **A vote** always has four fields, none of them optional:
  - the voter id
  - the work id
  - a rank
  - the canon id, meaning the list or poll the vote belongs to
- **Unranked ballots:** every vote gets the same rank, for example 1.
- **Jury lists (kind 3):** every jury member gets the same votes. Votes are copied for each member, rather than one vote having several voters.
- **Personal lists (kind 4):** the list has a single voter.

A vote with no optional fields has fewer possible states. If `rank` could be null, every consumer of the data would have to handle that case.

## Contents

Example data: Adam Roberts's ballot in the Guardian 2026 poll, taken from the pipeline data. The prefix `cl:` expands to `https://w3id.org/canonlists/` and `clv:` to `https://w3id.org/canonlists/vocab/`.

| File | What it shows |
| --- | --- |
| `adam-roberts.jsonld` | The voter: a schema.org `Person` with the id `cl:p1fkf94q5v` and `sameAs` Wikidata `Q350734` |
| `authors.jsonld` | The ten authors on his ballot, as `Person`s with `p1` ids and Wikidata links |
| `works.jsonld` | The ten works, as `Book`s with `w1` ids, an `author` link and Wikidata links. Earthsea is a `BookSeries`, because its Wikidata entry is the series |
| `guardian-2026.jsonld` | The canon: a `CreativeWork` with the readable id `cl:guardian-2026`, published by The Guardian |
| `votes-adam-roberts.jsonld` | The ten votes as flat records (`voter`, `work`, `rank`, `canon`), as in the proposed vote model |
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
- a vote's rank differs from its list item's position

## Design choices in the examples

These are suggestions to discuss, not decisions.

- **Vote vocabulary:** schema.org has no type for a vote in a poll; `VoteAction` is meant for elections. The votes therefore use their own small vocabulary (`clv:Vote`, `clv:voter`, `clv:work`, `clv:rank`, `clv:canon`). The JSON keys stay plain, and the mapping lives in the `@context`.
- **Votes and ballots share ids:** each vote has the same id as the matching `ListItem` in the ballot. Loaded together, they become one node that is both a `clv:Vote` and a `schema:ListItem`. So the flat vote records can be the stored data, and the `ItemList` a published view of the same votes.
- **Vote ids come from the work, not the rank:** a vote's id is `<canon>/<voter>/<work>`, for example `cl:guardian-2026/p1fkf94q5v/w19h89cwhp`. With unranked ballots every vote has rank 1, so ids built from the rank would collide.
- **Ballot ids:** a ballot's id is `<canon>/<voter>`.
- **Mentions vs. entities:** a list item's `name` is the title as the voter wrote it. Its `item` points to the work entity.

## How it fits the plan

- **Ids** follow the NOID style: the betanumeric alphabet `0123456789bcdfghjkmnpqrstvwxz`, a shoulder (`w1` works, `p1` persons, `v1` pseudonymous voters), a random blade of seven characters and a final NCDA check character computed over the local part. In `p1fkf94q5v`, `p1` is the shoulder and `v` is the check character.
  Plain sequential ids like Wikidata's (`W1`, `W2`, …) were the alternative.
- **Canons** keep readable slugs such as `guardian-2026` instead of minted ids.
- **IRIs** take the form `https://w3id.org/<namespace>/<id>`, for example `https://w3id.org/canonlists/p1fkf94q5v`. The namespace is registered with w3id.org, and opening the IRI in a browser redirects to the JSON document, hosted for example on GitHub Pages. The namespace `canonlists` is a working choice, not final.
- **External links** such as Wikidata are optional `sameAs` properties. They are not the entity's id.

## Not done yet

- A shared pad with these examples for discussion
- Work kinds beyond `Book` and `BookSeries` (collection, oeuvre), and `hasPart`
- The manual registry of minted ids
- A JSON-LD output stage in the pipeline

## Open questions

- **Partly public polls (kind 2):** how to mark a poll whose ballots are only partly known.
- **Kind of list:** whether a canon should state which of the five kinds it is.
- **Work types:** `Book` probably isn't enough, because some works aren't books. The examples use `BookSeries` for Earthsea; other kinds still need types.
- **Canon type:** the canon is typed as a plain `CreativeWork` for now.
