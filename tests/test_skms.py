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
from unicodedata import normalize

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
from rdflib.namespace import PROV

SKILLS = Path(__file__).resolve().parents[1] / "skills"
EX = Namespace("https://example.org/schema/")
V = Namespace("https://example.org/terms/")
G = Namespace("https://example.org/graph/")
XL = Namespace("http://www.w3.org/2008/05/skos-xl#")


def asset(stage, name):
    return SKILLS / f"skms-{stage}" / "assets" / name


def turtle(stage, name):
    return Graph().parse(asset(stage, name), format="turtle")


def source_record():
    return json.loads(asset("metadata", "document.json").read_text())


def examples():
    dataset = Dataset(default_union=False)
    dataset.parse(asset("graph", "sample.trig"), format="trig")
    return dataset


def active_concepts(registry, scheme):
    return {
        term
        for term in registry.subjects(SKOS.inScheme, scheme)
        if (term, RDF.type, SKOS.Concept) in registry
        and (term, OWL.deprecated, Literal(True)) not in registry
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
        cls.record = source_record()
        cls.doc = URIRef(cls.record["id"])
        cls.profile = json.loads(asset("metadata", "profile.json").read_text())
        Draft202012Validator.check_schema(cls.profile)
        cls.validator = Draft202012Validator(
            cls.profile, format_checker=FormatChecker()
        )

    def test_release_bindings(self):
        registry = turtle("vocabulary", "registry.ttl")
        shapes = turtle("metadata", "profile.ttl")
        for field, scheme, path in [
            ("subject", V.Subjects, EX.hasTopic),
            ("type", V.Kinds, DCTERMS.type),
            ("status", V.States, EX.status),
        ]:
            with self.subTest(field=field):
                allowed = active_concepts(registry, scheme)
                rule = self.profile["properties"][field]
                self.assertEqual(
                    {V[key] for key in rule.get("items", rule)["enum"]}, allowed
                )
                prop = shapes.value(predicate=SH.path, object=path)
                self.assertEqual(
                    set(shapes.items(shapes.value(prop, SH["in"]))), allowed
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
        self.assertLessEqual(set(facts), set(map_document(self.record)))
        closure = turtle("ontology", "schema.ttl") + facts
        inferred = {
            (self.doc, RDF.type, EX.Asset),
            (self.doc, DCTERMS.subject, V.C0011),
            (V.C0011, RDF.type, SKOS.Concept),
        }
        self.assertEqual(inferred.intersection(closure), set())
        DeductiveClosure(RDFS_Semantics).expand(closure)
        self.assertLessEqual(inferred, set(closure))
        self.assertNotIn((V.C0011, RDF.type, EX.Asset), closure)
        self.assertNotIn((self.doc, RDF.type, SKOS.Concept), closure)


class GraphTests(unittest.TestCase):
    def setUp(self):
        self.record = source_record()
        self.doc = URIRef(self.record["id"])
        self.facts = map_document(self.record)
        self.registry = turtle("vocabulary", "registry.ttl")
        self.schema = turtle("ontology", "schema.ttl")
        self.shapes = turtle("metadata", "profile.ttl")
        self.dataset = examples()
        self.instances = self.dataset.graph(G.instances)
        self.vocab = self.dataset.graph(G.vocab)

    def targets(self, data):
        target = self.shapes.value(EX.AssetShape, SH.targetClass)
        self.assertEqual(target, EX.Asset)
        return set(data.subjects(RDF.type / (RDFS.subClassOf * "*"), target))

    def validation_data(self):
        data = self.instances + self.vocab + self.registry + self.schema
        self.assertEqual(self.targets(data), {self.doc})
        return data

    def test_release_inputs(self):
        self.assertEqual(
            {g.identifier for g in self.dataset.graphs() if len(g)},
            {G.instances, G.vocab, G.provenance},
        )
        self.assertTrue(isomorphic(self.instances, self.facts))
        subjects = active_concepts(self.registry, V.Subjects)
        trusted = self.registry + turtle("taxonomy", "hierarchy.ttl")
        self.assertEqual(
            set(self.vocab),
            {
                (s, p, o)
                for s, p, o in trusted
                if s in subjects and p in (RDF.type, SKOS.inScheme, SKOS.broader)
            },
        )
        release = URIRef("https://example.org/releases/1")
        run = URIRef("https://example.org/runs/1")
        source = URIRef("https://example.org/sources/42")
        access = URIRef("https://example.org/access/public")
        ended = Literal("2026-05-01T01:00:00Z", datatype=XSD.dateTime)
        self.assertEqual(
            set(self.dataset.graph(G.provenance)),
            {
                (release, RDF.type, PROV.Entity),
                (release, DCTERMS.hasPart, G.instances),
                (release, DCTERMS.hasPart, G.vocab),
                (release, DCTERMS.accessRights, access),
                (release, PROV.wasDerivedFrom, source),
                (release, PROV.wasGeneratedBy, run),
                (run, RDF.type, PROV.Activity),
                (run, PROV.endedAtTime, ended),
            },
        )

    def test_target_coverage(self):
        data = self.validation_data()
        # A passing report can miss one record or the entire batch.
        extra = URIRef("https://example.org/doc/43")
        data.add((extra, DCTERMS.identifier, Literal(str(extra))))
        expected = {self.doc, extra}
        self.assertEqual(expected - self.targets(data), {extra})
        self.assertTrue(validate(data, shacl_graph=self.shapes)[0])
        data.remove((self.doc, DCTERMS.title, None))
        self.assertFalse(validate(data, shacl_graph=self.shapes)[0])
        data -= self.schema
        self.assertEqual(expected - self.targets(data), expected)
        self.assertTrue(validate(data, shacl_graph=self.shapes)[0])

    def test_targets_and_shapes(self):
        data = self.validation_data()
        title = self.instances.value(self.doc, DCTERMS.title)
        no_zone = Literal("2026-05-01T00:00:00", datatype=XSD.dateTime)
        missing = [
            (path, (), SH.MinCountConstraintComponent)
            for path in self.facts.predicates(self.doc)
            if path != RDF.type
        ]
        wrong_topic = [
            (EX.hasTopic, (topic,), SH.InConstraintComponent)
            for topic in (V.C9999, V.C0009, V.guide)
        ]
        two_titles = (title, Literal("Other", lang="en"))
        french = Literal("Title", lang="fr")
        blank = Literal("  ", lang="en")
        invalid = [
            (DCTERMS.title, two_titles, SH.MaxCountConstraintComponent),
            (DCTERMS.title, (french,), SH.LanguageInConstraintComponent),
            (DCTERMS.title, (Literal("Title"),), SH.DatatypeConstraintComponent),
            (DCTERMS.title, (blank,), SH.PatternConstraintComponent),
            (DCTERMS.modified, (Literal("yesterday"),), SH.DatatypeConstraintComponent),
            (DCTERMS.modified, (no_zone,), SH.PatternConstraintComponent),
            (EX.steward, (Literal("Team"),), SH.NodeKindConstraintComponent),
        ]
        for mode in ("none", "rdfs"):
            ok, _, message = validate(
                data, shacl_graph=self.shapes, inference=mode, meta_shacl=True
            )
            self.assertTrue(ok, message)
            for path, values, rule in missing + wrong_topic + invalid:
                with self.subTest(mode=mode, path=path, values=values):
                    bad = Graph() + data
                    bad.remove((self.doc, path, None))
                    for value in values:
                        bad.add((self.doc, path, value))
                    if V.C9999 in values:
                        bad.add((V.C9999, RDF.type, SKOS.Concept))
                        bad.add((V.C9999, SKOS.inScheme, V.Subjects))
                    ok, report, _ = validate(
                        bad, shacl_graph=self.shapes, inference=mode
                    )
                    self.assertFalse(ok)
                    results = {
                        r
                        for r in report.subjects(SH.resultPath, path)
                        if (r, SH.focusNode, self.doc) in report
                        and (r, SH.sourceConstraintComponent, rule) in report
                        and (r, SH.resultSeverity, SH.Violation) in report
                    }
                    self.assertEqual(len(results), 1)
                    if rule == SH.InConstraintComponent:
                        hint = "Choose an active subject ID from the approved release."
                        self.assertIn(
                            (results.pop(), SH.resultMessage, Literal(hint)), report
                        )

    def answers(self):
        query = asset("graph", "guides.rq").read_text()
        return [tuple(row) for row in self.dataset.query(query)]

    def test_query_and_graph_scope(self):
        title = Literal(self.record["title"], lang="en")
        expected = [(self.doc, title, V.C0011)]
        self.assertEqual(self.answers(), expected)
        provenance = self.dataset.graph(G.provenance)
        for graph, triple, wrong in [
            (self.instances, (self.doc, DCTERMS.type, V.guide), V.article),
            (self.instances, (self.doc, EX.status, V.active), V.draft),
            (self.vocab, (V.C0011, SKOS.inScheme, V.Subjects), V.Kinds),
            (self.vocab, (V.C0011, SKOS.broader, V.C0010), V.other),
        ]:
            with self.subTest(misplaced=triple):
                graph.set((*triple[:2], wrong))
                provenance.add(triple)
                self.assertEqual(self.answers(), [])
                provenance.remove(triple)
                graph.set(triple)

        self.vocab += self.registry
        self.vocab.set((V.C0010, SKOS.prefLabel, Literal("Renamed", lang="en")))
        self.assertEqual(self.answers(), expected)
        self.vocab.set((V.C0011, SKOS.broader, V.intermediate))
        self.vocab.add((V.intermediate, RDF.type, SKOS.Concept))
        self.vocab.add((V.intermediate, SKOS.inScheme, V.Subjects))
        self.vocab.add((V.intermediate, SKOS.broader, V.C0010))
        self.assertEqual(self.answers(), expected)
        self.instances.add((self.doc, EX.hasTopic, V.C0010))
        self.assertCountEqual(self.answers(), expected + [(self.doc, title, V.C0010)])

    def test_flat_scheme(self):
        # No hierarchy. An exact topic lookup succeeds and the other topic has no hits.
        self.vocab.remove((None, SKOS.broader, None))
        data = self.validation_data()
        self.assertTrue(validate(data, shacl_graph=self.shapes)[0])
        alias = Literal("Orchestration of containers", lang="en")
        self.assertEqual(set(data.subjects(SKOS.altLabel, alias)), {V.C0011})
        self.assertEqual(set(data.subjects(EX.hasTopic, V.C0011)), {self.doc})
        self.assertEqual(self.answers(), [])

    def test_replay_correction_and_rollback(self):
        self.instances += map_document(self.record)
        self.assertTrue(isomorphic(self.instances, self.facts))
        for title in ("Corrected title", self.record["title"]):
            self.instances.remove((self.doc, None, None))
            self.instances += map_document({**self.record, "title": title})
            self.assertTrue(
                validate(self.validation_data(), shacl_graph=self.shapes)[0]
            )
            self.assertEqual(
                self.answers(), [(self.doc, Literal(title, lang="en"), V.C0011)]
            )
        self.assertTrue(isomorphic(self.instances, self.facts))


class VocabularyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = turtle("vocabulary", "registry.ttl")
        cls.retired = set(cls.registry.subjects(OWL.deprecated, Literal(True)))
        cls.concepts = set(cls.registry.subjects(RDF.type, SKOS.Concept))
        cls.active = cls.concepts - cls.retired

    def test_registry(self):
        for name in ("s13.rq", "s14.rq"):
            query = asset("vocabulary", name).read_text()
            self.assertEqual(list(self.registry.query(query)), [])
        schemes = set(self.registry.subjects(RDF.type, SKOS.ConceptScheme))
        self.assertFalse(self.concepts & schemes)
        self.assertLessEqual(self.retired, self.concepts)
        self.assertEqual(
            set(self.registry.subjects(SKOS.inScheme, None)), self.concepts
        )
        self.assertLessEqual(set(self.registry.objects(None, SKOS.inScheme)), schemes)
        self.assertIn((V.C0009, DCTERMS.isReplacedBy, V.C0011), self.registry)
        for old, survivor in self.registry.subject_objects(DCTERMS.isReplacedBy):
            self.assertIn(old, self.retired)
            self.assertIn(survivor, self.active)
        for term in self.active:
            with self.subTest(term=term):
                self.assertIsInstance(term, URIRef)
                self.assertIsInstance(self.registry.value(term, DCTERMS.source), URIRef)
                definition = self.registry.value(term, SKOS.definition)
                self.assertIsInstance(definition, Literal)
                self.assertTrue(definition.strip())

    def test_preferred_labels(self):
        # English is required in this release. Cross-concept collisions are local policy.
        def keys(term, role):
            for label in self.registry.objects(term, role):
                self.assertIsInstance(label, Literal)
                self.assertTrue(label.strip())
                text = " ".join(label.split()).casefold()
                yield (label.language or "").lower(), normalize("NFC", text)

        for scheme in self.registry.subjects(RDF.type, SKOS.ConceptScheme):
            preferred, alternatives = set(), set()
            for term in active_concepts(self.registry, scheme):
                names = list(keys(term, SKOS.prefLabel))
                self.assertEqual([lang for lang, _ in names].count("en"), 1)
                self.assertFalse(preferred.intersection(names))
                preferred.update(names)
                alternatives.update(keys(term, SKOS.altLabel))
            self.assertFalse(preferred & alternatives)

    def test_hierarchy(self):
        hierarchy = turtle("taxonomy", "hierarchy.ttl")
        parents = SKOS.broader | ~SKOS.narrower
        for child, parent in hierarchy.subject_objects(parents):
            self.assertIn(child, self.active)
            self.assertIn(parent, self.active)
            self.assertIn((child, SKOS.broader, parent), hierarchy)
        for top, scheme in hierarchy.subject_objects(
            SKOS.topConceptOf | ~SKOS.hasTopConcept
        ):
            self.assertIn(top, active_concepts(self.registry, scheme))
            self.assertNotIn((top, parents, None), hierarchy)

    def test_labels_and_mappings(self):
        graph = self.registry + turtle("thesaurus", "labels.ttl")
        labels = set(graph.subjects(RDF.type, XL.Label))
        for role in ("prefLabel", "altLabel", "hiddenLabel"):
            for value in graph.objects(None, SKOS[role]):
                self.assertIsInstance(value, Literal)
            for concept, label in graph.subject_objects(XL[role]):
                self.assertIn(concept, self.active)
                labels.add(label)
                form = graph.value(label, XL.literalForm)
                self.assertIsInstance(form, Literal)
                self.assertIn((concept, SKOS[role], form), self.registry)
        for label in labels:
            self.assertNotIn(label, self.concepts)
            forms = list(graph.objects(label, XL.literalForm))
            self.assertEqual(len(forms), 1)
            self.assertIsInstance(forms[0], Literal)
        links = (
            SKOS.exactMatch
            | SKOS.closeMatch
            | SKOS.broadMatch
            | SKOS.narrowMatch
            | SKOS.relatedMatch
            | SKOS.related
        )
        for source, target in graph.subject_objects(links):
            self.assertIn(source, self.active)
            self.assertIn(target, self.active)

    def test_queries(self):
        graph = (
            self.registry
            + turtle("taxonomy", "hierarchy.ttl")
            + turtle("thesaurus", "labels.ttl")
        )
        for term in self.retired:
            graph.remove((term, None, None))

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
                ":a s:exactMatch :c . :c s:exactMatch :b . :b s:narrowMatch :a .",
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
            data=prefixes
            + ':x s:prefLabel "A"@en, "B"@fr . :y s:prefLabel "A"@en . '
            + ":p s:closeMatch :q ; s:broadMatch :r . :q s:closeMatch :r .",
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
