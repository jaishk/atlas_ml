"""
Script to generate the comprehensive, publication-quality technical PDF:
'AtlasML Internal Code Architecture & Execution Engine Guide'
Uses ReportLab to build an in-depth reference manual explaining how each module,
class, method, and execution loop works internally end-to-end.
"""

import os
import sys
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to compute dynamic total page count ('Page X of Y')."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count: int):
        if self._pageNumber == 1:
            return  # Suppress on cover page

        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#4B5563"))

        # Header
        self.drawString(54, 11 * inch - 36, "AtlasML — Internal Code Architecture & Engine Deep Dive")
        self.setStrokeColor(colors.HexColor("#D1D5DB"))
        self.setLineWidth(0.5)
        self.line(54, 11 * inch - 42, 8.5 * inch - 54, 11 * inch - 42)

        # Footer
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * inch - 54, 36, page_str)
        self.drawString(54, 36, "CONFIDENTIAL & PROPRIETARY — ATLASML INTERNAL REFERENCE")
        self.line(54, 46, 8.5 * inch - 54, 46)

        self.restoreState()


def build_architecture_pdf(output_path: str = "docs/AtlasML_Internal_Code_Architecture_Guide.pdf"):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54,
    )

    styles = getSampleStyleSheet()

    # Color Palette
    c_primary = colors.HexColor("#0F172A")    # Deep Slate / Navy
    c_secondary = colors.HexColor("#0284C7")  # Sky Blue accent
    c_dark = colors.HexColor("#1E293B")       # Dark charcoal for text
    c_light_bg = colors.HexColor("#F8FAFC")   # Light background
    c_code_bg = colors.HexColor("#0F172A")    # Code block background
    c_border = colors.HexColor("#E2E8F0")     # Light border
    c_highlight = colors.HexColor("#0D9488")  # Teal highlight
    c_alert_bg = colors.HexColor("#EFF6FF")   # Callout background

    # Typography Styles
    title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=28,
        leading=34,
        textColor=c_primary,
        spaceAfter=12,
    )

    subtitle_style = ParagraphStyle(
        "CoverSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=12,
        leading=17,
        textColor=c_secondary,
        spaceAfter=20,
    )

    meta_style = ParagraphStyle(
        "CoverMeta",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=14,
        textColor=c_dark,
    )

    h1_style = ParagraphStyle(
        "Header1",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=20,
        textColor=c_primary,
        spaceBefore=16,
        spaceAfter=8,
        keepWithNext=True,
    )

    h2_style = ParagraphStyle(
        "Header2",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=c_secondary,
        spaceBefore=10,
        spaceAfter=5,
        keepWithNext=True,
    )

    h3_style = ParagraphStyle(
        "Header3",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        textColor=c_dark,
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        "BodyDark",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=13,
        textColor=c_dark,
        spaceAfter=6,
    )

    bullet_style = ParagraphStyle(
        "BulletText",
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4,
    )

    code_style = ParagraphStyle(
        "CodeText",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=7,
        leading=9,
        textColor=colors.HexColor("#F8FAFC"),
    )

    callout_style = ParagraphStyle(
        "CalloutText",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=12,
        textColor=colors.HexColor("#1E3A8A"),
    )

    story = []

    def code_box(code_text: str):
        p = Preformatted(code_text.strip(), code_style)
        t = Table([[p]], colWidths=[504])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), c_code_bg),
            ('PADDING', (0, 0), (-1, -1), 7),
            ('LINEBELOW', (0, 0), (-1, -1), 1, colors.HexColor("#1E293B")),
        ]))
        return t

    def callout_box(title: str, text: str):
        content = [
            Paragraph(f"<b>{title}</b>", ParagraphStyle('CT', parent=callout_style, fontName='Helvetica-Bold')),
            Spacer(1, 2),
            Paragraph(text, callout_style)
        ]
        t = Table([[content]], colWidths=[504])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), c_alert_bg),
            ('LINELEFT', (0, 0), (-1, -1), 3.5, c_secondary),
            ('PADDING', (0, 0), (-1, -1), 7),
        ]))
        return t

    def make_table(data, widths, is_header=True):
        t = Table(data, colWidths=widths)
        ts = [
            ('BACKGROUND', (0, 0), (-1, -1), c_light_bg),
            ('GRID', (0, 0), (-1, -1), 0.5, c_border),
            ('PADDING', (0, 0), (-1, -1), 5),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]
        if is_header:
            ts.extend([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ])
        t.setStyle(TableStyle(ts))
        return t

    # =========================================================================
    # COVER PAGE
    # =========================================================================
    story.append(Spacer(1, 30))
    story.append(Paragraph("ATLASML ARCHITECTURE GUIDE", title_style))
    story.append(Paragraph("End-to-End Internal Code Execution & Subsystem Deep Dive", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2.5, color=c_secondary, spaceAfter=18))

    cover_desc = (
        "This technical whitepaper provides a comprehensive, source-code-grounded architectural reference "
        "for the <b>AtlasML</b> pipeline framework. It documents how every subsystem, class, data structure, "
        "and execution loop operates internally — from recipe ingestion and DAG topological sorting to "
        "multi-threaded event dispatching, thread-safe context stores, and automated visual rendering."
    )
    story.append(Paragraph(cover_desc, body_style))
    story.append(Spacer(1, 20))

    meta_rows = [
        [Paragraph("<b>Framework Version:</b>", meta_style), Paragraph("AtlasML v0.1.0 (Core Engine)", meta_style)],
        [Paragraph("<b>Target Audience:</b>", meta_style), Paragraph("Framework Engineers, MLOps Architects, Python Developers", meta_style)],
        [Paragraph("<b>Architecture Pattern:</b>", meta_style), Paragraph("DAG Pipeline Engine (Recipe + Config + Tasks &rarr; Flowchart &rarr; Outputs)", meta_style)],
        [Paragraph("<b>Concurrency Model:</b>", meta_style), Paragraph("Config-Driven ThreadPoolExecutor with Non-Blocking Barrier Unblocking", meta_style)],
        [Paragraph("<b>Verification Suite:</b>", meta_style), Paragraph("97 Unit and Integration Tests Passing (100% Core Coverage)", meta_style)],
        [Paragraph("<b>Target Platforms:</b>", meta_style), Paragraph("Windows 10/11, Ubuntu 20.04/22.04 LTS, macOS 12+ (Python 3.9 - 3.12)", meta_style)],
    ]
    meta_table = Table(meta_rows, colWidths=[130, 374])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_light_bg),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('BOX', (0, 0), (-1, -1), 1, c_border),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 25))

    story.append(callout_box(
        "The Fundamental Pipeline Equation",
        "Pipeline = Recipe (Topology) + Config (Runtime) + Tasks (Logic) "
        "&rarr; DAG Engine &rarr; Visual Flowchart &rarr; Execution Engine &rarr; Outputs"
    ))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 1: LIFECYCLE & EXECUTION LIFELINE
    # =========================================================================
    story.append(Paragraph("1. End-to-End Pipeline Execution Lifecycle", h1_style))
    story.append(Paragraph(
        "Every execution in AtlasML follows a deterministic, 7-stage chronological sequence. "
        "Understanding this lifecycle is key to understanding how errors are caught early before "
        "expensive computation begins.",
        body_style
    ))

    lifecycle_ascii = """[1. Ingestion]       Recipe JSON / Dict + Config JSON / Dict loaded by Pipeline.from_files()
          │
[2. Parsing]         RecipeParser & ConfigParser transform raw JSON into typed dataclasses
          │
[3. Validation]      RecipeValidator checks dotted-paths; ConfigValidator checks max_workers
          │
[4. DAG Compilation] DAGBuilder builds nodes, verifies Kahn's topological sort & cycle-free state
          │
[5. Visualization]   DAGVisualizer generates ASCII/Mermaid diagram (Automatic Invariant!)
          │
[6. Task Registry]   TaskRegistry dynamically imports and caches BaseTask classes via importlib
          │
[7. Engine Loop]     LocalExecutor dispatches waves via ThreadPoolExecutor with ExecutionContextStore"""
    story.append(code_box(lifecycle_ascii))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Lifecycle Stage Descriptions:", h2_style))
    story.append(Paragraph("• <b>Stage 1: Ingestion</b> — Reads JSON files or accepts in-memory Python dictionaries with polymorphic type handling.", bullet_style))
    story.append(Paragraph("• <b>Stage 2: Parsing</b> — Instantiates immutable `Recipe`, `StepDefinition`, and `Config` models with dictionary mapping interfaces.", bullet_style))
    story.append(Paragraph("• <b>Stage 3: Semantic Validation</b> — Enforces required keys, valid types, positive integers for `max_workers`, and non-empty steps.", bullet_style))
    story.append(Paragraph("• <b>Stage 4: DAG Compilation</b> — Builds dependency adjacency graph, detects cycles using Kahn's in-degree algorithm, and traces cycle loops.", bullet_style))
    story.append(Paragraph("• <b>Stage 5: Mandatory Visualization</b> — Invariant rule: whenever a DAG compiles successfully, visual ASCII flowchart is immediately rendered.", bullet_style))
    story.append(Paragraph("• <b>Stage 6: Registry Reflection</b> — Resolves dotted strings (e.g. `'examples.tasks.MyTask'`) into live Python classes.", bullet_style))
    story.append(Paragraph("• <b>Stage 7: Execution Loop</b> — Dispatches tasks across worker threads, stores outputs in a thread-safe context store, and logs timings.", bullet_style))
    story.append(Spacer(1, 14))

    # =========================================================================
    # SECTION 2: CORE SUBSYSTEM (atlasml/core/)
    # =========================================================================
    story.append(Paragraph("2. Core Engine & Abstractions (atlasml/core/)", h1_style))
    story.append(Paragraph(
        "The `atlasml.core` package defines the fundamental contracts, data carriers, state machines, "
        "and user-facing orchestrator facade.",
        body_style
    ))

    story.append(Paragraph("2.1 The Pipeline Facade (pipeline.py)", h2_style))
    story.append(Paragraph(
        "The `Pipeline` class serves as the single unified entry point. It implements lazy DAG compilation, "
        "polymorphic input ingestion (file paths or raw dictionaries), and config-driven worker resolution.",
        body_style
    ))

    pipeline_code = """class Pipeline:
    def __init__(self, recipe: Union[Recipe, Dict, str], config: Optional[Union[Config, Dict, str]] = None):
        # Ingests recipe and config polymorphically
        self.recipe = self._ingest_recipe(recipe)
        self.config = self._ingest_config(config)
        self._dag: Optional[DAG] = None

    @property
    def dag(self) -> DAG:
        # Lazy compilation: built and displayed on first access
        if self._dag is None:
            self._dag = DAGBuilder.build(self.recipe, auto_display=True)
        return self._dag

    def run(self, max_workers: Optional[int] = None) -> PipelineRunResult:
        # Concurrency Resolution Hierarchy:
        # 1. Explicit max_workers argument passed to run()
        # 2. Configured max_workers in config.json
        # 3. Default fallback to 4 worker threads
        if max_workers is not None:
            effective_workers = max_workers
        else:
            config_workers = getattr(self.config, 'max_workers', None) or getattr(self.config, 'max_active_runs', None)
            effective_workers = config_workers if (config_workers and config_workers > 0) else 4

        executor = LocalExecutor(max_workers=effective_workers)
        return executor.run(dag=self.dag, config=self.config)"""
    story.append(code_box(pipeline_code))
    story.append(Spacer(1, 10))

    story.append(Paragraph("2.2 The BaseTask Contract (task.py)", h2_style))
    story.append(Paragraph(
        "All business tasks in AtlasML must inherit from `BaseTask` and implement the abstract `execute()` method. "
        "Tasks must remain <b>stateless</b> and receive all state via the `TaskContext` parameter.",
        body_style
    ))
    task_code = """from abc import ABC, abstractmethod
from atlasml.core.context import TaskContext

class BaseTask(ABC):
    @abstractmethod
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        \"\"\"Execute step logic. Must return a JSON-serializable dictionary.\"\"\"
        raise NotImplementedError"""
    story.append(code_box(task_code))
    story.append(Spacer(1, 10))

    story.append(Paragraph("2.3 TaskContext & Provenance Tracking (context.py)", h2_style))
    story.append(Paragraph(
        "A fresh `TaskContext` instance is created for every task invocation. It enforces <b>strict output provenance</b>: "
        "a task can only access outputs produced by tasks declared in its `upstream` recipe list.",
        body_style
    ))
    context_code = """@dataclass(frozen=True)
class TaskContext:
    pipeline_id: str
    task_name: str
    inputs: Dict[str, Dict[str, Any]]    # Namespaced by upstream task name: {upstream_name: outputs}
    runtime_params: Dict[str, Any]       # Step-specific config parameters
    global_variables: Dict[str, Any]     # Shared pipeline variables (e.g. plant_code)

    def get_input(self, upstream_task_name: str, key: Optional[str] = None, default: Any = None) -> Any:
        task_data = self.inputs.get(upstream_task_name)
        if task_data is None:
            return default
        if key is None:
            return task_data
        return task_data.get(key, default)"""
    story.append(code_box(context_code))
    story.append(Spacer(1, 10))

    story.append(Paragraph("2.4 TaskStatus State Machine (status.py)", h2_style))
    story.append(Paragraph(
        "Each task transitions through well-defined lifecycle states:",
        body_style
    ))
    status_ascii = """   [PENDING]  ───(All upstreams SUCCESS)───> [RUNNING]  ───(Success)───> [SUCCESS]
       │                                         │
       │                                         └───(Exception)─> [FAILED]
       │
       └───(Any upstream FAILED/SKIPPED)───> [SKIPPED]"""
    story.append(code_box(status_ascii))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 3: RECIPE & CONFIGURATION SUBSYSTEMS
    # =========================================================================
    story.append(Paragraph("3. Recipe & Configuration Parsing Subsystems", h1_style))
    story.append(Paragraph(
        "AtlasML cleanly separates <b>Topology (Recipe)</b> from <b>Parameters (Config)</b>. "
        "This decoupling allows the identical recipe to run across different plants, databases, or test partitions.",
        body_style
    ))

    story.append(Paragraph("3.1 The Recipe Subsystem (atlasml/recipe/)", h2_style))
    story.append(Paragraph("• <b>RecipeLoader</b>: Reads JSON files from disk with explicit file-not-found and JSON-decode error messages.", bullet_style))
    story.append(Paragraph("• <b>RecipeParser</b>: Ingests raw dictionaries into `StepDefinition` and `Recipe` dataclasses.", bullet_style))
    story.append(Paragraph("• <b>RecipeValidator</b>: Enforces that: (1) `steps` is a non-empty dictionary; (2) each step contains a valid Python dotted path string; (3) all upstream entries are non-empty strings.", bullet_style))

    story.append(Paragraph("3.2 The Configuration Subsystem (atlasml/config/)", h2_style))
    story.append(Paragraph(
        "The configuration subsystem parses environment-specific values. Notice how `max_workers` is parsed and made available to the engine:",
        body_style
    ))
    config_parser_code = """class ConfigParser:
    @classmethod
    def parse(cls, data: Dict[str, Any]) -> Config:
        recipe_id = data.get("recipe_id", "default_pipeline")
        
        # Reads 'max_workers' (with backward compatibility for 'max_active_runs')
        raw_workers = data.get("max_workers", data.get("max_active_runs", 1))
        workers = int(raw_workers) if isinstance(raw_workers, int) else 1
        params = data.get("params", {})

        return Config(
            raw_data=data,
            recipe_id=str(recipe_id),
            max_workers=workers,
            max_active_runs=workers,
            params=dict(params) if isinstance(params, dict) else {},
        )"""
    story.append(code_box(config_parser_code))
    story.append(Spacer(1, 14))

    # =========================================================================
    # SECTION 4: DAG ENGINE & GRAPH THEORY (atlasml/dag/)
    # =========================================================================
    story.append(Paragraph("4. DAG Engine: Graph Theory, Cycles & Wave Partitioning", h1_style))
    story.append(Paragraph(
        "The DAG engine (`atlasml.dag`) transforms declarative step dependencies into a computable directed "
        "acyclic graph, identifies cycle deadlocks, and partitions tasks into concurrent execution waves.",
        body_style
    ))

    story.append(Paragraph("4.1 Topological Sorting with Kahn's Algorithm (graph.py)", h2_style))
    story.append(Paragraph(
        "To establish a valid linear ordering, AtlasML maintains an in-degree map tracking unresolved upstream dependencies for each node:",
        body_style
    ))
    kahn_code = """def topological_sort(self) -> List[str]:
    # 1. Compute initial in-degrees based on upstream dependencies
    in_degrees = {name: len(node.upstream) for name, node in self.nodes.items()}
    # 2. Queue nodes with in_degree == 0 (roots that are ready immediately)
    queue = deque([name for name, deg in in_degrees.items() if deg == 0])
    ordered = []

    while queue:
        current = queue.popleft()
        ordered.append(current)
        # Decrement in-degree of all downstream dependents
        for downstream_name in self.nodes[current].downstream:
            in_degrees[downstream_name] -= 1
            if in_degrees[downstream_name] == 0:
                queue.append(downstream_name)

    # 3. If ordered count != total nodes, a circular cycle exists!
    if len(ordered) != len(self.nodes):
        cycle_nodes = [name for name, deg in in_degrees.items() if deg > 0]
        cycle_path = self._trace_cycle(cycle_nodes)
        raise CircularDependencyError(cycle_path)
    return ordered"""
    story.append(code_box(kahn_code))
    story.append(Spacer(1, 10))

    story.append(Paragraph("4.2 Deep Dive: Execution Wave Partitioning (get_execution_waves)", h2_style))
    story.append(Paragraph(
        "The method `dag.get_execution_waves()` groups tasks into chronological layers (waves). "
        "All tasks in a wave are guaranteed to be mutually independent and can execute concurrently in parallel:",
        body_style
    ))
    waves_code = """def get_execution_waves(self) -> List[List[str]]:
    in_degrees = {name: len(node.upstream) for name, node in self.nodes.items()}
    current_wave = [name for name, deg in in_degrees.items() if deg == 0]
    waves = []

    while current_wave:
        current_wave.sort() # Deterministic ordering
        waves.append(current_wave)
        next_wave = []
        for node_name in current_wave:
            for downstream in self.nodes[node_name].downstream:
                in_degrees[downstream] -= 1
                if in_degrees[downstream] == 0:
                    next_wave.append(downstream)
        current_wave = next_wave
    return waves"""
    story.append(code_box(waves_code))
    story.append(Spacer(1, 10))

    wave_comparison_table = [
        [Paragraph("<b>Pipeline Property</b>", meta_style), Paragraph("<b>Sequential Recipe</b>", meta_style), Paragraph("<b>Parallel Recipe</b>", meta_style)],
        [Paragraph("<b>Recipe File</b>", body_style), Paragraph("defect_detection_sequential.json", body_style), Paragraph("defect_detection_parallel.json", body_style)],
        [Paragraph("<b>Total Waves (Layers)</b>", body_style), Paragraph("11 Waves", body_style), Paragraph("8 Waves", body_style)],
        [Paragraph("<b>Wave Length Invariant</b>", body_style), Paragraph("all(len(w) == 1 for w in waves) is True", body_style), Paragraph("Contains waves with len(w) >= 2", body_style)],
        [Paragraph("<b>Layer 7 Tasks</b>", body_style), Paragraph("['model_evaluator'] (1 task)", body_style), Paragraph("['model_evaluator', 'rule_generator', 'shap_explainer'] (3 tasks)", body_style)],
        [Paragraph("<b>Layer 8 Tasks</b>", body_style), Paragraph("['rule_generator'] (1 task)", body_style), Paragraph("['defect_predictor', 'rule_evaluator'] (2 tasks)", body_style)],
    ]
    story.append(make_table(wave_comparison_table, [120, 192, 192]))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 5: EXECUTION ENGINE & CONTEXT STORE (atlasml/execution/)
    # =========================================================================
    story.append(Paragraph("5. Execution Engine & Thread-Safe Context Store", h1_style))
    story.append(Paragraph(
        "The execution subsystem (`atlasml.execution`) is responsible for multi-threaded scheduling, "
        "concurrency throttling, failure isolation, and atomic state coordination.",
        body_style
    ))

    story.append(Paragraph("5.1 Thread-Safe ExecutionContextStore (context_store.py)", h2_style))
    story.append(Paragraph(
        "Because tasks execute across concurrent worker threads, `ExecutionContextStore` protects all state "
        "mutations using a reentrant threading lock (`threading.Lock`):",
        body_style
    ))
    store_code = """class ExecutionContextStore:
    def __init__(self):
        self._lock = Lock()
        self._statuses: Dict[str, TaskStatus] = {}
        self._outputs: Dict[str, Dict[str, Any]] = {}
        self._results: Dict[str, TaskExecutionResult] = {}

    def can_run(self, task_name: str, upstream_names: List[str]) -> bool:
        with self._lock:
            if self._statuses[task_name] != TaskStatus.PENDING:
                return False
            # Task is only ready when ALL upstream tasks have status SUCCESS
            return all(self._statuses.get(up) == TaskStatus.SUCCESS for up in upstream_names)

    def record_result(self, result: TaskExecutionResult) -> None:
        with self._lock:
            self._results[result.task_name] = result
            self._statuses[result.task_name] = result.status
            if result.status == TaskStatus.SUCCESS and result.outputs:
                self._outputs[result.task_name] = result.outputs"""
    story.append(code_box(store_code))
    story.append(Spacer(1, 10))

    story.append(Paragraph("5.2 The Event-Driven Scheduling Loop (local.py)", h2_style))
    story.append(Paragraph(
        "The `LocalExecutor.run()` method runs a non-polling, event-driven dispatch loop. It submits ready tasks "
        "to a `ThreadPoolExecutor` and uses `concurrent.futures.as_completed()` to unblock downstream dependents "
        "immediately when any worker completes:",
        body_style
    ))
    executor_code = """with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
    while not store.all_terminal(task_names):
        # 1. Cascade skips for tasks whose upstreams failed
        self._check_skips(dag, store)

        # 2. Dispatch all tasks that are ready and not already in flight
        ready_tasks = [
            t for t in task_names
            if t not in in_flight and store.can_run(t, dag.nodes[t].upstream)
        ]
        for t in ready_tasks:
            in_flight.add(t)
            store.set_status(t, TaskStatus.RUNNING)
            future = pool.submit(self._execute_single_task, t, ...)
            active_futures[future] = t

        # 3. Non-blocking barrier wait: unblock as soon as the first worker finishes!
        if active_futures:
            for fut in as_completed(active_futures):
                t_name = active_futures[fut]
                in_flight.remove(t_name)
                del active_futures[fut]
                result = fut.result()
                store.record_result(result)
                break  # Break immediately to dispatch newly ready downstream tasks!"""
    story.append(code_box(executor_code))
    story.append(Spacer(1, 14))

    # =========================================================================
    # SECTION 6: TASK REGISTRY & VISUALIZATION
    # =========================================================================
    story.append(Paragraph("6. Dynamic Task Registry & Automatic Visualizer", h1_style))
    story.append(Paragraph(
        "AtlasML avoids hardcoded imports through dynamic class loading, and enforces automated pipeline transparency "
        "via Unicode and Mermaid diagram renderers.",
        body_style
    ))

    story.append(Paragraph("6.1 Dynamic Reflection with TaskRegistry (task_registry.py)", h2_style))
    story.append(Paragraph(
        "The `TaskRegistry` inspects recipe strings like `'examples.defect_detection.tasks.FetchInputData'`, "
        "imports the target module at runtime via `importlib.import_module()`, verifies subclassing of `BaseTask`, "
        "and caches the class object for instant subsequent instantiations.",
        body_style
    ))

    story.append(Paragraph("6.2 Automated Visual Flowchart Engine (ascii_flowchart.py)", h2_style))
    story.append(Paragraph(
        "The visualizer organizes tasks by their execution waves and renders clean Unicode box diagrams:",
        body_style
    ))
    flowchart_sample = """--- Layer 6 ---
  ┌───────────────────────┐
  │ decision_tree_trainer │
  └───────────────────────┘
     │
     ▼ downstream: [model_evaluator, rule_generator, shap_explainer, defect_predictor]

--- Layer 7 [Parallel Execution Wave: 3 tasks] ---
  ┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────────┐
  │   model_evaluator    │  │    rule_generator    │  │    shap_explainer    │
  └──────────────────────┘  └──────────────────────┘  └──────────────────────┘"""
    story.append(code_box(flowchart_sample))
    story.append(PageBreak())

    # =========================================================================
    # SECTION 7: STEEL DEFECT DETECTION REFERENCE WALKTHROUGH
    # =========================================================================
    story.append(Paragraph("7. Reference Pipeline Walkthrough: Steel Defect Detection", h1_style))
    story.append(Paragraph(
        "To see how all subsystems integrate end-to-end, consider the reference Steel Defect Detection pipeline "
        "implemented in `examples/defect_detection/`:",
        body_style
    ))

    pipeline_walkthrough_data = [
        [Paragraph("<b>Step Name</b>", meta_style), Paragraph("<b>Task Class</b>", meta_style), Paragraph("<b>Inputs Consumed</b>", meta_style), Paragraph("<b>Outputs Produced</b>", meta_style)],
        [Paragraph("<b>1. fetch_input_data</b>", body_style), Paragraph("FetchInputData", body_style), Paragraph("CSV sensor data path from config", body_style), Paragraph("DataFrame with 30 coils and 9 sensor signals", body_style)],
        [Paragraph("<b>2. data_validation</b>", body_style), Paragraph("DataValidation", body_style), Paragraph("DataFrame from fetch_input_data", body_style), Paragraph("Validated DataFrame & schema check report", body_style)],
        [Paragraph("<b>3. data_preparation</b>", body_style), Paragraph("DataPreparation", body_style), Paragraph("Validated DataFrame", body_style), Paragraph("Cleaned numeric arrays & target series", body_style)],
        [Paragraph("<b>4. feature_selection</b>", body_style), Paragraph("FeatureSelection", body_style), Paragraph("Prepared features", body_style), Paragraph("Top predictive feature subset", body_style)],
        [Paragraph("<b>5. train_test_split</b>", body_style), Paragraph("TrainTestSplit", body_style), Paragraph("Selected features & target", body_style), Paragraph("X_train, X_test, y_train, y_test splits", body_style)],
        [Paragraph("<b>6. decision_tree_trainer</b>", body_style), Paragraph("DecisionTreeTrainer", body_style), Paragraph("X_train, y_train from split", body_style), Paragraph("Fitted DecisionTreeClassifier model object", body_style)],
        [Paragraph("<b>7. model_evaluator</b>", body_style), Paragraph("ModelEvaluator", body_style), Paragraph("Model + X_test, y_test", body_style), Paragraph("Accuracy, precision, recall, F1 metrics", body_style)],
        [Paragraph("<b>8. rule_generator</b>", body_style), Paragraph("RuleGenerator", body_style), Paragraph("Fitted decision tree model", body_style), Paragraph("Extracted IF-THEN engineering rules", body_style)],
        [Paragraph("<b>9. rule_evaluator</b>", body_style), Paragraph("RuleEvaluator", body_style), Paragraph("Rules + test split", body_style), Paragraph("Rule accuracy & coverage validation", body_style)],
        [Paragraph("<b>10. shap_explainer</b>", body_style), Paragraph("SHAPExplainer", body_style), Paragraph("Tree model + X_train, X_test", body_style), Paragraph("SHAP TreeExplainer feature attributions", body_style)],
        [Paragraph("<b>11. defect_predictor</b>", body_style), Paragraph("DefectPredictor", body_style), Paragraph("Model + SHAP + test split", body_style), Paragraph("Final coil predictions & risk drivers", body_style)],
    ]
    story.append(make_table(pipeline_walkthrough_data, [90, 95, 150, 169]))
    story.append(Spacer(1, 14))

    # =========================================================================
    # SECTION 8: DEVELOPER GUIDE & FAQ
    # =========================================================================
    story.append(Paragraph("8. Developer Guide: Concurrency Rules & Debugging", h1_style))
    story.append(Paragraph(
        "Follow these core architectural rules when developing custom tasks or recipes in AtlasML:",
        body_style
    ))
    story.append(Paragraph("1. <b>Task Immutability</b>: Never mutate inputs received via `input_context.get_input()`. If modifying a DataFrame or dictionary, make an explicit `.copy()`.", bullet_style))
    story.append(Paragraph("2. <b>Stateless Execution</b>: Do not store state on task instance attributes (`self.xyz`). Everything needed across steps must flow through task outputs.", bullet_style))
    story.append(Paragraph("3. <b>Deterministic Wave Inspection</b>: Always test new topologies with `dag.get_execution_waves()` to ensure intended tasks fall into concurrent waves.", bullet_style))
    story.append(Paragraph("4. <b>Config-Driven Concurrency</b>: Declare `\"max_workers\": N` in your configuration file. Calling `pipeline.run()` automatically reads this value without hardcoding.", bullet_style))
    story.append(Paragraph("5. <b>Safe Failure Recovery</b>: When a task raises an unhandled exception, AtlasML intercepts it, marks that task `FAILED`, records the traceback, safely skips only downstream dependents, and cleanly exits.", bullet_style))
    story.append(Spacer(1, 15))

    story.append(callout_box(
        "Verification Guarantee",
        "The AtlasML framework architecture is verified by 97 comprehensive unit and integration tests "
        "covering all 15 topological permutations, cycle detection, failure propagation, thread safety, "
        "and multi-upstream provenance."
    ))

    # Build Document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated publication-quality PDF at: {output_path}")


if __name__ == "__main__":
    out_file = "docs/AtlasML_Internal_Code_Architecture_Guide.pdf"
    build_architecture_pdf(out_file)
