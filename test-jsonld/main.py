from pathlib import Path

from rdflib import Graph

def main():
    g = Graph()
    g.parse(Path(__file__).parent / "adam-roberts.jsonld", format="json-ld")
    g.bind("schema", "https://schema.org/", override=True, replace=True)
    print(g.serialize(format="turtle"))


if __name__ == "__main__":
    main()
