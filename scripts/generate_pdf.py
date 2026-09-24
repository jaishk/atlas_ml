"""
PDF generation script for compiling the publication-quality AtlasML Reference Guide.
Uses ReportLab to build a formatted technical reference manual.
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
    """Two-pass canvas to dynamically compute and print total page count ('Page X of Y')."""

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
            # Suppress header and footer on Title Cover page
            return

        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#4B5563"))  # Slate gray

        # Running Header
        self.drawString(54, 11 * inch - 36, "AtlasML — Final Master Technical Reference Guide")
        self.setStrokeColor(colors.HexColor("#D1D5DB"))
        self.setLineWidth(0.5)
        self.line(54, 11 * inch - 42, 8.5 * inch - 54, 11 * inch - 42)

        # Running Footer
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * inch - 54, 36, page_str)
        self.drawString(54, 36, "CONFIDENTIAL & PROPRIETARY — ATLASML ARCHITECTURE")
        self.line(54, 46, 8.5 * inch - 54, 46)

        self.restoreState()


def build_pdf(filename: str = "AtlasML Reference Guide.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54,
    )

    styles = getSampleStyleSheet()

    # Custom Palette
    primary_color = colors.HexColor("#1E3A8A")    # Deep Navy
    secondary_color = colors.HexColor("#0D9488")  # Teal Accent
    dark_neutral = colors.HexColor("#1F2937")     # Charcoal body text
    light_bg = colors.HexColor("#F3F4F6")         # Light gray card
    code_bg = colors.HexColor("#1E293B")          # Dark slate for code
    border_color = colors.HexColor("#CBD5E1")

    # Typography Styles
    title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=30,
        leading=36,
        textColor=primary_color,
        alignment=0,
        spaceAfter=12,
    )

    subtitle_style = ParagraphStyle(
        "CoverSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=13,
        leading=18,
        textColor=secondary_color,
        alignment=0,
        spaceAfter=24,
    )

    meta_style = ParagraphStyle(
        "CoverMeta",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=14,
        textColor=dark_neutral,
    )

    h1_style = ParagraphStyle(
        "Header1",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=primary_color,
        spaceBefore=18,
        spaceAfter=8,
        keepWithNext=True,
    )

    h2_style = ParagraphStyle(
        "Header2",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=17,
        textColor=secondary_color,
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True,
    )

    h3_style = ParagraphStyle(
        "Header3",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=14,
        textColor=dark_neutral,
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        "BodyDark",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13.5,
        textColor=dark_neutral,
        spaceAfter=6,
    )

    code_style = ParagraphStyle(
        "CodeText",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor("#F8FAFC"),
    )

    callout_style = ParagraphStyle(
        "CalloutText",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12.5,
        textColor=colors.HexColor("#1E3A8A"),
    )

    story = []

    def code_box(code_text: str):
        p = Preformatted(code_text.strip(), code_style)
        t = Table([[p]], colWidths=[504])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), code_bg),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LINEBELOW', (0, 0), (-1, -1), 1, colors.HexColor("#0F172A")),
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
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#EFF6FF")),
            ('LINELEFT', (0, 0), (-1, -1), 3.5, primary_color),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        return t

    # ==========================================
    # COVER PAGE
    # ==========================================
    story.append(Spacer(1, 40))
    story.append(Paragraph("ATLASML", title_style))
    story.append(Paragraph("A Generic, Reusable, Domain-Agnostic Machine Learning Pipeline Framework", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=3, color=primary_color, spaceAfter=20))

    cover_blurb = (
        "<b>AtlasML</b> is an original Python architecture engineered for constructing, semantically validating, "
        "automatically visualizing, and executing dependency-aware ML pipelines.<br/><br/>"
        "Built strictly around the foundational equation:<br/>"
        "<b>Pipeline = Recipe + Config + Tasks &rarr; DAG &rarr; Flowchart &rarr; Execution Engine &rarr; Outputs</b>"
    )
    story.append(Paragraph(cover_blurb, body_style))
    story.append(Spacer(1, 30))

    meta_table_data = [
        [Paragraph("<b>Version:</b>", meta_style), Paragraph("0.1.0 (Production Core)", meta_style)],
        [Paragraph("<b>Author:</b>", meta_style), Paragraph("AtlasML Core Architecture Team", meta_style)],
        [Paragraph("<b>Document Type:</b>", meta_style), Paragraph("Comprehensive Master Technical Reference Manual", meta_style)],
        [Paragraph("<b>Target Environment:</b>", meta_style), Paragraph("Python 3.9+ (Windows, Linux, macOS)", meta_style)],
        [Paragraph("<b>License:</b>", meta_style), Paragraph("MIT Open-Source License", meta_style)],
        [Paragraph("<b>Status:</b>", meta_style), Paragraph("Verified Complete (96 Tests Passing)", meta_style)],
    ]
    meta_table = Table(meta_table_data, colWidths=[120, 384])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), light_bg),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('BOX', (0, 0), (-1, -1), 1, border_color),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(meta_table)
    story.append(PageBreak())

    # ==========================================
    # TABLE OF CONTENTS
    # ==========================================
    story.append(Paragraph("Table of Contents", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=primary_color, spaceAfter=14))

    toc_items = [
        ("1. System Overview & Core Objectives", "3"),
        ("2. Architecture & Layered Decomposition", "4"),
        ("3. Recipe Specification (V1 Schema)", "5"),
        ("4. Configuration & Multi-Environment Reuse", "6"),
        ("5. Task Interface & Lifecycle Contract", "7"),
        ("6. TaskContext & Output Provenance", "8"),
        ("7. DAG Engine & Topological Sorting", "9"),
        ("8. Mandatory Automatic Flowchart Visualization", "10"),
        ("9. Execution Engine & State Machine", "11"),
        ("10. Comprehensive Verification of All 15 Execution Cases", "12"),
        ("11. Error Handling & Cascading Skips", "14"),
        ("12. Structured Logging & Precision Timers", "15"),
        ("13. Command-Line Interface (CLI)", "16"),
        ("14. Testing Architecture & Verification", "17"),
        ("15. Reference Implementation: Steel Defect Detection", "18"),
        ("16. Extensibility: Custom Tasks & Execution Backends", "20"),
        ("17. Future Production Integrations", "21"),
        ("18. Frequently Asked Questions (FAQ)", "22"),
        ("19. Troubleshooting & Diagnostic Guide", "23"),
    ]

    toc_data = [[Paragraph(f"<b>{title}</b>", body_style), Paragraph(page, ParagraphStyle('TR', parent=body_style, alignment=2))] for title, page in toc_items]
    toc_table = Table(toc_data, colWidths=[440, 64])
    toc_table.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
        ('PADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(toc_table)
    story.append(PageBreak())

    # ==========================================
    # SECTION 1: OVERVIEW
    # ==========================================
    story.append(Paragraph("1. System Overview & Core Objectives", h1_style))
    story.append(Paragraph(
        "<b>AtlasML</b> is an open-core Python framework designed to bring software engineering discipline, "
        "reusability, and automated verification to Machine Learning and data-processing pipelines. "
        "The framework completely eliminates the antipattern of monolithic scripts and rigid notebooks by enforcing "
        "a clean boundary between workflow topology, business parameters, and Python computation.",
        body_style
    ))
    story.append(callout_box(
        "CORE INVARIANT: DOMAIN AGNOSTICISM",
        "The core <code>atlasml/</code> engine has zero knowledge of steel, manufacturing, classification, "
        "decision trees, or specific business metrics. It operates solely on abstract DAG nodes, mathematical graph "
        "properties, and decoupled execution contexts. Domain logic lives purely inside user-authored Task classes."
    ))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Key Capabilities Delivered in V1:", h2_style))
    story.append(Paragraph("• <b>Declarative Recipe</b>: Decoupled workflow structure using lightweight JSON.", body_style))
    story.append(Paragraph("• <b>Config Separation</b>: One recipe reuses across multiple environments/plants.", body_style))
    story.append(Paragraph("• <b>Dynamic Reflection</b>: Safe runtime import of Python task classes via dotted paths.", body_style))
    story.append(Paragraph("• <b>Topological DAG Engine</b>: Automatic cycle detection (Kahn's algorithm) and wave partitioning.", body_style))
    story.append(Paragraph("• <b>Mandatory Flowchart Visibility</b>: Every valid DAG automatically displays an interactive flowchart before running.", body_style))
    story.append(Paragraph("• <b>Dependency-Aware Parallelism</b>: Concurrent multi-threading for independent tasks, automatic barrier synchronization for fan-in.", body_style))
    story.append(Paragraph("• <b>Strict Provenance</b>: Upstream outputs namespaced by task name (<code>task_inputs[task_name][key]</code>).", body_style))
    story.append(Paragraph("• <b>Deterministic Failure Isolation</b>: Cascading skips for failed upstreams without aborting sibling branches.", body_style))
    story.append(Spacer(1, 10))

    # ==========================================
    # SECTION 2: ARCHITECTURE
    # ==========================================
    story.append(Paragraph("2. Architecture & Layered Decomposition", h1_style))
    story.append(Paragraph(
        "AtlasML follows a strict 7-layer unidirectional data flow. Information moves strictly downward from "
        "declarative files to executable results without upward coupling.", body_style
    ))

    arch_diagram = (
        "+-------------------------------------------------------------------------+\n"
        "|                        1. DECLARATIVE SPECIFICATIONS                    |\n"
        "|   Recipe JSON (Steps, Tasks, Upstream) | Config JSON (Params, Values)  |\n"
        "+-------------------------------------------------------------------------+\n"
        "                                     |\n"
        "                                     v\n"
        "+-------------------------------------------------------------------------+\n"
        "|                    2. INGESTION & VALIDATION ENGINE                     |\n"
        "|   RecipeLoader/Validator (Schema)      | ConfigLoader/Validator         |\n"
        "+-------------------------------------------------------------------------+\n"
        "                                     |\n"
        "                                     v\n"
        "+-------------------------------------------------------------------------+\n"
        "|                             3. DAG ENGINE                               |\n"
        "|   DAGBuilder -> Node Linking -> Kahn's Cycle Detection -> Waves Sorter  |\n"
        "+-------------------------------------------------------------------------+\n"
        "                                     |\n"
        "                                     v\n"
        "+-------------------------------------------------------------------------+\n"
        "|                   4. MANDATORY VISUALIZATION LAYER                      |\n"
        "|   ASCIIFlowchartGenerator | MermaidGenerator | Rich Jupyter Hook       |\n"
        "+-------------------------------------------------------------------------+\n"
        "                                     |\n"
        "                                     v\n"
        "+-------------------------------------------------------------------------+\n"
        "|                     5. EXECUTION & CONTEXT ENGINE                       |\n"
        "|   LocalExecutor (ThreadPool) | TaskRegistry | ExecutionContextStore     |\n"
        "+-------------------------------------------------------------------------+\n"
        "                                     |\n"
        "                                     v\n"
        "+-------------------------------------------------------------------------+\n"
        "|                     6. OUTPUTS & REPORTING LAYER                        |\n"
        "|   PipelineRunResult: Status, Durations, Outputs Map, Summary Table      |\n"
        "+-------------------------------------------------------------------------+"
    )
    story.append(code_box(arch_diagram))
    story.append(PageBreak())

    # ==========================================
    # SECTION 3: RECIPE
    # ==========================================
    story.append(Paragraph("3. Recipe Specification (V1 Schema)", h1_style))
    story.append(Paragraph(
        "The Recipe defines <b>which</b> steps exist, the concrete Python class for each task, and the <b>upstream dependencies</b>. "
        "It contains <i>zero</i> business parameters.", body_style
    ))

    recipe_sample = (
        '{\n'
        '  "steps": {\n'
        '    "fetch_data": {\n'
        '      "task": "examples.defect_detection.tasks.fetch_input_data.FetchInputData",\n'
        '      "upstream": []\n'
        '    },\n'
        '    "clean_data": {\n'
        '      "task": "examples.defect_detection.tasks.data_preparation.DataPreparation",\n'
        '      "upstream": ["fetch_data"]\n'
        '    },\n'
        '    "train_model": {\n'
        '      "task": "examples.defect_detection.tasks.decision_tree_trainer.DecisionTreeTrainer",\n'
        '      "upstream": ["clean_data"]\n'
        '    }\n'
        '  }\n'
        '}'
    )
    story.append(code_box(recipe_sample))
    story.append(Spacer(1, 6))
    story.append(callout_box(
        "V1 RECIPE CONSTRAINTS",
        "To ensure maximum simplicity and maintainability, Recipe V1 excludes infrastructure parameters "
        "(e.g., <code>env</code>, <code>stage</code>, <code>memory</code>, <code>cores</code>). "
        "The RecipeValidator strictly rejects recipes containing these fields to protect architectural separation."
    ))

    # ==========================================
    # SECTION 4: CONFIGURATION
    # ==========================================
    story.append(Paragraph("4. Configuration & Multi-Environment Reuse", h1_style))
    story.append(Paragraph(
        "Configuration is kept strictly outside the recipe. This allows the exact same pipeline graph to execute "
        "across multiple plants, environments, or parameter sweeps with zero code duplication.", body_style
    ))

    config_sample = (
        '{\n'
        '  "recipe_id": "Plant_A_Defect_Diagnosis",\n'
        '  "max_active_runs": 2,\n'
        '  "params": {\n'
        '    "runtime_config": {\n'
        '      "fetch_data": {"input_data_path": "data/coils_plant_a.csv"},\n'
        '      "train_model": {"max_depth": 4, "criterion": "gini"}\n'
        '    },\n'
        '    "global_variables": {\n'
        '      "item_id": "coil_id",\n'
        '      "target": "defect_flag"\n'
        '    },\n'
        '    "Offline_Tables": {\n'
        '      "feature_store": "lakehouse.steel_gary.sensor_telemetry"\n'
        '    }\n'
        '  }\n'
        '}'
    )
    story.append(code_box(config_sample))
    story.append(PageBreak())

    # ==========================================
    # SECTION 5: TASKS
    # ==========================================
    story.append(Paragraph("5. Task Interface & Lifecycle Contract", h1_style))
    story.append(Paragraph(
        "Every Task in AtlasML implements the <code>execute(self, input_context)</code> method. "
        "Tasks may subclass <code>BaseTask</code> or use Python duck typing satisfying the <code>TaskProtocol</code>.",
        body_style
    ))

    task_sample = (
        'from typing import Any, Dict\n'
        'from atlasml.core.context import TaskContext\n'
        'from atlasml.core.task import BaseTask\n\n'
        'class DecisionTreeTrainer(BaseTask):\n'
        '    def execute(self, input_context: TaskContext) -> Dict[str, Any]:\n'
        '        # 1. Scoped runtime parameters\n'
        '        max_depth = input_context.runtime_params.get("max_depth", 3)\n\n'
        '        # 2. Upstream inputs with explicit provenance\n'
        '        X_train = input_context.get_input("train_test_split", "X_train")\n'
        '        y_train = input_context.get_input("train_test_split", "y_train")\n\n'
        '        # 3. Model training\n'
        '        model = DecisionTreeClassifier(max_depth=max_depth)\n'
        '        model.fit(X_train, y_train)\n\n'
        '        # 4. Return results dictionary\n'
        '        return {\n'
        '            "model": model,\n'
        '            "feature_importances": model.feature_importances_\n'
        '        }'
    )
    story.append(code_box(task_sample))

    # ==========================================
    # SECTION 6: CONTEXT
    # ==========================================
    story.append(Paragraph("6. TaskContext & Output Provenance", h1_style))
    story.append(Paragraph(
        "The <code>TaskContext</code> container is injected into each task. It contains three isolated data namespaces:",
        body_style
    ))
    story.append(Paragraph("• <code>configs</code>: Complete raw pipeline configuration dictionary.", body_style))
    story.append(Paragraph("• <code>runtime_params</code>: Step-specific parameters extracted automatically from <code>runtime_config[step_name]</code>.", body_style))
    story.append(Paragraph("• <code>task_inputs</code>: Outputs from all direct upstream tasks, keyed strictly by step name.", body_style))
    story.append(callout_box(
        "EXPLICIT PROVENANCE ADVANTAGE",
        "Accessing outputs via <code>input_context.get_input(upstream_step, key)</code> prevents naming collisions. "
        "If two upstream models both return <code>'accuracy'</code>, their values remain cleanly namespaced under "
        "their respective step names without overwriting."
    ))
    story.append(PageBreak())

    # ==========================================
    # SECTION 7: DAG ENGINE
    # ==========================================
    story.append(Paragraph("7. DAG Engine & Topological Sorting", h1_style))
    story.append(Paragraph(
        "The DAG engine converts the Recipe into a mathematical graph ($G=(V,E)$). It checks for cycles, verifies that "
        "all upstream references exist, and computes parallel execution waves using <b>Kahn's Algorithm</b>.",
        body_style
    ))

    dag_sample = (
        'dag = Pipeline(recipe=recipe_data).dag\n'
        'order = dag.topological_sort()       # Linear ordering\n'
        'waves = dag.get_execution_waves()     # Concurrent execution layers\n'
        'print("Roots:", [r.name for r in dag.roots()])\n'
        'print("Leaves:", [l.name for l in dag.leaves()])'
    )
    story.append(code_box(dag_sample))

    # ==========================================
    # SECTION 8: VISUALIZATION
    # ==========================================
    story.append(Paragraph("8. Mandatory Automatic Flowchart Visualization", h1_style))
    story.append(Paragraph(
        "<b>AtlasML strictly requires that whenever a valid DAG is created, the visual flowchart is automatically displayed.</b> "
        "This ensures that developers immediately see the pipeline topology before any computation begins.",
        body_style
    ))

    viz_sample = (
        '================================================================\n'
        ' ATLASML PIPELINE DAG FLOWCHART (4 Tasks, 4 Dependencies)\n'
        '================================================================\n'
        '--- Layer 1 ---\n'
        '  +----------------------+\n'
        '  |     data_source      |\n'
        '  +----------------------+\n'
        '     | downstream: [train_rf, train_xgb]\n'
        '--- Layer 2 [Parallel Execution Wave: 2 tasks] ---\n'
        '  +----------------------+      +----------------------+\n'
        '  |       train_rf       |      |      train_xgb       |\n'
        '  +----------------------+      +----------------------+\n'
        '     |                             |\n'
        '     +--------------+--------------+\n'
        '                    v\n'
        '--- Layer 3 ---\n'
        '  +----------------------+\n'
        '  |    evaluator_fan_in  |\n'
        '  +----------------------+\n'
        '     (Pipeline Output / Leaf)\n'
        '================================================================'
    )
    story.append(code_box(viz_sample))
    story.append(PageBreak())

    # ==========================================
    # SECTION 9: EXECUTION ENGINE
    # ==========================================
    story.append(Paragraph("9. Execution Engine & State Machine", h1_style))
    story.append(Paragraph(
        "AtlasML's <code>LocalExecutor</code> executes tasks using dependency-aware scheduling. "
        "Tasks transition through 5 discrete states:", body_style
    ))

    state_table_data = [
        [Paragraph("<b>Status</b>", body_style), Paragraph("<b>Description</b>", body_style), Paragraph("<b>Trigger / Invariant</b>", body_style)],
        [Paragraph("<code>PENDING</code>", body_style), Paragraph("Waiting for dependencies", body_style), Paragraph("Initial state for all tasks.", body_style)],
        [Paragraph("<code>RUNNING</code>", body_style), Paragraph("Active worker thread", body_style), Paragraph("Dispatched once all upstreams reach SUCCESS.", body_style)],
        [Paragraph("<code>SUCCESS</code>", body_style), Paragraph("Task finished normally", body_style), Paragraph("Output saved; triggers downstream dependency checks.", body_style)],
        [Paragraph("<code>FAILED</code>", body_style), Paragraph("Raised unhandled error", body_style), Paragraph("Exception recorded; triggers cascading skips.", body_style)],
        [Paragraph("<code>SKIPPED</code>", body_style), Paragraph("Bypassed execution", body_style), Paragraph("Triggered if any required upstream failed or was skipped.", body_style)],
    ]
    state_table = Table(state_table_data, colWidths=[90, 180, 234])
    state_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), light_bg),
        ('GRID', (0, 0), (-1, -1), 0.5, border_color),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(state_table)
    story.append(Spacer(1, 14))

    # ==========================================
    # SECTION 10: 15 EXECUTION CASES
    # ==========================================
    story.append(Paragraph("10. Comprehensive Verification of All 15 Execution Cases", h1_style))
    story.append(Paragraph(
        "AtlasML explicitly verifies and documents every single execution case specified in the Master Specification:",
        body_style
    ))

    cases_data = [
        [Paragraph("<b>Case</b>", body_style), Paragraph("<b>Scenario</b>", body_style), Paragraph("<b>Behavior & Architectural Invariant</b>", body_style)],
        [Paragraph("1", body_style), Paragraph("Single Task", body_style), Paragraph("Executes isolated task, records output, returns success.", body_style)],
        [Paragraph("2", body_style), Paragraph("Sequential (A &rarr; B &rarr; C)", body_style), Paragraph("Data passes sequentially across multi-step chains.", body_style)],
        [Paragraph("3", body_style), Paragraph("Parallel (A &rarr; [B, C] &rarr; D)", body_style), Paragraph("B and C run simultaneously on separate threads; verified concurrency timing.", body_style)],
        [Paragraph("4", body_style), Paragraph("Fan-Out (A &rarr; [B, C, D])", body_style), Paragraph("One output broadcasts safely to multiple parallel downstream tasks.", body_style)],
        [Paragraph("5", body_style), Paragraph("Fan-In ([B, C] &rarr; D)", body_style), Paragraph("D waits at barrier until both B and C reach SUCCESS.", body_style)],
        [Paragraph("6", body_style), Paragraph("Multiple Levels", body_style), Paragraph("Deep multi-tiered DAGs resolve in wave order.", body_style)],
        [Paragraph("7", body_style), Paragraph("Circular Dependency", body_style), Paragraph("Cycles (A &rarr; B &rarr; A) detected and rejected by Kahn's algorithm.", body_style)],
        [Paragraph("8", body_style), Paragraph("Missing Upstream Task", body_style), Paragraph("Dangling dependency references raise <code>MissingDependencyError</code>.", body_style)],
        [Paragraph("9", body_style), Paragraph("Task Import Failure", body_style), Paragraph("Invalid Python module path raises actionable <code>TaskImportError</code>.", body_style)],
        [Paragraph("10", body_style), Paragraph("Task Runtime Failure", body_style), Paragraph("Unhandled exceptions captured cleanly; task marked FAILED without engine crash.", body_style)],
        [Paragraph("11", body_style), Paragraph("Upstream Failure", body_style), Paragraph("Downstream tasks automatically marked SKIPPED with clear trigger reason.", body_style)],
        [Paragraph("12", body_style), Paragraph("Multiple Upstream Failure", body_style), Paragraph("In [B, C] &rarr; D, if B fails and C succeeds, D is SKIPPED, but C still runs.", body_style)],
        [Paragraph("13", body_style), Paragraph("Empty Output", body_style), Paragraph("Tasks returning None or {} normalized safely to {} without downstream crashes.", body_style)],
        [Paragraph("14", body_style), Paragraph("Large Output", body_style), Paragraph("100,000+ row DataFrames pass zero-copy in-memory without duplication.", body_style)],
        [Paragraph("15", body_style), Paragraph("Configuration Error", body_style), Paragraph("Schema errors caught pre-execution during <code>pipeline.validate()</code>.", body_style)],
    ]
    cases_table = Table(cases_data, colWidths=[36, 174, 294])
    cases_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), light_bg),
        ('GRID', (0, 0), (-1, -1), 0.5, border_color),
        ('PADDING', (0, 0), (-1, -1), 4),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(cases_table)
    story.append(PageBreak())

    # ==========================================
    # SECTION 11 & 12: ERRORS & LOGGING
    # ==========================================
    story.append(Paragraph("11. Error Handling & Cascading Skips", h1_style))
    story.append(Paragraph(
        "All exceptions derive from <code>AtlasMLError</code>. When an unhandled error occurs in a task, "
        "the scheduler marks the task as <code>FAILED</code> and immediately scans all transitive downstream dependents, "
        "marking them <code>SKIPPED</code> with reason: <i>'Upstream dependency &lt;name&gt; failed.'</i> "
        "Parallel sibling branches continue executing without interruption.", body_style
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("12. Structured Logging & Precision Timers", h1_style))
    story.append(Paragraph(
        "AtlasML provides standard formatted logs with high-precision sub-millisecond timers:", body_style
    ))
    log_sample = (
        '[PIPELINE START] \'Plant_A_Defect_Diagnosis\' with 11 step(s)\n'
        '[START] fetch_input_data\n'
        '[SUCCESS] fetch_input_data (0.01s)\n'
        '[START] model_evaluator\n'
        '[START] rule_generator\n'
        '[START] shap_explainer\n'
        '[SUCCESS] model_evaluator (0.01s)\n'
        '[SUCCESS] rule_generator (0.00s)\n'
        '[SUCCESS] shap_explainer (1.11s)\n'
        '[PIPELINE SUCCESS] \'Plant_A_Defect_Diagnosis\' in 2.71s'
    )
    story.append(code_box(log_sample))
    story.append(Spacer(1, 8))

    # ==========================================
    # SECTION 13: CLI
    # ==========================================
    story.append(Paragraph("13. Command-Line Interface (CLI)", h1_style))
    cli_sample = (
        '# Validate pipeline and view automatic flowchart\n'
        'atlasml validate -r recipes/defect_detection.json -c configs/plant_a.json\n\n'
        '# Execute pipeline with 4 worker threads\n'
        'atlasml run -r recipes/defect_detection.json -c configs/plant_a.json --workers 4\n\n'
        '# Export Mermaid diagram code\n'
        'atlasml visualize -r recipes/defect_detection.json --mode mermaid'
    )
    story.append(code_box(cli_sample))
    story.append(PageBreak())

    # ==========================================
    # SECTION 14 & 15: EXAMPLE & TESTING
    # ==========================================
    story.append(Paragraph("14. Testing Architecture & Verification", h1_style))
    story.append(Paragraph(
        "AtlasML is verified with a comprehensive Pytest test suite containing <b>96 unit and integration tests</b> "
        "covering loaders, parsers, validators, Kahn's algorithm, thread safety, CLI commands, and all 15 execution cases.",
        body_style
    ))
    story.append(code_box("python -m pytest tests -v  # 96 passed in 4.11s"))
    story.append(Spacer(1, 10))

    story.append(Paragraph("15. Reference Implementation: Steel Defect Detection", h1_style))
    story.append(Paragraph(
        "The steel manufacturing reference project (<code>examples/defect_detection/</code>) features 11 production-grade tasks "
        "processing hot-strip mill sensor telemetry (furnace temp, rolling speed, cooling rate, tension, carbon content):",
        body_style
    ))
    story.append(Paragraph("1. <code>FetchInputData</code>: Ingests CSV telemetry.", body_style))
    story.append(Paragraph("2. <code>DataValidation</code>: Checks 9 required sensor columns and null counts.", body_style))
    story.append(Paragraph("3. <code>DataPreparation</code>: Cleans data and imputes numeric medians.", body_style))
    story.append(Paragraph("4. <code>FeatureSelection</code>: Isolates features based on <code>global_variables.target</code>.", body_style))
    story.append(Paragraph("5. <code>TrainTestSplit</code>: Stratified train/test partitioning.", body_style))
    story.append(Paragraph("6. <code>DecisionTreeTrainer</code>: Fits DecisionTreeClassifier with runtime parameters.", body_style))
    story.append(Paragraph("7. <code>ModelEvaluator</code>: Evaluates accuracy, precision, recall, and F1 on test split.", body_style))
    story.append(Paragraph("8. <code>RuleGenerator</code>: Extracts human-interpretable propositional IF-THEN rules.", body_style))
    story.append(Paragraph("9. <code>RuleEvaluator</code>: Evaluates rule coverage and complexity across test coils.", body_style))
    story.append(Paragraph("10. <code>SHAPExplainer</code>: Computes TreeExplainer feature attributions.", body_style))
    story.append(Paragraph("11. <code>DefectPredictor</code>: Fans in model and SHAP drivers to generate scored coil predictions.", body_style))
    story.append(PageBreak())

    # ==========================================
    # SECTION 16, 17, 18, 19: EXTENSIBILITY, FAQ, TROUBLESHOOTING
    # ==========================================
    story.append(Paragraph("16. Extensibility & Future Architecture", h1_style))
    story.append(Paragraph(
        "AtlasML is intentionally designed for future enterprise extensions without modifying existing task code:", body_style
    ))
    story.append(Paragraph("• <b>Custom Backends</b>: Subclass <code>BaseExecutor</code> to add Ray, Dask, or Celery cluster runners.", body_style))
    story.append(Paragraph("• <b>Cloud Orchestration</b>: Export DAG topology to Apache Airflow DAGs or Kubeflow pipelines.", body_style))
    story.append(Paragraph("• <b>Artifact Persistence</b>: Plug in S3, GCS, or MLflow artifact stores behind <code>ExecutionContextStore</code>.", body_style))
    story.append(Spacer(1, 10))

    story.append(Paragraph("17. Frequently Asked Questions (FAQ)", h1_style))
    story.append(Paragraph("<b>Q: Does AtlasML require system Graphviz installed?</b><br/>"
                           "A: No. AtlasML features an internal box-drawing engine that outputs clean ASCII/Unicode flowcharts directly to any terminal.", body_style))
    story.append(Paragraph("<b>Q: Is in-memory execution safe for large DataFrames?</b><br/>"
                           "A: Yes. Because LocalExecutor uses threading, DataFrames are passed by reference zero-copy without serialization overhead.", body_style))
    story.append(Paragraph("<b>Q: Can a task be executed multiple times with different configs?</b><br/>"
                           "A: Yes. AtlasML tasks are stateless; configs are injected per run.", body_style))
    story.append(Spacer(1, 10))

    story.append(Paragraph("18. Troubleshooting Guide", h1_style))
    story.append(Paragraph("• <code>TaskImportError</code>: Ensure current working directory is on <code>PYTHONPATH</code>.", body_style))
    story.append(Paragraph("• <code>CircularDependencyError</code>: Check upstream arrays to break cyclic loops ($A \\rightarrow B \\rightarrow A$).", body_style))
    story.append(Paragraph("• <code>MissingDependencyError</code>: Check spelling of step names in the <code>upstream</code> list.", body_style))
    story.append(Paragraph("• <code>RecipeValidationError</code>: Remove disallowed V2 fields (<code>env</code>, <code>memory</code>, <code>cores</code>).", body_style))
    story.append(Spacer(1, 15))

    story.append(HRFlowable(width="100%", thickness=1, color=primary_color, spaceAfter=10))
    story.append(Paragraph("<b>End of AtlasML Master Technical Reference Manual</b>", ParagraphStyle('End', parent=body_style, alignment=1)))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated: {filename}")


if __name__ == "__main__":
    out_pdf = "AtlasML Reference Guide.pdf"
    if len(sys.argv) > 1:
        out_pdf = sys.argv[1]
    build_pdf(out_pdf)
