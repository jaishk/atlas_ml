"""
Local multi-threaded, dependency-aware execution engine for AtlasML.
"""

from concurrent.futures import Future, ThreadPoolExecutor, as_completed
import time
from typing import Any, Dict, List, Optional, Set
from atlasml.config.parser import Config
from atlasml.core.context import TaskContext
from atlasml.core.status import TaskStatus
from atlasml.dag.graph import DAG
from atlasml.execution.base import BaseExecutor
from atlasml.execution.context_store import ExecutionContextStore
from atlasml.execution.result import PipelineRunResult, TaskExecutionResult
from atlasml.registry.task_registry import TaskRegistry, default_registry
from atlasml.utils.logging import TaskTimer, logger


class LocalExecutor(BaseExecutor):
    """
    Executes an AtlasML pipeline locally with dependency-aware parallel scheduling.
    """

    def __init__(
        self,
        max_workers: int = 4,
        registry: Optional[TaskRegistry] = None,
    ):
        self.max_workers = max(1, max_workers)
        self.registry = registry or default_registry

    def run(self, dag: DAG, config: Config) -> PipelineRunResult:
        """
        Execute DAG tasks in dependency order, running independent tasks in parallel.

        Args:
            dag: The validated pipeline DAG.
            config: Pipeline configuration.

        Returns:
            PipelineRunResult detailing execution metrics, status, and outputs.
        """
        pipeline_id = config.recipe_id
        task_names = list(dag.nodes.keys())
        total_tasks = len(task_names)

        logger.log_pipeline_start(pipeline_id, total_tasks)
        pipeline_timer = TaskTimer()

        store = ExecutionContextStore()
        store.init_tasks(task_names)

        active_futures: Dict[Future, str] = {}
        in_flight: Set[str] = set()

        with pipeline_timer:
            with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
                while not store.all_terminal(task_names):
                    # 1. Check for tasks to skip due to failed/skipped upstream
                    self._check_skips(dag, store)

                    # 2. Dispatch all tasks that are currently ready and not in-flight
                    ready_tasks = [
                        name for name in task_names
                        if name not in in_flight and store.can_run(name, dag.nodes[name].upstream)
                    ]

                    for task_name in ready_tasks:
                        in_flight.add(task_name)
                        store.set_status(task_name, TaskStatus.RUNNING)
                        node = dag.nodes[task_name]

                        # Submit task worker
                        future = pool.submit(
                            self._execute_single_task,
                            task_name=task_name,
                            task_path=node.task_path,
                            upstream_names=node.upstream,
                            config=config,
                            store=store,
                        )
                        active_futures[future] = task_name

                    # 3. Wait for at least one active task to complete if tasks are running
                    if active_futures:
                        done_futures = set()
                        # Wait for next completed future
                        for fut in as_completed(active_futures):
                            t_name = active_futures[fut]
                            in_flight.remove(t_name)
                            done_futures.add(fut)
                            try:
                                result = fut.result()
                                store.record_result(result)
                            except Exception as e:
                                # Fallback unexpected worker error
                                err_res = TaskExecutionResult(
                                    task_name=t_name,
                                    task_class=dag.nodes[t_name].task_path,
                                    status=TaskStatus.FAILED,
                                    error=str(e),
                                )
                                store.record_result(err_res)
                            break  # Process one by one to immediately unblock newly ready tasks

                        for f in done_futures:
                            del active_futures[f]
                    else:
                        # No tasks in flight; if not all terminal, check for deadlocks or complete skips
                        self._check_skips(dag, store)
                        if not any(store.get_status(n) == TaskStatus.RUNNING for n in task_names):
                            break

        # Compile final results
        all_results = store.get_all_results()
        all_outputs = store.get_all_outputs()
        success = all(res.status == TaskStatus.SUCCESS for res in all_results.values()) and len(all_results) == total_tasks

        logger.log_pipeline_finish(pipeline_id, pipeline_timer.duration, success)

        return PipelineRunResult(
            pipeline_id=pipeline_id,
            success=success,
            duration=pipeline_timer.duration,
            task_results=all_results,
            task_outputs=all_outputs,
        )

    def _execute_single_task(
        self,
        task_name: str,
        task_path: str,
        upstream_names: List[str],
        config: Config,
        store: ExecutionContextStore,
    ) -> TaskExecutionResult:
        """Execute a single task with timing and isolated context."""
        logger.log_task_start(task_name)
        timer = TaskTimer()

        try:
            # Dynamically instantiate task
            task_instance = self.registry.create_task_instance(task_path)

            # Assemble task context with provenance
            task_inputs = {
                up_name: store.get_output(up_name)
                for up_name in upstream_names
            }
            context = TaskContext(
                configs=config.to_dict(),
                runtime_params=config.get_step_runtime_params(task_name),
                task_inputs=task_inputs,
            )

            # Execute task
            with timer:
                raw_output = task_instance.execute(context)

            # Normalize output
            output: Dict[str, Any]
            if raw_output is None:
                output = {}
            elif isinstance(raw_output, dict):
                output = raw_output
            else:
                output = {"result": raw_output}

            logger.log_task_success(task_name, timer.duration)
            return TaskExecutionResult(
                task_name=task_name,
                task_class=task_path,
                status=TaskStatus.SUCCESS,
                duration=timer.duration,
                output=output,
            )

        except Exception as e:
            timer.end_time = time.perf_counter()
            duration = max(0.0, timer.end_time - timer.start_time)
            error_msg = f"{type(e).__name__}: {str(e)}"
            logger.log_task_failed(task_name, duration, error_msg)

            return TaskExecutionResult(
                task_name=task_name,
                task_class=task_path,
                status=TaskStatus.FAILED,
                duration=duration,
                error=error_msg,
            )

    def _check_skips(self, dag: DAG, store: ExecutionContextStore) -> None:
        """Scan pending tasks and cascade skip for any with failed/skipped upstreams."""
        changed = True
        while changed:
            changed = False
            for name, node in dag.nodes.items():
                if store.get_status(name) == TaskStatus.PENDING:
                    skip_reason = store.should_skip(name, node.upstream)
                    if skip_reason:
                        logger.log_task_skipped(name, skip_reason)
                        res = TaskExecutionResult(
                            task_name=name,
                            task_class=node.task_path,
                            status=TaskStatus.SKIPPED,
                            skip_reason=skip_reason,
                        )
                        store.record_result(res)
                        changed = True
