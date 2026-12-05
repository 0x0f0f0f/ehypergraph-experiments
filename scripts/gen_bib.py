#!/usr/bin/env python3
"""Regenerate references/references.bib (the bibliography step).

    python3 scripts/gen_bib.py           # rewrite references/references.bib
    python3 scripts/gen_bib.py --check   # exit 1 if the committed file is stale

Inputs (no network access; output is deterministic):

* ``references/INDEX.md`` -- one catalog line per reference:
  ``- **[key]** Authors (year), *Title* — `papers/<slug>/` ... [arXiv:ID] · doi:DOI ... URL``.
  Supplies the key, title, year, arXiv id, DOI and URL. Its author text is display
  only (surnames, possibly "et al.").
* ``references/papers/<slug>/metadata.atom`` -- the arXiv API record, the source of
  the full author list for arXiv papers.
* ``BIB`` below -- verified publication metadata keyed by citation key (entry type,
  venue, volume/pages, DOI, and the full author list for works without an arXiv
  record). Every value was checked against arXiv, Crossref, DataCite or the
  publisher's page.
* ``MANUAL`` below -- cited works that have no notes in ``references/`` and hence
  no INDEX line.

The script fails loudly instead of guessing: a work without a full author list,
a key/eprint/DOI defined twice, an INDEX DOI that disagrees with ``BIB``, a first
author that does not match the INDEX display, or an entry with no link (DOI,
eprint or URL) aborts generation.
"""
from __future__ import annotations

import pathlib
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
REFS = ROOT / "references"
INDEX = REFS / "INDEX.md"
OUT = REFS / "references.bib"
ATOM = {"a": "http://www.w3.org/2005/Atom"}

PACMPL = "Proceedings of the ACM on Programming Languages"
EPTCS = "Electronic Proceedings in Theoretical Computer Science"
LMCS = "Logical Methods in Computer Science"
MSCS = "Mathematical Structures in Computer Science"
EGRAPHS26 = "Extended abstract, EGRAPHS 2026 workshop (co-located with PLDI 2026)"

# --- Verified publication metadata for INDEX entries --------------------------
# "author" lists use "First Last" display names; NAME_FORMS below fixes the
# BibTeX form of compound surnames.
BIB: dict[str, dict] = {
    # Repositories (@software; year = year of the commit pinned in repos.toml).
    "chyp": {"type": "software", "author": ["Aleks Kissinger"], "year": "2024"},
    "discopy": {"type": "software", "author": ["{DisCoPy contributors}"], "year": "2026"},
    "pyzx": {"type": "software", "author": ["Aleks Kissinger", "John van de Wetering"], "year": "2026"},
    "yarrow-diagrams": {"type": "software", "author": ["Paul Wilson"], "year": "2023"},
    "egg": {"type": "software", "author": ["{egg contributors}"], "year": "2026"},
    "egglog": {"type": "software", "author": ["{egglog contributors}"], "year": "2026"},
    "polars": {"type": "software", "author": ["Ritchie Vink", "{Polars contributors}"], "year": "2026"},
    "foresight": {"type": "software", "author": ["Jonathan Van der Cruysse"], "year": "2026"},
    "mathlib4": {"type": "software", "author": ["{The mathlib Community}"], "year": "2026"},
    "cslib": {"type": "software", "author": ["{CSLib contributors}"], "year": "2026"},
    "leaninteract": {"type": "software", "author": ["Auguste Poiroux", "Viktor Kuncak", "Antoine Bosselut"], "year": "2025"},
    "hadzihasanovic-rewalt": {"type": "software", "author": ["Amar Hadzihasanovic"], "year": "2022"},
    "hadzihasanovic-alifib": {
        "type": "software", "author": ["Amar Hadzihasanovic", "Alex Kavvos"], "year": "2026",
        "note": "With contributions from Wessel de Weijer",
    },
    "llvmlite": {"type": "software", "author": ["{Numba contributors}"], "year": "2026", "version": "0.47.0"},
    "quasar": {
        "type": "software", "author": ["Ganxiang Yang", "Paige Raun", "Runzhou Tao", "Ronghui Gu"], "year": "2026",
        "title": "Equality Saturation for Quantum Circuit Optimization (Artifact)", "doi": "10.5281/zenodo.19035846",
    },
    # Papers.
    "defelice-2020-discopy": {"type": "article", "journal": EPTCS, "volume": "333", "pages": "183--197", "year": "2021",
                              "note": "Applied Category Theory (ACT 2020)"},
    "selinger-2011-string-diagrams-survey": {
        "type": "incollection", "booktitle": "New Structures for Physics", "series": "Lecture Notes in Physics",
        "volume": "813", "pages": "289--355", "publisher": "Springer", "doi": "10.1007/978-3-642-12821-9_4"},
    "hass-1999-knot-link-complexity": {"type": "article", "journal": "Journal of the ACM", "volume": "46", "number": "2",
                                       "pages": "185--211", "doi": "10.1145/301970.301971"},
    "delpeuch-2022-normalization-planar": {"type": "article", "journal": LMCS, "volume": "18", "number": "1",
                                           "doi": "10.46298/lmcs-18(1:10)2022"},
    "delpeuch-2022-braided-word-problem": {"type": "article", "journal": EPTCS, "volume": "372", "pages": "72--87",
                                           "year": "2022", "doi": "10.4204/EPTCS.372.6",
                                           "note": "Applied Category Theory (ACT 2021)"},
    "muroya-ghica-2019-dynamic-goi-machine-full": {"type": "article", "journal": LMCS, "volume": "15", "number": "4"},
    "zeilberger-2015-linear-lambda-trivalent-maps": {"type": "article", "journal": "Journal of Functional Programming",
                                                     "volume": "26", "pages": "e21", "year": "2016"},
    "bonchi-2022-string-diagrams-i": {"type": "article", "journal": "Journal of the ACM", "volume": "69", "number": "2",
                                      "pages": "1--58", "doi": "10.1145/3502719"},
    "bonchi-2022-string-diagrams-ii": {"type": "article", "journal": MSCS, "volume": "32", "number": "4",
                                       "pages": "511--541", "doi": "10.1017/S0960129522000317"},
    "bonchi-2022-string-diagrams-iii": {"type": "article", "journal": MSCS, "volume": "32", "number": "7",
                                        "pages": "829--869", "doi": "10.1017/S0960129522000123"},
    "cicala-2020-rewriting-structured-cospans": {"type": "article", "journal": MSCS, "volume": "36", "pages": "e28",
                                                 "year": "2026"},
    "cicala-2019-thesis-rewriting-cospans": {"type": "phdthesis", "school": "University of California, Riverside"},
    "ghica-2026-rewriting-traced-comonoid": {"type": "article", "author": ["Dan R. Ghica", "George Kaye"],
                                             "journal": LMCS, "volume": "22", "number": "1"},
    "mimram-2014-3d-rewriting": {"type": "article", "journal": LMCS, "volume": "10", "number": "2",
                                 "doi": "10.2168/LMCS-10(2:1)2014"},
    "guiraud-2023-polygraphs-book": {"type": "book", "publisher": "Cambridge University Press", "year": "2025"},
    "matsui-2025-critical-pair-enum": {"type": "article", "journal": EPTCS, "volume": "442", "pages": "91--105",
                                       "year": "2026"},
    "bonchi-2024-diagrammatic-fol": {
        "type": "inproceedings", "pages": "1--15", "doi": "10.1145/3661814.3662078",
        "booktitle": "Proceedings of the 39th Annual ACM/IEEE Symposium on Logic in Computer Science (LICS 2024)"},
    "bonchi-2016-lawvere-composed-props": {
        "type": "inproceedings", "author": ["Filippo Bonchi", "Paweł Sobociński", "Fabio Zanasi"],
        "booktitle": "Coalgebraic Methods in Computer Science (CMCS 2016)", "series": "Lecture Notes in Computer Science",
        "volume": "9608", "pages": "11--32", "publisher": "Springer"},
    "lack-2004-composing-props": {"type": "article", "author": ["Stephen Lack"],
                                  "journal": "Theory and Applications of Categories", "volume": "13", "number": "9",
                                  "pages": "147--163"},
    "fiore-mahmoud-2010-second-order-algebraic-theories": {
        "type": "inproceedings", "booktitle": "Mathematical Foundations of Computer Science (MFCS 2010)",
        "series": "Lecture Notes in Computer Science", "volume": "6281", "pages": "368--380", "publisher": "Springer"},
    "tiurin-2025-e-graphs-bindings": {"type": "misc", "title": "Categorical E-Graphs for Lambda Calculi",
                                      "note": "arXiv v1 titled ``E-Graphs With Bindings''"},
    "zhang-2025-destructive-egraph-rewrites": {"type": "misc", "author": ["Paul Zhang", "Yisu Remy Wang"],
                                               "howpublished": "Extended abstract, EGRAPHS 2025 workshop"},
    "willsey-2021-egg": {"type": "article", "journal": PACMPL, "volume": "5", "number": "POPL", "pages": "1--29"},
    "zhang-2023-egglog": {"type": "article", "journal": PACMPL, "volume": "7", "number": "PLDI", "pages": "468--492"},
    "vandercruysse-2026-parallel-customizable-eqsat": {
        "type": "inproceedings",
        "author": ["Jonathan Van der Cruysse", "Abd-El-Aziz Zayed", "Mai Jacob Peng", "Christophe Dubach"],
        "booktitle": "Proceedings of the 35th ACM SIGPLAN International Conference on Compiler Construction (CC 2026)",
        "pages": "94--105"},
    "arbore-cheung-willsey-2025-optimism-eqsat": {"type": "article", "journal": PACMPL, "volume": "10",
                                                  "number": "PLDI", "pages": "1383--1406", "year": "2026"},
    "bai-2019-deep-equilibrium-models": {"type": "inproceedings",
                                         "booktitle": "Advances in Neural Information Processing Systems 32 (NeurIPS 2019)"},
    "zhang-2022-relational-e-matching": {"type": "article", "journal": PACMPL, "volume": "6", "number": "POPL",
                                         "pages": "1--22"},
    "zucker-2025-omelets-onions": {"type": "misc", "note": "EGRAPHS 2025 workshop"},
    "soi-2025-incremental-equality-saturation": {
        "type": "misc", "author": ["Rupanshu Soi", "Benjamin Driscoll", "Ke Wang", "Alex Aiken"],
        "howpublished": "Extended abstract, EGRAPHS 2025 workshop (co-located with PLDI 2025)"},
    "rosin-2026-ac-equality-saturation": {"type": "misc", "author": ["Tarik Rosin", "Marcel Ullrich", "Sebastian Hack"],
                                          "howpublished": EGRAPHS26},
    "delmas-2026-semi-persistent-egraph": {"type": "misc", "author": ["Remi Delmas"], "howpublished": EGRAPHS26},
    "brookie-2026-egraphs-modulo-theories": {"type": "misc", "author": ["Sofia Brookie"],
                                             "howpublished": "Talk abstract, EGRAPHS 2026 workshop (co-located with PLDI 2026)"},
    "shah-2026-relational-ematching-smt": {"type": "misc",
                                           "author": ["Amar Shah", "Marijn Heule", "Bryan Parno", "Max Willsey"],
                                           "howpublished": EGRAPHS26},
    "coward-2026-rewriting-to-fixpoints": {"type": "misc",
                                           "author": ["Samuel Coward", "Cheng Zhang", "Philip Zucker", "Alexandra Silva"],
                                           "howpublished": EGRAPHS26},
    "yang-2026-asp-egg-extraction": {"type": "misc", "note": "EGRAPHS 2026 workshop"},
    "hong-2026-scheduling-modulo-equality": {"type": "misc", "author": ["Qiantan Hong", "Rupanshu Soi", "Alex Aiken"],
                                             "howpublished": EGRAPHS26},
    "schifferer-2026-augmenting-knuth-bendix": {"type": "misc",
                                                "author": ["Michael Schifferer", "Marcel Ullrich", "Sebastian Hack"],
                                                "howpublished": EGRAPHS26},
    "hong-2026-rewrite-showdown": {"type": "misc", "note": "EGRAPHS 2026 workshop"},
    "pardeshi-2026-ceres": {
        "type": "misc", "howpublished": EGRAPHS26,
        "author": ["Akash Pardeshi", "Devansh Jain", "Saatvik Lochan", "Mihir Tandon", "Marco Frigo",
                   "Chamika Sudusinghe", "Damitha Lenadora", "Charith Mendis"]},
    "ishii-2026-optimizing-optimizations": {"type": "misc", "note": "EGRAPHS 2026 workshop"},
    "gupta-2026-e-stitch": {"type": "misc", "author": ["Kavi Gupta", "Maddy Bowers", "Armando Solar-Lezama"],
                            "howpublished": EGRAPHS26},
    "thune-2026-predicate-egraphs": {
        "type": "misc", "howpublished": EGRAPHS26,
        "author": ["Anders Ågren Thuné", "Johannes Borgström", "Lars-Henrik Eriksson", "John Högberg",
                   "Tjark Weber", "Tobias Wrigstad"]},
    "qian-2026-poseidon": {
        "type": "misc", "howpublished": EGRAPHS26,
        "author": ["Siyuan Brant Qian", "Vimarsh Sathia", "Ivan Ivanov", "Jan Hueckelheim", "Paul Hovland",
                   "William S. Moses"]},
    "flatt-2022-small-proofs-congruence": {"type": "misc", "note": "Formal Methods in Computer-Aided Design (FMCAD 2022)"},
    "zakhour-2026-proof-primitives": {
        "type": "misc", "howpublished": "Preprint, University of St. Gallen",
        "author": ["George Zakhour", "Jahrim Gabriele Cesario", "Pascal Weisenburger", "Guido Salvaneschi"]},
    "rossel-2026-pen-paper-eqsat-lean": {
        "type": "article", "journal": PACMPL, "volume": "10", "number": "POPL", "pages": "718--747",
        "author": ["Marcus Rossel", "Rudi Schneider", "Thomas Koehler", "Michel Steuwer", "Andrés Goens"],
        "title": "Towards Pen-and-Paper-Style Equational Reasoning in Interactive Theorem Provers by Equality Saturation"},
    "yang-2026-quasar-eqsat-quantum": {
        "type": "article", "journal": PACMPL, "volume": "10", "number": "PLDI", "pages": "174--199",
        "author": ["Ganxiang Yang", "Paige Raun", "Runzhou Tao", "Ronghui Gu"],
        "title": "Equality Saturation for Quantum Circuit Optimization"},
    "pavlovic-2013-monoidal-computer-i": {"type": "article", "journal": "Information and Computation", "volume": "226",
                                          "pages": "94--116", "doi": "10.1016/j.ic.2013.03.007"},
    "lawvere-1969-diagonal-ccc": {
        "type": "incollection", "author": ["F. William Lawvere"],
        "booktitle": "Category Theory, Homology Theory and their Applications II",
        "series": "Lecture Notes in Mathematics", "volume": "92", "pages": "134--145", "publisher": "Springer",
        "note": "Reprinted with author commentary in Reprints in Theory and Applications of Categories 15 (2006)"},
    "yanofsky-2003-universal-self-reference": {"type": "article", "journal": "Bulletin of Symbolic Logic", "volume": "9",
                                               "number": "3", "pages": "362--386", "doi": "10.2178/bsl/1058448677"},
    "cockett-hofstra-2008-turing-categories": {"type": "article", "author": ["J. Robin B. Cockett", "Pieter J. W. Hofstra"],
                                               "journal": "Annals of Pure and Applied Logic", "volume": "156",
                                               "number": "2--3", "pages": "183--209"},
    "hofstra-scott-2020-categorical-recursion": {
        "type": "incollection", "booktitle": "Joachim Lambek: The Interplay of Mathematics, Logic, and Linguistics",
        "series": "Outstanding Contributions to Logic", "pages": "219--269", "publisher": "Springer",
        "year": "2021", "doi": "10.1007/978-3-030-66545-6_7"},
    "fscd-2025-coherent-tietze-polygraphs-hott": {
        "type": "inproceedings", "author": ["Samuel Mimram", "Émile Oleon"],
        "booktitle": "10th International Conference on Formal Structures for Computation and Deduction (FSCD 2025)",
        "series": "Leibniz International Proceedings in Informatics (LIPIcs)", "volume": "337", "pages": "30:1--30:17"},
    "rewriting-coherence-hott-2023": {"type": "article", "journal": MSCS, "volume": "32", "number": "7",
                                      "pages": "982--1014", "doi": "10.1017/S0960129523000026"},
    "riehl-shulman-2017-synthetic-infinity-cats": {"type": "article", "journal": "Higher Structures", "volume": "1",
                                                   "number": "1", "pages": "147--224"},
    "dean-finster-2024-computads-inductive-type": {"type": "article", "journal": "Advances in Mathematics",
                                                   "volume": "450", "pages": "109739", "doi": "10.1016/j.aim.2024.109739"},
    "nlab-grothendieck-fibration": {"type": "misc", "author": ["{nLab authors}"], "year": "2026",
                                    "note": "Wiki page; revision retrieved 2026-06-05"},
    "nlab-categorical-semantics-dtt": {"type": "misc", "author": ["{nLab authors}"], "year": "2026",
                                       "note": "Wiki page; revision retrieved 2026-06-05"},
    "jacobs-1999-categorical-logic-type-theory": {
        "type": "book", "author": ["Bart Jacobs"], "publisher": "Elsevier",
        "series": "Studies in Logic and the Foundations of Mathematics", "volume": "141", "isbn": "0-444-50170-3"},
    "streicher-fibered-categories-benabou": {"type": "misc", "author": ["Thomas Streicher"],
                                             "howpublished": "Lecture notes, TU Darmstadt",
                                             "url": "https://www2.mathematik.tu-darmstadt.de/~streicher/FIBR/FiBo.pdf"},
    "hadzihasanovic-2022-data-structures-diagram-rewriting": {"type": "article", "journal": EPTCS, "volume": "380",
                                                              "pages": "111--127", "year": "2023",
                                                              "doi": "10.4204/EPTCS.380.7",
                                                              "note": "Applied Category Theory (ACT 2022)"},
    "laretto-loregian-veltri-2026-di-is-for-directed": {"type": "article", "journal": PACMPL, "volume": "10",
                                                        "number": "POPL", "pages": "1759--1789"},
    "altenkirch-neumann-2024-synthetic-1-cats-dtt": {
        "type": "inproceedings", "author": ["Jacob Neumann", "Thorsten Altenkirch"],
        "booktitle": "Types for Proofs and Programs (TYPES 2024)",
        "series": "Leibniz International Proceedings in Informatics (LIPIcs)", "volume": "336", "pages": "7:1--7:23",
        "year": "2025"},
    "bar-kissinger-vicary-2018-globular": {"type": "article", "journal": LMCS, "volume": "14", "number": "1"},
    "heidemann-reutter-vicary-2022-zigzag-normalisation": {
        "type": "inproceedings", "pages": "1--13",
        "booktitle": "Proceedings of the 37th Annual ACM/IEEE Symposium on Logic in Computer Science (LICS 2022)"},
    "baez-2009-rosetta-stone": {
        "type": "incollection", "booktitle": "New Structures for Physics", "series": "Lecture Notes in Physics",
        "volume": "813", "pages": "95--172", "publisher": "Springer", "year": "2011",
        "doi": "10.1007/978-3-642-12821-9_2"},
    "lafont-1997-interaction-combinators": {"type": "article", "author": ["Yves Lafont"],
                                            "journal": "Information and Computation", "volume": "137", "number": "1",
                                            "pages": "69--101"},
    "flatt-2022-egraph-intersection": {"type": "misc", "author": ["Oliver Flatt"], "howpublished": "Blog post"},
}

# --- Cited works with no notes in references/ ----------------------------------
MANUAL: list[dict] = [
    {"key": "toumi-2022-phd-discopy-qnlp", "type": "phdthesis", "author": ["Alexis Toumi"],
     "title": "Category Theory for Quantum Natural Language Processing", "year": "2022",
     "school": "University of Oxford", "eprint": "2212.06615"},
    {"key": "cheli-2021-metatheory-jl", "type": "article", "author": ["Alessandro Cheli"],
     "title": "Metatheory.jl: Fast and Elegant Algebraic Computation in Julia with Extensible Equality Saturation",
     "journal": "Journal of Open Source Software", "volume": "6", "number": "59", "pages": "3078", "year": "2021",
     "doi": "10.21105/joss.03078", "eprint": "2102.07888"},
    {"key": "gowda-2021-symbolics-jl", "type": "article",
     "author": ["Shashi Gowda", "Yingbo Ma", "Alessandro Cheli", "Maja Gwóźdź", "Viral B. Shah", "Alan Edelman",
                "Christopher Rackauckas"],
     "title": "High-performance symbolic-numerics via multiple dispatch", "journal": "ACM Communications in Computer Algebra",
     "volume": "55", "number": "3", "pages": "92--96", "year": "2021", "doi": "10.1145/3511528.3511535",
     "eprint": "2105.03949"},
    {"key": "toumi-2022-discopy-quantum-cs", "type": "misc", "author": ["Alexis Toumi", "Giovanni de Felice", "Richie Yeung"],
     "title": "DisCoPy for the quantum computer scientist", "year": "2022", "eprint": "2205.05190"},
    {"key": "toumi-2024-higher-order-discocat", "type": "article", "author": ["Alexis Toumi", "Giovanni de Felice"],
     "title": "Higher-Order DisCoCat (Peirce-Lambek-Montague semantics)", "journal": EPTCS, "volume": "429",
     "pages": "130--145", "year": "2025", "doi": "10.4204/EPTCS.429.7", "eprint": "2311.17813",
     "note": "Applied Category Theory (ACT 2024)"},
    {"key": "ahn-2026-gram-recursive", "type": "misc",
     "author": ["Junyeob Baek", "Mingyu Jo", "Minsu Kim", "Mengye Ren", "Yoshua Bengio", "Sungjin Ahn"],
     "title": "Generative Recursive Reasoning", "year": "2026", "eprint": "2605.19376"},
    {"key": "davis-2026-lattice-deduction-transformers", "type": "misc",
     "author": ["Liam Davis", "Leopold Haller", "Alberto Alfarano", "Mark Santolucito"],
     "title": "Lattice Deduction Transformers", "year": "2026", "eprint": "2605.08605"},
    {"key": "gavranovic-2024-categorical-deep-learning", "type": "inproceedings",
     "author": ["Bruno Gavranović", "Paul Lessard", "Andrew Dudzik", "Tamara von Glehn", "João G. M. Araújo",
                "Petar Veličković"],
     "title": "Position: Categorical Deep Learning is an Algebraic Theory of All Architectures",
     "booktitle": "Proceedings of the 41st International Conference on Machine Learning (ICML 2024)",
     "series": "Proceedings of Machine Learning Research", "volume": "235", "year": "2024", "eprint": "2402.15332"},
    {"key": "yang-2021-tensat", "type": "inproceedings",
     "author": ["Yichen Yang", "Phitchaya Mangpo Phothilimthana", "Yisu Remy Wang", "Max Willsey", "Sudip Roy",
                "Jacques Pienaar"],
     "title": "Equality Saturation for Tensor Graph Superoptimization",
     "booktitle": "Proceedings of Machine Learning and Systems 3 (MLSys 2021)", "year": "2021", "eprint": "2101.01332"},
    {"key": "panchekha-2015-herbie", "type": "inproceedings",
     "author": ["Pavel Panchekha", "Alex Sanchez-Stern", "James R. Wilcox", "Zachary Tatlock"],
     "title": "Automatically Improving Accuracy for Floating Point Expressions",
     "booktitle": "Proceedings of the 36th ACM SIGPLAN Conference on Programming Language Design and Implementation (PLDI 2015)",
     "pages": "1--11", "year": "2015", "doi": "10.1145/2737924.2737959"},
    {"key": "vanhattum-2021-diospyros", "type": "inproceedings",
     "author": ["Alexa VanHattum", "Rachit Nigam", "Vincent T. Lee", "James Bornholt", "Adrian Sampson"],
     "title": "Vectorization for Digital Signal Processors via Equality Saturation",
     "booktitle": "Proceedings of the 26th ACM International Conference on Architectural Support for Programming Languages and Operating Systems (ASPLOS 2021)",
     "pages": "874--886", "year": "2021", "doi": "10.1145/3445814.3446707"},
    {"key": "nandi-2021-rewrite-rules", "type": "article",
     "author": ["Chandrakana Nandi", "Max Willsey", "Amy Zhu", "Yisu Remy Wang", "Brett Saiki", "Adam Anderson",
                "Adriana Schulz", "Dan Grossman", "Zachary Tatlock"],
     "title": "Rewrite Rule Inference Using Equality Saturation", "journal": PACMPL, "volume": "5", "number": "OOPSLA",
     "pages": "1--28", "year": "2021", "doi": "10.1145/3485496"},
    {"key": "koehler-2021-equality-saturation-graph-rewriting", "type": "misc",
     "author": ["Thomas Koehler", "Phil Trinder", "Michel Steuwer"],
     "title": "Sketch-Guided Equality Saturation: Scaling Equality Saturation to Complex Optimizations of Functional Programs",
     "year": "2021", "eprint": "2111.13040"},
    {"key": "steuwer-2025-slotted-egraphs", "type": "article",
     "author": ["Rudi Schneider", "Marcus Rossel", "Amir Shaikhha", "Andrés Goens", "Thomas Koehler", "Michel Steuwer"],
     "title": "Slotted E-Graphs: First-Class Support for (Bound) Variables in E-Graphs", "journal": PACMPL,
     "volume": "9", "number": "PLDI", "pages": "1888--1910", "year": "2025", "doi": "10.1145/3729326"},
    {"key": "cai-smoothe-asplos-2025", "type": "inproceedings",
     "author": ["Yaohui Cai", "Kaixin Yang", "Chenhui Deng", "Cunxi Yu", "Zhiru Zhang"],
     "title": "SmoothE: Differentiable E-Graph Extraction",
     "booktitle": "Proceedings of the 30th ACM International Conference on Architectural Support for Programming Languages and Operating Systems, Volume 1 (ASPLOS 2025)",
     "pages": "1020--1034", "year": "2025", "doi": "10.1145/3669940.3707262"},
    {"key": "wang-2023-free-join", "type": "article", "author": ["Yisu Remy Wang", "Max Willsey", "Dan Suciu"],
     "title": "Free Join: Unifying Worst-Case Optimal and Traditional Joins",
     "journal": "Proceedings of the ACM on Management of Data", "volume": "1", "number": "2", "pages": "1--23",
     "year": "2023", "doi": "10.1145/3589295", "eprint": "2301.10841", "note": "SIGMOD 2023"},
    {"key": "shaikhha-2025-unified-architecture", "type": "misc",
     "author": ["Amirali Kaboli", "Alex Mascolo", "Amir Shaikhha"],
     "title": "A Unified Architecture for Efficient Binary and Worst-Case Optimal Join Processing",
     "year": "2025", "eprint": "2505.19918"},
    {"key": "freitag-2020-wcoj-umbra", "type": "article",
     "author": ["Michael Freitag", "Maximilian Bandle", "Tobias Schmidt", "Alfons Kemper", "Thomas Neumann"],
     "title": "Adopting Worst-Case Optimal Joins in Relational Database Systems",
     "journal": "Proceedings of the VLDB Endowment", "volume": "13", "number": "12", "pages": "1891--1904",
     "year": "2020", "doi": "10.14778/3407790.3407797"},
    {"key": "fong-spivak", "type": "misc", "author": ["Brendan Fong", "David I. Spivak"],
     "title": "Supplying bells and whistles in symmetric monoidal categories",
     "year": "2019", "eprint": "1908.02633"},
    {"key": "ren-2024-mqo-subgraph-iso", "type": "article", "author": ["Xuguang Ren", "Junhu Wang"],
     "title": "Multi-Query Optimization for Subgraph Isomorphism Search",
     "journal": "Proceedings of the VLDB Endowment", "volume": "10", "number": "3", "pages": "121--132",
     "year": "2016", "doi": "10.14778/3021924.3021929"},
    {"key": "jungmair-2022-lingodb", "type": "article", "author": ["Michael Jungmair", "André Kohn", "Jana Giceva"],
     "title": "Designing an Open Framework for Query Optimization and Compilation",
     "journal": "Proceedings of the VLDB Endowment", "volume": "15", "number": "11", "pages": "2389--2401",
     "year": "2022", "doi": "10.14778/3551793.3551801"},
    {"key": "funke-2021-flying-start", "type": "article", "author": ["Henning Funke", "Jens Teubner"],
     "title": "Low-Latency Compilation of SQL Queries to Machine Code",
     "journal": "Proceedings of the VLDB Endowment", "volume": "14", "number": "12", "pages": "2691--2694",
     "year": "2021", "doi": "10.14778/3476311.3476321"},
    {"key": "lesbre-2025", "type": "article",
     "author": ["Dorian Lesbre", "Matthieu Lemerre", "Hichem Rami Ait-El-Hara", "François Bobot"],
     "title": "Relational Abstractions Based on Labeled Union-Find", "journal": PACMPL, "volume": "9",
     "number": "PLDI", "pages": "1194--1219", "year": "2025", "doi": "10.1145/3729298"},
    {"key": "carboni-walters-1987", "type": "article", "author": ["Aurelio Carboni", "Robert F. C. Walters"],
     "title": "Cartesian Bicategories I", "journal": "Journal of Pure and Applied Algebra", "volume": "49",
     "number": "1--2", "pages": "11--32", "year": "1987", "doi": "10.1016/0022-4049(87)90121-6"},
    {"key": "bonchi-2017-interacting-hopf", "type": "article",
     "author": ["Filippo Bonchi", "Paweł Sobociński", "Fabio Zanasi"], "title": "Interacting Hopf Algebras",
     "journal": "Journal of Pure and Applied Algebra", "volume": "221", "number": "1", "pages": "144--184",
     "year": "2017", "doi": "10.1016/j.jpaa.2016.06.002"},
    {"key": "coecke-duncan-2011", "type": "article", "author": ["Bob Coecke", "Ross Duncan"],
     "title": "Interacting Quantum Observables: Categorical Algebra and Diagrammatics",
     "journal": "New Journal of Physics", "volume": "13", "number": "4", "pages": "043016", "year": "2011",
     "doi": "10.1088/1367-2630/13/4/043016", "eprint": "0906.4725"},
    {"key": "backens-2014", "type": "article", "author": ["Miriam Backens"],
     "title": "The ZX-calculus is complete for stabilizer quantum mechanics", "journal": "New Journal of Physics",
     "volume": "16", "number": "9", "pages": "093021", "year": "2014", "doi": "10.1088/1367-2630/16/9/093021",
     "eprint": "1307.7025"},
    {"key": "fox-1976", "type": "article", "author": ["Thomas Fox"], "title": "Coalgebras and Cartesian Categories",
     "journal": "Communications in Algebra", "volume": "4", "number": "7", "pages": "665--667", "year": "1976",
     "doi": "10.1080/00927877608822127"},
    {"key": "cho-jacobs-2019", "type": "article", "author": ["Kenta Cho", "Bart Jacobs"],
     "title": "Disintegration and Bayesian Inversion via String Diagrams", "journal": MSCS, "volume": "29",
     "number": "7", "pages": "938--971", "year": "2019", "doi": "10.1017/S0960129518000488", "eprint": "1709.00322"},
    {"key": "fritz-2020", "type": "article", "author": ["Tobias Fritz"],
     "title": "A synthetic approach to Markov kernels, conditional independence and theorems on sufficient statistics",
     "journal": "Advances in Mathematics", "volume": "370", "pages": "107239", "year": "2020",
     "doi": "10.1016/j.aim.2020.107239", "eprint": "1908.07021"},
    {"key": "joyal-street-verity-1996", "type": "article", "author": ["André Joyal", "Ross Street", "Dominic Verity"],
     "title": "Traced Monoidal Categories",
     "journal": "Mathematical Proceedings of the Cambridge Philosophical Society", "volume": "119", "number": "3",
     "pages": "447--468", "year": "1996", "doi": "10.1017/S0305004100074338"},
]

# BibTeX "Last, First" forms for names whose surname BibTeX would otherwise split wrongly.
NAME_FORMS = {
    "Jonathan Van der Cruysse": "Van der Cruysse, Jonathan",
    "Bjorn De Sutter": "De Sutter, Bjorn",
    "Alessandro Di Giorgio": "Di Giorgio, Alessandro",
    "Cláudio Belo Lourenço": "Belo Lourenço, Cláudio",
    "Claudio Sacerdoti Coen": "Sacerdoti Coen, Claudio",
    "Fernando Rafael Chu Rivera": "Chu Rivera, Fernando Rafael",
    "Bernardo Cuenca Grau": "Cuenca Grau, Bernardo",
    "Cédric Ho Thanh": "Ho Thanh, Cédric",
    "Anders Ågren Thuné": "Ågren Thuné, Anders",
}
# Upstream arXiv metadata typos, corrected to the published spelling.
NAME_FIXES = {"Phitchaya Mangpo Phothilimtha": "Phitchaya Mangpo Phothilimthana"}

FIELD_ORDER = ("author", "title", "booktitle", "journal", "series", "volume", "number", "pages", "publisher",
               "school", "howpublished", "version", "year", "isbn", "doi", "eprint", "archiveprefix", "url", "note")
TYPES = {"article", "inproceedings", "incollection", "book", "phdthesis", "misc", "software"}


def fail(msg: str) -> None:
    sys.exit(f"gen_bib: {msg}")


def fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).casefold()


def clean_doi(raw: str) -> str:
    """Trim sentence punctuation, keeping parentheses that belong to the DOI (LMCS DOIs)."""
    doi = raw
    while doi and (doi[-1] in ".,;:" or (doi[-1] == ")" and doi.count(")") > doi.count("("))):
        doi = doi[:-1]
    return doi


def parse_index(text: str) -> list[dict]:
    entries, section = [], None
    for line in text.splitlines():
        if line.startswith("## "):
            section = line[3:].strip().lower()
            continue
        m = re.match(r"^- \*\*\[([^\]]+)\]\*\*\s*(.*)$", line)
        if not m:
            continue
        key, rest = m.groups()
        ay = re.match(r"^(.*?)\s*\(([0-9]{4})[^)]*\),\s*\*([^*]+)\*", rest) or re.match(
            r"^(.*?)(),\s*\*([^*]+)\*", rest)
        if not ay:
            fail(f"INDEX line for [{key}] does not match 'Authors (year), *Title*'")
        display, year, title = ay.group(1), ay.group(2), ay.group(3).strip()
        arxiv = re.search(r"\[arXiv:([^\]\s]+)\]", rest) or re.search(
            r"arXiv:((?:[a-z-]+/)?[0-9]{4}\.?[0-9]{3,5})", rest)
        doi = re.search(r"doi:(10\.\S+)", rest)
        slug = re.search(r"`papers/([^/`]+)/`", rest)
        url = re.search(r"https?://[^\s)<>\"]+", rest)
        entries.append({
            "key": key, "section": section, "display": display, "year": year, "title": title,
            "eprint": re.sub(r"v\d+$", "", arxiv.group(1)) if arxiv else None,
            "doi": clean_doi(doi.group(1)) if doi else None,
            "slug": slug.group(1) if slug else None,
            "index_url": url.group(0).rstrip(".,;") if url else None,
        })
    return entries


def atom_authors(slug: str | None) -> list[str] | None:
    if not slug:
        return None
    path = REFS / "papers" / slug / "metadata.atom"
    if not path.exists():
        return None
    entry = ET.parse(path).getroot().find("a:entry", ATOM)
    if entry is None:
        fail(f"{path} has no <entry>")
    names = [a.findtext("a:name", namespaces=ATOM).strip() for a in entry.findall("a:author", ATOM)]
    if not names:
        fail(f"{path} lists no authors")
    return names


def check_first_author(e: dict, authors: list[str]) -> None:
    shown = re.split(r",|&|\band\b|\bet al\b", e["display"])[0].strip()
    if shown and fold(shown) not in fold(authors[0]):
        fail(f"[{e['key']}] INDEX shows '{shown}' first but the author list starts with '{authors[0]}'")


def resolve(e: dict) -> dict:
    meta = BIB.get(e["key"], {})
    authors = meta.get("author") or atom_authors(e["slug"])
    if not authors:
        fail(f"[{e['key']}] INDEX shows '{e['display']}' but no full author list exists: give the paper a "
             "`papers/<slug>/metadata.atom` (arXiv record) or add an author list to BIB in this script")
    check_first_author(e, authors)
    if e["doi"] and meta.get("doi") and e["doi"].lower() != meta["doi"].lower():
        fail(f"[{e['key']}] DOI in INDEX ({e['doi']}) differs from BIB ({meta['doi']})")
    out = {"key": e["key"], "title": e["title"], "year": e["year"], "eprint": e["eprint"], "doi": e["doi"]}
    out.update(meta)
    out["author"] = authors
    if "type" not in out:
        out["type"] = ("software" if e["section"] == "repos" else "article" if out.get("journal")
                       else "inproceedings" if out.get("booktitle") else "misc")
    if "url" not in out and not out.get("eprint") and e["index_url"]:
        out["url"] = e["index_url"]
    return out


def tex(s: str) -> str:
    return re.sub(r"(?<!\\)([&%#_])", r"\\\1", s)


def emit(e: dict) -> str:
    if e["type"] not in TYPES:
        fail(f"[{e['key']}] unknown entry type {e['type']}")
    if not e.get("year"):
        fail(f"[{e['key']}] has no year")
    if not (e.get("doi") or e.get("eprint") or e.get("url")):
        fail(f"[{e['key']}] has no DOI, eprint or URL")
    names = [NAME_FORMS.get(NAME_FIXES.get(n, n), NAME_FIXES.get(n, n)) for n in e["author"]]
    fields = dict(e, author=" and ".join(names))
    if fields.get("eprint"):
        fields["archiveprefix"] = "arXiv"
    lines = [f"@{e['type']}{{{e['key']},"]
    for f in FIELD_ORDER:
        v = fields.get(f)
        if not v:
            continue
        if f == "title":
            v = "{" + tex(v) + "}"
        elif f not in ("url", "doi", "eprint"):
            v = tex(v)
        lines.append(f"  {f:<13} = {{{v}}},")
    lines.append("}")
    return "\n".join(lines)


def build() -> str:
    entries = [resolve(e) for e in parse_index(INDEX.read_text(encoding="utf-8"))]
    if unknown := set(BIB) - {e["key"] for e in entries}:
        fail(f"BIB has metadata for keys missing from INDEX: {sorted(unknown)}")
    entries += [dict(m) for m in MANUAL]
    for e in entries:
        if e.get("eprint") and "url" not in e:
            e["url"] = f"https://arxiv.org/abs/{e['eprint']}"
    seen: dict[str, str] = {}
    for e in entries:
        for kind, val in (("key", e["key"]), ("eprint", e.get("eprint")), ("doi", (e.get("doi") or "").lower())):
            if not val:
                continue
            if (kind, val) in seen:
                fail(f"duplicate {kind} {val!r}: [{seen[(kind, val)]}] and [{e['key']}]")
            seen[(kind, val)] = e["key"]
    header = [
        "% references/references.bib -- generated by scripts/gen_bib.py; do not edit by hand.",
        "% Sources: references/INDEX.md, references/papers/*/metadata.atom, and the BIB/MANUAL",
        "% tables in scripts/gen_bib.py (metadata checked against arXiv, Crossref and DataCite).",
        "",
        "",
    ]
    return "\n".join(header) + "\n\n".join(emit(e) for e in entries) + "\n"


def main() -> None:
    text = build()
    if sys.argv[1:] == ["--check"]:
        if OUT.read_text(encoding="utf-8") != text:
            fail(f"{OUT.relative_to(ROOT)} is stale; run python3 scripts/gen_bib.py")
        return
    if sys.argv[1:]:
        fail("usage: gen_bib.py [--check]")
    OUT.write_text(text, encoding="utf-8")
    print(f"Wrote {text.count(chr(10) + '@') + text.startswith('@')} entries to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
