# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "jsonschema[format]==4.26.0",
#   "owlrl==7.6.2",
#   "pyshacl==0.40.2",
#   "rdflib==7.6.0",
# ]
# ///
"""Execute the public SKMS examples with uv run tests/test_skms.py."""

import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from owlrl import DeductiveClosure, RDFS_Semantics
from pyshacl import validate
from rdflib import (
    DCTERMS,
    OWL,
    RDF,
    RDFS,
    SH,
    SKOS,
    XSD,
    Dataset,
    Graph,
    Literal,
    Namespace,
    URIRef,
)
from rdflib.compare import isomorphic

SKILLS = Path(__file__).resolve().parents[1] / "skills"
EX = Namespace("https://example.org/schema/")
V = Namespace("https://example.org/terms/")
G = Namespace("https://example.org/graph/")
XL = Namespace("http://www.w3.org/2008/05/skos-xl#")


def asset(stage, name):
    return SKILLS / f"skms-{stage}" / "assets" / name


def turtle(stage, name):
    return Graph().parse(asset(stage, name), format="turtle")


def examples():
    dataset = Dataset(default_union=False)
    dataset.parse(asset("graph", "sample.trig"), format="trig")
    return dataset


def active_concepts(registry, scheme):
    return {
        term
        for term in registry.subjects(SKOS.inScheme, scheme)
        if (term, OWL.deprecated, Literal(True)) not in registry
    }


def map_document(record):
    """Apply the field crosswalk without deriving expected triples from the dataset."""
    subject = URIRef(record["id"])
    graph = Graph()
    for predicate, value in [
        (RDF.type, EX.Document),
        (DCTERMS.identifier, Literal(record["id"])),
        (DCTERMS.title, Literal(record["title"], lang="en")),
        (
            DCTERMS.format,
            URIRef("https://www.iana.org/assignments/media-types/" + record["format"]),
        ),
        (DCTERMS.type, V[record["type"]]),
        (EX.status, V[record["status"]]),
        (EX.steward, URIRef(record["owner"])),
        (DCTERMS.modified, Literal(record["modified"], datatype=XSD.dateTime)),
    ]:
        graph.add((subject, predicate, value))
    for topic in record["subject"]:
        graph.add((subject, EX.hasTopic, V[topic]))
    return graph


class DocumentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = turtle("vocabulary", "registry.ttl")
        cls.schema = turtle("ontology", "schema.ttl")
        cls.shapes = turtle("metadata", "profile.ttl")
        cls.record = json.loads(asset("metadata", "document.json").read_text())
        cls.doc = URIRef(cls.record["id"])
        cls.facts = map_document(cls.record)
        cls.profile = json.loads(asset("metadata", "profile.json").read_text())
        Draft202012Validator.check_schema(cls.profile)
        cls.validator = Draft202012Validator(
            cls.profile, format_checker=FormatChecker()
        )

    def test_release_bindings(self):
        self.assertEqual(self.registry.value(V.C0009, DCTERMS.isReplacedBy), V.C0011)
        for field, scheme, path in [
            ("subject", V.Subjects, EX.hasTopic),
            ("type", V.Kinds, DCTERMS.type),
            ("status", V.States, EX.status),
        ]:
            with self.subTest(field=field):
                allowed = active_concepts(self.registry, scheme)
                rule = self.profile["properties"][field]
                self.assertEqual(
                    {V[key] for key in rule.get("items", rule)["enum"]}, allowed
                )
                prop = self.shapes.value(predicate=SH.path, object=path)
                self.assertEqual(
                    set(self.shapes.items(self.shapes.value(prop, SH["in"]))), allowed
                )

    def test_json(self):
        self.validator.validate(self.record)
        for key in self.record:
            with self.subTest(missing=key):
                record = self.record.copy()
                del record[key]
                self.assertIn(
                    "required",
                    {e.validator for e in self.validator.iter_errors(record)},
                )
        for key, value, rule in [
            ("unknown", 1, "additionalProperties"),
            ("title", "  ", "pattern"),
            ("subject", [], "minItems"),
            ("subject", ["C0011", "C0011"], "uniqueItems"),
            ("subject", ["C9999"], "enum"),
            ("subject", ["C0009"], "enum"),
            ("subject", ["guide"], "enum"),
            ("owner", "no URI", "format"),
            ("modified", "2026-02-31T00:00:00Z", "format"),
        ]:
            with self.subTest(key=key, value=value):
                errors = list(self.validator.iter_errors({**self.record, key: value}))
                self.assertEqual([e.validator for e in errors], [rule])

    def test_schema_and_facts(self):
        facts = turtle("ontology", "facts.ttl")
        self.assertTrue(set(facts) <= set(self.facts))
        self.assertNotIn((self.doc, RDF.type, EX.Asset), facts)
        closure = self.schema + facts
        DeductiveClosure(RDFS_Semantics).expand(closure)
        self.assertIn((self.doc, RDF.type, EX.Asset), closure)
        self.assertIn((self.doc, DCTERMS.subject, V.C0011), closure)
        self.assertNotIn((V.C0011, RDF.type, EX.Asset), closure)

    def test_target_coverage(self):
        data = self.registry + self.schema + self.facts
        target = self.shapes.value(EX.AssetShape, SH.targetClass)
        self.assertEqual(target, EX.Asset)
        path = RDF.type / (RDFS.subClassOf * "*")
        expected = {self.doc}
        self.assertEqual(set(data.subjects(path, target)), expected)

        # No target can produce a conforming report. Check coverage independently.
        data.remove((self.doc, RDF.type, EX.Document))
        self.assertEqual(expected - set(data.subjects(path, target)), {self.doc})
        self.assertTrue(validate(data, shacl_graph=self.shapes)[0])

    def test_targets_and_shapes(self):
        data = self.registry + self.schema + self.facts
        for mode in ("none", "rdfs"):
            ok, _, message = validate(
                data, shacl_graph=self.shapes, inference=mode, meta_shacl=True
            )
            self.assertTrue(ok, message)
            cases = [
                (path, None)
                for path in self.facts.predicates(self.doc)
                if path != RDF.type
            ]
            cases.extend(
                [
                    (EX.hasTopic, V.C9999),
                    (EX.hasTopic, V.C0009),
                    (EX.hasTopic, V.guide),
                    (DCTERMS.title, Literal("Title", lang="fr")),
                    (DCTERMS.title, Literal("Title")),
                    (DCTERMS.modified, Literal("yesterday")),
                    (EX.steward, Literal("Team")),
                ]
            )
            for path, value in cases:
                with self.subTest(mode=mode, path=path, value=value):
                    bad = Graph() + data
                    bad.remove((self.doc, path, None))
                    if value is not None:
                        bad.add((self.doc, path, value))
                    ok, report, _ = validate(
                        bad, shacl_graph=self.shapes, inference=mode
                    )
                    self.assertFalse(ok)
                    self.assertTrue(
                        any(
                            (r, SH.focusNode, self.doc) in report
                            and (r, SH.resultMessage, None) in report
                            for r in report.subjects(SH.resultPath, path)
                        )
                    )

    def test_query_and_graph_scope(self):
        dataset = examples()
        query = asset("graph", "guides.rq").read_text()
        self.assertTrue(isomorphic(dataset.graph(G.instances), self.facts))
        self.assertTrue(
            set(dataset.graph(G.vocab))
            <= set(self.registry + turtle("taxonomy", "hierarchy.ttl"))
        )
        expected = [(self.doc, Literal(self.record["title"], lang="en"), V.C0011)]
        self.assertEqual([tuple(row) for row in dataset.query(query)], expected)
        vocabulary = dataset.graph(G.vocab)
        vocabulary += self.registry
        dataset.graph(G.vocab).set(
            (V.C0010, SKOS.prefLabel, Literal("Renamed", lang="en"))
        )
        self.assertEqual([tuple(row) for row in dataset.query(query)], expected)
        instances = dataset.graph(G.instances)
        instances.set((self.doc, EX.status, V.draft))
        self.assertEqual(list(dataset.query(query)), [])
        instances.set((self.doc, EX.status, V.active))
        edge = (V.C0011, SKOS.broader, V.C0010)
        dataset.graph(G.vocab).remove(edge)
        dataset.graph(G.provenance).add(edge)
        self.assertEqual(list(dataset.query(query)), [])


class VocabularyTests(unittest.TestCase):
    def test_queries(self):
        graph = (
            turtle("vocabulary", "registry.ttl")
            + turtle("taxonomy", "hierarchy.ttl")
            + turtle("thesaurus", "labels.ttl")
        )
        for term in list(graph.subjects(OWL.deprecated, Literal(True))):
            graph.remove((term, None, None))
        for label in graph.subjects(RDF.type, XL.Label):
            self.assertEqual(len(list(graph.objects(label, XL.literalForm))), 1)
        for role in ("prefLabel", "altLabel", "hiddenLabel"):
            for concept, label in graph.subject_objects(XL[role]):
                self.assertIn(
                    (concept, SKOS[role], graph.value(label, XL.literalForm)), graph
                )

        # Each mutation must identify the affected resource on the asserted graph.
        cases = {
            "missing-scheme": [":a a s:Concept ."],
            "cross-scheme": [
                ":a s:inScheme :one ; s:broader :b . :b s:inScheme :two ."
            ],
            "orphans": [":a a s:Concept ; s:inScheme :one . :one a s:ConceptScheme ."],
            "cycles": [":a s:broader :b, :c . :c s:broader :a ."],
            "parents": [":a s:broader :b . :c s:narrower :a ."],
            "s14": [
                ':a s:prefLabel "A"@en, "B"@en .',
                ':a s:prefLabel "A"@en ; xl:prefLabel :x . :x xl:literalForm "B"@en .',
            ],
            "s13": [':a s:altLabel "A"@en ; s:hiddenLabel "A"@en .'],
            "s27": [
                ":b s:narrower :a ; s:related :a .",
                ":a s:broaderTransitive :b ; s:related :b .",
                ":a s:broadMatch :c ; s:relatedMatch :b . :c s:broader :b .",
            ],
            "s46": [
                ":b s:exactMatch :a . :a s:broadMatch :b .",
                ":a s:exactMatch :b ; s:broadMatch :c . :b s:exactMatch :c .",
            ],
            "self-related": [":a s:related :a ."],
            "shared-scheme": [
                ":a s:inScheme :s ; s:closeMatch :b . :b s:inScheme :s ."
            ],
        }
        prefixes = f"@prefix : <{V}> . @prefix s: <{SKOS}> . @prefix xl: <{XL}> . "
        graph.parse(
            data=prefixes + ':x s:prefLabel "A"@en, "B"@fr . :y s:prefLabel "A"@en .',
            format="ttl",
        )
        queries = {
            p.stem: p
            for p in SKILLS.glob("skms-*/assets/*.rq")
            if p.name != "guides.rq"
        }
        self.assertEqual(set(queries), set(cases))
        for name, path in queries.items():
            query = path.read_text()
            with self.subTest(query=name):
                self.assertEqual(list(graph.query(query)), [])
            for mutation in cases[name]:
                with self.subTest(query=name, mutation=mutation):
                    invalid = Graph().parse(data=prefixes + mutation, format="ttl")
                    self.assertIn(V.a, {row[0] for row in invalid.query(query)})


if __name__ == "__main__":
    unittest.main(verbosity=2)
