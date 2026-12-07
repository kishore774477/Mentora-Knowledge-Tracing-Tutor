"""The DSA concept dependency graph. A small, hand-curated DAG (not every
real prerequisite relationship in data structures & algorithms, but a
representative teaching order) used to gate which concept is ready to
practice next -- see selector.py.
"""
from dataclasses import dataclass, field


@dataclass
class Concept:
    key: str
    name: str
    prereqs: list = field(default_factory=list)


CONCEPTS = [
    Concept("arrays", "Arrays", []),
    Concept("recursion", "Recursion", []),
    Concept("strings", "Strings", ["arrays"]),
    Concept("sorting", "Sorting", ["arrays"]),
    Concept("binary_search", "Binary Search", ["arrays", "sorting"]),
    Concept("linked_lists", "Linked Lists", ["arrays"]),
    Concept("stacks_queues", "Stacks & Queues", ["linked_lists"]),
    Concept("hashing", "Hashing", ["arrays"]),
    Concept("trees", "Trees", ["recursion", "linked_lists"]),
    Concept("binary_search_trees", "Binary Search Trees", ["trees", "binary_search"]),
    Concept("heaps", "Heaps", ["trees"]),
    Concept("graphs", "Graphs", ["trees", "stacks_queues"]),
    Concept("dynamic_programming", "Dynamic Programming", ["recursion", "arrays"]),
    Concept("greedy", "Greedy Algorithms", ["sorting"]),
]

CONCEPTS_BY_KEY = {c.key: c for c in CONCEPTS}


def topological_order() -> list:
    """Kahn's algorithm. Asserted acyclic in tests -- a cycle here would be
    a data-entry bug in CONCEPTS, not a user-facing condition to handle."""
    in_degree = {c.key: 0 for c in CONCEPTS}
    dependents = {c.key: [] for c in CONCEPTS}
    for c in CONCEPTS:
        for p in c.prereqs:
            in_degree[c.key] += 1
            dependents[p].append(c.key)

    queue = [k for k, d in in_degree.items() if d == 0]
    order = []
    while queue:
        queue.sort()  # deterministic order among ties
        k = queue.pop(0)
        order.append(k)
        for dep in dependents[k]:
            in_degree[dep] -= 1
            if in_degree[dep] == 0:
                queue.append(dep)
    if len(order) != len(CONCEPTS):
        raise ValueError("CONCEPTS graph has a cycle")
    return order
