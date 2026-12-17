# Human–Robot Collaboration in Construction

Public, machine-readable assets accompanying the manuscript:

> **A Data-Centric Perspective on Human–Robot Collaboration in Construction: Taxonomy, Landscape, and Infrastructure**

![The H/R/T/E taxonomy for characterizing CHRC data resources](images/taxonomy.png)

*The H/R/T/E taxonomy at the core of this work: it classifies the Human, Robot, Task, and Environment information a CHRC data resource should represent, together with nine data-instantiation properties.*

## Contents

| Directory | What it holds |
|-----------|---------------|
| `vocab/` | The CHRC vocabulary (`chrc.ttl`) and the JSON-LD `@context` (`context.jsonld`). |
| `schemas/` | `resource-profile.schema.json` (JSON Schema for the resource profile) and `episode-graph.shacl.ttl` (SHACL shapes for the collaborative-episode graph). |
| `examples/` | Worked examples for four published resources: resource profiles (JSON-LD), collaborative-episode graphs (RDF/Turtle), and an illustrative benchmark contract (`examples/rossini2026-concert/benchmark-contract.jsonld`). |
| `review/` | Systematic-review records: `codebook.md`, consensus coding table (`resources-coding.csv`), four independent pre-consensus coding tables (`independent-coding-coder1.csv`–`4.csv`), `screening-log.csv`, `excluded-studies.csv`, `intent-basis.csv`, `revision-changes.csv`, and reproducible analysis/plotting scripts in `review/analysis/`. |

## Namespace

- Vocabulary IRI prefix: `https://hzhengrd.github.io/CHRC/vocab/chrc#`
  - Example: `chrc:Human` = `https://hzhengrd.github.io/CHRC/vocab/chrc#Human`
- Example instance namespace: `https://hzhengrd.github.io/CHRC/examples/<resource>/`

## Status

These files are **initial machine-readable reference artifacts** accompanying the manuscript. They provide a concrete specification and reproducible review record rather than an implemented software system, and have not been empirically validated on independent multi-site datasets.

## License

Unless otherwise noted, the assets in this repository are released under the [Creative Commons Attribution 4.0 International (CC-BY-4.0)](https://creativecommons.org/licenses/by/4.0/) license. The persistent, citable version of this repository is the Zenodo record (DOI: [10.5281/zenodo.22125779](https://doi.org/10.5281/zenodo.22125779)).

## Citation

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22125779.svg)](https://doi.org/10.5281/zenodo.22125779)

Zheng, H., Li, X., Xue, J., Zhang, N., & Wei, Y. (2026). *Human–Robot Collaboration in Construction (CHRC): Vocabulary, Schemas, Worked Examples, and Systematic-Review Assets*. Zenodo. DOI: [10.5281/zenodo.22125779](https://doi.org/10.5281/zenodo.22125779).
