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

- `adam-roberts.jsonld`: one schema.org `Person` (Adam Roberts) with the id `cl:p1fkf94q5v` and a `sameAs` link to Wikidata `Q350734`. The prefix `cl:` expands to `https://w3id.org/canonlists/`.
- `main.py`: parses that file with rdflib and prints it as Turtle, to check that the JSON-LD context gives the expected triples.

It uses the root project's environment. Its one extra dependency, `rdflib`, is in the root `dev` dependency group, which `uv run` installs by default. Run it from the repository root:

```sh
uv run test-jsonld/main.py
```

## How it fits the plan

- **Ids** follow the NOID style: the betanumeric alphabet `0123456789bcdfghjkmnpqrstvwxz`, a shoulder (`w1` works, `p1` persons, `v1` pseudonymous voters) and a final NCDA check character computed over the local part. In `p1fkf94q5v`, `p1` is the shoulder and `v` is the check character.
  Plain sequential ids like Wikidata's (`W1`, `W2`, …) were the alternative.
- **IRIs** take the form `https://w3id.org/<namespace>/<id>`, for example `https://w3id.org/canonlists/p1fkf94q5v`. The namespace is registered with w3id.org, and opening the IRI in a browser redirects to the JSON document, hosted for example on GitHub Pages. The namespace `canonlists` is a working choice, not final.
- **External links** such as Wikidata are optional `sameAs` properties. They are not the entity's id.

## Not done yet

- Example JSON for persons, works and votes, collected in a shared pad for discussion
- Ballots as `ItemList`s of `ListItem`s (`position`, `item`, voter as `author`)
- Work entities (`Book`, with a `kind` and `hasPart`)
- The manual registry of minted ids
- A JSON-LD output stage in the pipeline

## Open questions

- **Votes and schema.org:** how the flat vote record above maps to schema.org, and how it relates to the earlier idea of ballots as `ItemList`s.
- **Partly public polls (kind 2):** how to mark a poll whose ballots are only partly known.
- **Work types:** `Book` probably isn't enough, because some works aren't books.
