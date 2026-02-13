"""
Pipeline DAG Orchestrator
Self-optimizing inference pipeline with NetworkX
"""

import asyncio
import time
from typing import Dict, List, Any, Optional, Callable, Set
from dataclasses import dataclass, field
from datetime import datetime
import logging
import networkx as nx
import torch

logger = logging.getLogger(__name__)


@dataclass
class PipelineStage:
    """A stage in the inference pipeline"""
    name: str
    process_fn: Callable
    input_queues: List[str] = field(default_factory=list)
    output_queues: List[str] = field(default_factory=list)
    batch_size: int = 1
    max_latency_ms: float = 100.0
    parallel_workers: int = 1
    
    # Runtime metrics
    processed_count: int = 0
    avg_latency_ms: float = 0.0
    queue_depth: int = 0


@dataclass 
class PipelineData:
    """Data packet flowing through pipeline"""
    request_id: str
    data: Any
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamps: Dict[str, float] = field(default_factory=dict)
    stage_results: Dict[str, Any] = field(default_factory=dict)


class PipelineDAG:
    """
    Self-optimizing inference pipeline DAG with NetworkX
    Handles backpressure, auto-scaling, and intelligent routing
    """
    
    def __init__(self):
        # DAG structure
        self.graph = nx.DiGraph()
        self.stages: Dict[str, PipelineStage] = {}
        
        # Async queues between stages
        self.queues: Dict[str, asyncio.Queue] = {}
        
        # Stage workers
        self.workers: Dict[str, List[asyncio.Task]] = {}
        self._running = False
        
        # Metrics
        self.metrics = {
            'total_processed': 0,
            'pipeline_latency_ms': [],
            'backpressure_events': 0,
        }
        
        # Auto-scaling config
        self.scale_config = {
            'min_workers': 1,
            'max_workers': 8,
            'scale_up_threshold': 0.8,  # Queue depth > 80%
            'scale_down_threshold': 0.2,  # Queue depth < 20%
        }
        
        logger.info("🔄 Pipeline DAG initialized")
    
    def add_stage(
        self,
        name: str,
        process_fn: Callable,
        input_stages: List[str] = None,
        batch_size: int = 1,
        parallel_workers: int = 1
    ):
        """Add a stage to the pipeline"""
        
        # Add node to graph
        self.graph.add_node(name, stage=process_fn)
        self.stages[name] = PipelineStage(
            name=name,
            process_fn=process_fn,
            batch_size=batch_size,
            parallel_workers=parallel_workers
        )
        
        # Create queue for this stage
        queue_key = f"{name}_input"
        self.queues[queue_key] = asyncio.Queue(maxsize=100)
        
        # Add edges from input stages
        if input_stages:
            for input_stage in input_stages:
                self.graph.add_edge(input_stage, name)
                self.stages[name].input_queues.append(f"{input_stage}_output")
            self.stages[name].input_queues = [f"{s}_output" for s in input_stages]
        
        self.stages[name].output_queues = [f"{name}_output"]
        
        logger.debug(f"Added stage: {name} (batch={batch_size}, workers={parallel_workers})")
    
    def add_conditional_edge(
        self,
        from_stage: str,
        to_stage: str,
        condition: Callable[[PipelineData], bool]
    ):
        """Add conditional routing between stages"""
        self.graph.add_edge(from_stage, to_stage, condition=condition)
        logger.debug(f"Added conditional edge: {from_stage} -> {to_stage}")
    
    async def start(self):
        """Start all stage workers"""
        self._running = True
        
        # Start workers for each stage
        for stage_name, stage in self.stages.items():
            self.workers[stage_name] = []
            for i in range(stage.parallel_workers):
                task = asyncio.create_task(
                    self._stage_worker(stage_name, stage, worker_id=i)
                )
                self.workers[stage_name].append(task)
        
        # Start auto-scaling monitor
        asyncio.create_task(self._auto_scaling_loop())
        
        logger.info(f"🚀 Pipeline started with {len(self.stages)} stages")
    
    async def stop(self):
        """Stop all workers gracefully"""
        self._running = False
        
        # Cancel all workers
        for stage_workers in self.workers.values():
            for task in stage_workers:
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
        
        logger.info("⏹️  Pipeline stopped")
    
    async def submit(self, data: PipelineData, entry_stage: str = None) -> str:
        """Submit data to pipeline entry point"""
        
        # Find entry stage (first stage with no inputs)
        if entry_stage is None:
            entry_stage = self._get_entry_stage()
        
        # Add timestamp
        data.timestamps['submitted'] = time.time()
        
        # Put in entry queue
        queue_key = f"{entry_stage}_input"
        await self.queues[queue_key].put(data)
        
        return data.request_id
    
    async def _stage_worker(self, stage_name: str, stage: PipelineStage, worker_id: int):
        """Worker loop for a pipeline stage"""
        
        input_queue = self.queues.get(f"{stage_name}_input", asyncio.Queue())
        output_queue = self.queues.get(f"{stage_name}_output", asyncio.Queue())
        
        while self._running:
            try:
                # Collect batch
                batch = []
                deadline = time.time() + (stage.max_latency_ms / 1000)
                
                while len(batch) < stage.batch_size and time.time() < deadline:
                    try:
                        data = await asyncio.wait_for(
                            input_queue.get(),
                            timeout=0.01
                        )
                        batch.append(data)
                    except asyncio.TimeoutError:
                        break
                
                if batch:
                    # Process batch
                    start = time.perf_counter()
                    results = await self._process_batch(stage, batch)
                    latency_ms = (time.perf_counter() - start) * 1000
                    
                    # Update metrics
                    stage.processed_count += len(results)
                    stage.avg_latency_ms = (
                        (stage.avg_latency_ms * (stage.processed_count - len(results)) +
                         latency_ms * len(results)) / stage.processed_count
                    )
                    
                    # Route to next stages
                    for result in results:
                        result.timestamps[stage_name] = time.time()
                        await self._route_to_next_stages(stage_name, result)
                
            except Exception as e:
                logger.error(f"Stage {stage_name} worker {worker_id} error: {e}")
                await asyncio.sleep(0.1)
    
    async def _process_batch(self, stage: PipelineStage, batch: List[PipelineData]) -> List[PipelineData]:
        """Process a batch of data through a stage"""
        results = []
        
        for data in batch:
            try:
                # Call stage processing function
                result_data = await stage.process_fn(data.data, data.metadata)
                
                # Update data packet
                data.data = result_data
                data.stage_results[stage.name] = result_data
                results.append(data)
                
            except Exception as e:
                logger.error(f"Error processing {data.request_id} in {stage.name}: {e}")
                # Continue with other items
        
        return results
    
    async def _route_to_next_stages(self, current_stage: str, data: PipelineData):
        """Route data to next stage(s) based on graph edges"""
        
        successors = list(self.graph.successors(current_stage))
        
        for next_stage in successors:
            # Check for conditional routing
            edge_data = self.graph.get_edge_data(current_stage, next_stage)
            
            if edge_data and 'condition' in edge_data:
                # Evaluate condition
                condition_fn = edge_data['condition']
                if not condition_fn(data):
                    continue  # Skip this route
            
            # Route to queue
            queue_key = f"{next_stage}_input"
            if queue_key in self.queues:
                await self.queues[queue_key].put(data)
    
    async def _auto_scaling_loop(self):
        """Monitor and auto-scale workers based on queue depth"""
        
        while self._running:
            await asyncio.sleep(5)  # Check every 5 seconds
            
            for stage_name, stage in self.stages.items():
                queue_key = f"{stage_name}_input"
                queue = self.queues.get(queue_key)
                
                if not queue:
                    continue
                
                # Check queue depth
                queue_depth = queue.qsize()
                max_size = queue.maxsize if hasattr(queue, 'maxsize') else 100
                depth_ratio = queue_depth / max_size
                
                current_workers = len(self.workers.get(stage_name, []))
                
                # Scale up
                if depth_ratio > self.scale_config['scale_up_threshold']:
                    if current_workers < self.scale_config['max_workers']:
                        # Add worker
                        new_task = asyncio.create_task(
                            self._stage_worker(stage_name, stage, worker_id=current_workers)
                        )
                        self.workers[stage_name].append(new_task)
                        logger.info(f"⬆️  Scaled up {stage_name}: {current_workers} -> {current_workers + 1}")
                
                # Scale down
                elif depth_ratio < self.scale_config['scale_down_threshold']:
                    if current_workers > self.scale_config['min_workers']:
                        # Remove worker (cancel last one)
                        worker_to_remove = self.workers[stage_name].pop()
                        worker_to_remove.cancel()
                        logger.info(f"⬇️  Scaled down {stage_name}: {current_workers} -> {current_workers - 1}")
    
    def _get_entry_stage(self) -> str:
        """Find the entry stage (no predecessors)"""
        for node in self.graph.nodes():
            if self.graph.in_degree(node) == 0:
                return node
        return list(self.graph.nodes())[0]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get pipeline statistics"""
        stats = {
            'total_stages': len(self.stages),
            'total_processed': sum(s.processed_count for s in self.stages.values()),
            'stages': {},
            'graph_cycles': list(nx.simple_cycles(self.graph)),
        }
        
        for name, stage in self.stages.items():
            queue_key = f"{name}_input"
            queue = self.queues.get(queue_key)
            queue_depth = queue.qsize() if queue else 0
            
            stats['stages'][name] = {
                'processed': stage.processed_count,
                'avg_latency_ms': stage.avg_latency_ms,
                'queue_depth': queue_depth,
                'workers': len(self.workers.get(name, [])),
                'batch_size': stage.batch_size,
            }
        
        return stats
    
    def visualize(self) -> str:
        """Generate graph visualization description"""
        lines = ["Pipeline DAG Structure:"]
        lines.append(f"  Nodes: {list(self.graph.nodes())}")
        lines.append(f"  Edges: {list(self.graph.edges())}")
        
        for node in nx.topological_sort(self.graph):
            predecessors = list(self.graph.predecessors(node))
            successors = list(self.graph.successors(node))
            lines.append(f"  {node}: <- {predecessors} -> {successors}")
        
        return "\n".join(lines)


class VoiceForgePipeline(PipelineDAG):
    """
    Pre-configured VoiceForge inference pipeline
    Optimized for speech AI workflows
    """
    
    def __init__(self):
        super().__init__()
        self._build_voiceforge_pipeline()
    
    def _build_voiceforge_pipeline(self):
        """Build the standard VoiceForge processing pipeline"""
        
        # Stage 1: Audio Input
        self.add_stage(
            name="audio_input",
            process_fn=self._process_audio_input,
            batch_size=1,
            parallel_workers=2
        )
        
        # Stage 2: VAD (Voice Activity Detection)
        self.add_stage(
            name="vad",
            process_fn=self._process_vad,
            input_stages=["audio_input"],
            batch_size=4,
            parallel_workers=2
        )
        
        # Stage 3: STT (Speech-to-Text)
        self.add_stage(
            name="stt",
            process_fn=self._process_stt,
            input_stages=["vad"],
            batch_size=8,
            parallel_workers=4
        )
        
        # Stage 4: Parallel analysis branches
        # Branch A: Diarization
        self.add_stage(
            name="diarization",
            process_fn=self._process_diarization,
            input_stages=["stt"],
            batch_size=2,
            parallel_workers=2
        )
        
        # Branch B: Emotion Analysis
        self.add_stage(
            name="emotion",
            process_fn=self._process_emotion,
            input_stages=["stt"],
            batch_size=4,
            parallel_workers=2
        )
        
        # Branch C: NLP Analysis
        self.add_stage(
            name="nlp",
            process_fn=self._process_nlp,
            input_stages=["stt"],
            batch_size=4,
            parallel_workers=2
        )
        
        # Stage 5: LLM Agent (conditional - only if agent mode)
        self.add_stage(
            name="agent",
            process_fn=self._process_agent,
            input_stages=["stt", "emotion", "nlp"],
            batch_size=1,
            parallel_workers=2
        )
        
        # Add conditional routing to agent
        self.add_conditional_edge("stt", "agent", lambda d: d.metadata.get('agent_mode', False))
        
        # Stage 6: TTS Output (if needed)
        self.add_stage(
            name="tts",
            process_fn=self._process_tts,
            input_stages=["agent"],
            batch_size=2,
            parallel_workers=2
        )
        
        logger.info("🎙️ VoiceForge pipeline built with 7 stages")
    
    # Processing functions (stubs - would be implemented)
    async def _process_audio_input(self, data, metadata):
        return {"audio": data, "sample_rate": 16000}
    
    async def _process_vad(self, data, metadata):
        return {**data, "voice_segments": [(0.0, 5.0)]}
    
    async def _process_stt(self, data, metadata):
        return {**data, "transcript": "Hello world", "confidence": 0.95}
    
    async def _process_diarization(self, data, metadata):
        return {**data, "speakers": ["SPEAKER_1"]}
    
    async def _process_emotion(self, data, metadata):
        return {**data, "emotion": "happy", "confidence": 0.87}
    
    async def _process_nlp(self, data, metadata):
        return {**data, "keywords": ["hello", "world"], "summary": "Greeting"}
    
    async def _process_agent(self, data, metadata):
        return {**data, "agent_response": "How can I help?"}
    
    async def _process_tts(self, data, metadata):
        return {**data, "audio_output": b"audio_bytes"}


# Factory functions
def create_pipeline(pipeline_type: str = "standard") -> PipelineDAG:
    """Create a pipeline by type"""
    if pipeline_type == "voiceforge":
        return VoiceForgePipeline()
    return PipelineDAG()


# Singleton
_pipeline_instance: Optional[VoiceForgePipeline] = None


def get_voiceforge_pipeline() -> VoiceForgePipeline:
    """Get singleton VoiceForge pipeline"""
    global _pipeline_instance
    if _pipeline_instance is None:
        _pipeline_instance = VoiceForgePipeline()
    return _pipeline_instance
