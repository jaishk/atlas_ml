# Directed Acyclic Graph (DAG) Engine

## 1. Graph Theoretical Foundation

In **AtlasML**, the execution graph is modeled as a **Directed Acyclic Graph (DAG)**:
* **Nodes ($V$)**: Represent individual pipeline tasks (`DAGNode`).
* **Edges ($E$)**: Represent dependency relationships directed from upstream task to downstream dependent ($A \rightarrow B$ means $B$ depends on $A$).

```text
       ┌──→ Task B ──┐
Task A ┤             ├──→ Task D
       └──→ Task C ──┘
```

* **Root Nodes**: In-degree $= 0$ (no upstream dependencies; eligible to start immediately).
* **Leaf Nodes**: Out-degree $= 0$ (no downstream dependents; pipeline terminal outputs).

---

## 2. DAG Generation Flow

The DAG is constructed dynamically by `DAGBuilder`:

```text
Recipe Specification
       │
       ▼
1. Node Instantiation: Create DAGNode for each step definition
       │
       ▼
2. Adjacency Building: Link upstream names to downstream lists
       │
       ▼
3. Semantic Validation:
   ├── Missing Upstream Check (MissingDependencyError)
   └── Cycle Detection via Kahn's Algorithm (CircularDependencyError)
       │
       ▼
4. Automatic Flowchart Display (Mandatory in AtlasML)
```

---

## 3. Topological Ordering & Cycle Detection

AtlasML implements **Kahn's Algorithm** for topological sorting and cycle detection:

1. Calculate the in-degree for every node in the graph:
   $$\text{in\_degree}(u) = |\text{upstream}(u)|$$
2. Initialize a queue with all nodes where $\text{in\_degree} == 0$ (roots).
3. Repeatedly dequeue a node $u$, append it to the topological ordering, and decrement $\text{in\_degree}(v)$ for all $v \in \text{downstream}(u)$.
4. If $\text{in\_degree}(v)$ drops to 0, enqueue $v$.
5. **Cycle Detection**: If the total count of ordered nodes is less than $|V|$, a directed cycle exists. AtlasML runs a Depth-First Search (DFS) trace to identify and print the exact cycle path:
   ```text
   CircularDependencyError: Circular dependency detected in pipeline DAG: A -> B -> C -> A
   ```

---

## 4. Execution Wave Partitioning

`dag.get_execution_waves()` groups tasks into sequential topological layers:

```python
waves = dag.get_execution_waves()
# Example output for diamond DAG:
# waves = [
#     ["Task A"],         # Wave 1: Root
#     ["Task B", "Task C"], # Wave 2: Concurrent execution
#     ["Task D"]          # Wave 3: Fan-in barrier
# ]
```

Tasks within the same wave have no mutual dependencies and are dispatched concurrently up to `max_workers`.
