import asyncio
import time
import logging
import uuid
from typing import Callable, Any, List, Dict, Optional
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)

class WorkflowStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    COMPENSATING = "compensating"

@dataclass
class WorkflowStep:
    name: str
    action: Callable
    compensation: Optional[Callable] = None
    retry_policy: Dict = field(default_factory=lambda: {'max_attempts': 3, 'base_delay': 1})
    timeout_seconds: int = 300 # 5 mins default

class DurableWorkflowEngine:
    """
    Temporal-inspired durable workflows
    - Fault tolerance
    - Automatic retries
    - Compensation (saga pattern)
    """

    def __init__(self):
        self.active_workflows = {}

    async def execute_workflow(
        self,
        workflow_id: str,
        steps: List[WorkflowStep],
        input_data: Dict
    ) -> Dict:
        """Execute workflow with saga pattern durability"""

        state = {
            'id': workflow_id,
            'status': WorkflowStatus.RUNNING,
            'current_step': 0,
            'input': input_data,
            'results': {},
            'start_time': time.time()
        }

        self.active_workflows[workflow_id] = state

        try:
            for i, step in enumerate(steps):
                state['current_step'] = i

                # Execute with retry logic
                result = await self._execute_step_with_retry(step, state)
                state['results'][step.name] = result

                logger.info(f"Workflow {workflow_id}: Step {step.name} completed.")

            state['status'] = WorkflowStatus.COMPLETED
            return state['results']

        except Exception as e:
            logger.error(f"Workflow {workflow_id} failed at step {steps[state['current_step']].name}: {e}")
            state['status'] = WorkflowStatus.FAILED
            state['error'] = str(e)

            # Trigger compensation (Saga Pattern)
            await self._compensate(workflow_id, steps, state)
            raise
        finally:
            if workflow_id in self.active_workflows:
                del self.active_workflows[workflow_id]

    async def _execute_step_with_retry(
        self,
        step: WorkflowStep,
        state: Dict
    ) -> Any:
        max_retries = step.retry_policy.get('max_attempts', 3)
        base_delay = step.retry_policy.get('base_delay', 1)

        for attempt in range(max_retries):
            try:
                # Wrap action in timeout
                return await asyncio.wait_for(
                    step.action(state),
                    timeout=step.timeout_seconds
                )
            except (asyncio.TimeoutError, Exception) as e:
                if attempt == max_retries - 1:
                    raise e

                delay = base_delay * (2 ** attempt)
                logger.warning(f"Step {step.name} attempt {attempt+1} failed: {e}. Retrying in {delay}s...")
                await asyncio.sleep(delay)

    async def _compensate(
        self,
        workflow_id: str,
        steps: List[WorkflowStep],
        state: Dict
    ):
        """Run compensation actions in reverse order for completed steps"""
        logger.info(f"Workflow {workflow_id}: Starting compensation...")
        state['status'] = WorkflowStatus.COMPENSATING

        # Compensate only steps that finished successfully
        for i in range(state['current_step'] - 1, -1, -1):
            step = steps[i]
            if step.compensation:
                try:
                    logger.info(f"Compensating step: {step.name}")
                    await step.compensation(state['results'].get(step.name))
                except Exception as e:
                    logger.error(f"Compensation failed for {step.name}: {e}")

# Singleton
_workflow_engine = None

def get_workflow_engine() -> DurableWorkflowEngine:
    global _workflow_engine
    if _workflow_engine is None:
        _workflow_engine = DurableWorkflowEngine()
    return _workflow_engine
