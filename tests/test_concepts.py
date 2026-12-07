from mentora.concepts import CONCEPTS, CONCEPTS_BY_KEY, topological_order


def test_topological_order_respects_prereqs():
    order = topological_order()
    position = {k: i for i, k in enumerate(order)}
    for c in CONCEPTS:
        for p in c.prereqs:
            assert position[p] < position[c.key], f"{p} should come before {c.key}"


def test_topological_order_covers_every_concept():
    order = topological_order()
    assert set(order) == {c.key for c in CONCEPTS}


def test_all_prereqs_reference_real_concepts():
    for c in CONCEPTS:
        for p in c.prereqs:
            assert p in CONCEPTS_BY_KEY, f"{c.key} references unknown prereq {p}"


def test_at_least_one_foundational_concept_with_no_prereqs():
    assert any(len(c.prereqs) == 0 for c in CONCEPTS)
