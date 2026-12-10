"""Load every example .jsonld file into one graph, print it as Turtle and check it.

Checks:
- every minted id (shoulders w1, p1, v1) has a correct NCDA check character
- every cl: id that is referenced is also described somewhere
- where a vote is also a ballot's list item, its rank equals the item's position
- every canon states its list kind and its order (ranked or unordered)
- a vote has a rank if and only if its canon is ranked
"""

import re
import sys
from pathlib import Path

from rdflib import RDF, Graph, Namespace, URIRef

from mint import is_valid

HERE = Path(__file__).parent
CL = Namespace('https://w3id.org/canonlists/')
CLV = Namespace('https://w3id.org/canonlists/vocab/')
SCHEMA = Namespace('https://schema.org/')
LIST_KINDS = {
    CLV.AllBallotsPublic,
    CLV.SomeBallotsPublic,
    CLV.JuryList,
    CLV.PublishedPersonalList,
    CLV.PersonalFavourites,
}
RANKED = {SCHEMA.ItemListOrderAscending, SCHEMA.ItemListOrderDescending}
ORDERS = RANKED | {SCHEMA.ItemListUnordered}
MINTED = re.compile(r'^(w1|p1|v1)[0-9a-z]+$')


def main():
    g = Graph()
    for path in sorted(HERE.glob('*.jsonld')):
        g.parse(path, format='json-ld')
    g.bind('schema', SCHEMA, override=True, replace=True)
    g.bind('cl', CL)
    g.bind('clv', CLV)
    print(g.serialize(format='turtle'))

    problems = []
    subjects = {s for s in g.subjects() if isinstance(s, URIRef)}
    cl_ids = {t for t in g.all_nodes() if isinstance(t, URIRef) and t.startswith(CL) and not t.startswith(CLV)}

    for iri in sorted(cl_ids):
        local = iri.removeprefix(str(CL))
        for part in local.split('/'):
            if MINTED.match(part) and not is_valid(part):
                problems.append(f'bad check character: {part} in {iri}')
        if iri not in subjects:
            problems.append(f'referenced but not described: {iri}')

    for vote, rank in g.subject_objects(CLV.rank):
        position = g.value(vote, SCHEMA.position)
        if position is not None and position != rank:
            problems.append(f'rank {rank} != position {position}: {vote}')

    for canon in g.subjects(RDF.type, CLV.Canon):
        if g.value(canon, CLV.listKind) not in LIST_KINDS:
            problems.append(f'canon without a known list kind: {canon}')
        if g.value(canon, SCHEMA.itemListOrder) not in ORDERS:
            problems.append(f'canon without a known itemListOrder: {canon}')

    for vote in g.subjects(RDF.type, CLV.Vote):
        canon = g.value(vote, CLV.canon)
        ranked = g.value(canon, SCHEMA.itemListOrder) in RANKED
        has_rank = g.value(vote, CLV.rank) is not None
        if ranked and not has_rank:
            problems.append(f'vote without rank in ranked canon: {vote}')
        if not ranked and has_rank:
            problems.append(f'vote with rank in unranked canon: {vote}')

    print(f'{len(g)} triples, {len(cl_ids)} cl: ids', file=sys.stderr)
    for p in problems:
        print('PROBLEM', p, file=sys.stderr)
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
