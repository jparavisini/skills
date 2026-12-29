# SKOS hierarchy patterns

Use [SKOS `4](https://www.w3.org/TR/skos-reference/#schemes) for scheme membership and [`8](https://www.w3.org/TR/skos-reference/#semantic-relations) for relationships. Record the edition of [ISO 25964-1](https://www.iso.org/standard/53657.html) used for editorial decisions.

## Test each edge

| Relation | Acceptance question | Counterexample |
|---|---|---|
| Generic | Is every instance of the narrower kind an instance of the broader kind? | Container orchestration is an operations process. It manages infrastructure, so infrastructure fails the kind test. |
| Partitive | Does the narrower part inherently belong to the whole in the stated scope? | A team can use a tool without owning it. |
| Instance | Does the named thing exemplify the broader kind? | A named park exemplifies the kind “park”. Its operator performs a different role. |

Use distinct subproperties or an edge register when the application needs these distinctions. Publish direct `skos:broader` links for clients that lack inference. Reserve `rdfs:subClassOf` for separately justified class inclusion. Decide which edges may expand a search before using transitive paths.

[Hierarchy example](../assets/hierarchy.ttl) adds placement to a registry under `https://example.org/terms/`. Merge the triples with the matching registry before validation. `C0010` and `C0011` represent operations process and container orchestration. The other schemes are flat. Keep retired records for historical lookup but exclude them from the active navigation graph.

## Validation queries

Run each query against the active scheme data. Each result identifies a violation. Supply explicit concept and scheme types. Normalize custom relationships to SKOS before querying.

- [Membership](../assets/missing-scheme.rq) finds concepts with no declared scheme.
- [Edge scope](../assets/cross-scheme.rq) enforces the local policy that every parent shares every scheme of its child. For shared concepts with scheme-specific parents, validate separate graph projections instead.
- [Root reachability](../assets/orphans.rq) checks each membership. A path through another scheme also needs the edge check.
- [Cycles](../assets/cycles.rq) includes inverse edges. Acyclicity is an application rule.
- [Parent count](../assets/parents.rq) applies only to strict single-parent navigation.
- [S14](../assets/s14.rq) groups preferred labels by resource and language, including SKOS-XL paths. Apply the registry's required-language and local collision checks separately.

After ruling out cycles, compute depth as one plus the maximum parent depth. Test a second parent that makes only one path too deep. Check that top concepts are members of their scheme, have no parent in the active projection and are declared in both directions when consumers need explicit inverses.
