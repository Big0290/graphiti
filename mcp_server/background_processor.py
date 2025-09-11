#!/usr/bin/env python3
"""
Background Processing System for Graphiti MCP Server
Phase 1: Core Background Processing Implementation
"""

import asyncio
import logging
import time
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Union
from datetime import datetime, timezone
import uuid

logger = logging.getLogger(__name__)


class TaskPriority(Enum):
    """Priority levels for background tasks"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4


class TaskStatus(Enum):
    """Status of background tasks"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class BackgroundTask:
    """Represents a background task"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    priority: TaskPriority = TaskPriority.NORMAL
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    retry_count: int = 0
    max_retries: int = 3
    error_message: Optional[str] = None
    task_data: Dict[str, Any] = field(default_factory=dict)
    callback: Optional[Callable] = None


class BackgroundTaskQueue:
    """Priority-based task queue for background processing"""
    
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self._queues = {
            TaskPriority.URGENT: asyncio.Queue(maxsize=max_size // 4),
            TaskPriority.HIGH: asyncio.Queue(maxsize=max_size // 4),
            TaskPriority.NORMAL: asyncio.Queue(maxsize=max_size // 2),
            TaskPriority.LOW: asyncio.Queue(maxsize=max_size // 4)
        }
        self._tasks: Dict[str, BackgroundTask] = {}
        self._lock = asyncio.Lock()
    
    async def add_task(self, task: BackgroundTask) -> bool:
        """Add a task to the appropriate priority queue"""
        async with self._lock:
            if len(self._tasks) >= self.max_size:
                logger.warning(f"Task queue is full, rejecting task: {task.name}")
                return False
            
            self._tasks[task.id] = task
            queue = self._queues[task.priority]
            
            try:
                await queue.put(task)
                logger.debug(f"Added task {task.name} with priority {task.priority.name}")
                return True
            except asyncio.QueueFull:
                logger.error(f"Priority queue {task.priority.name} is full")
                return False
    
    async def get_next_task(self) -> Optional[BackgroundTask]:
        """Get the next highest priority task"""
        # Check queues in priority order
        for priority in [TaskPriority.URGENT, TaskPriority.HIGH, TaskPriority.NORMAL, TaskPriority.LOW]:
            queue = self._queues[priority]
            try:
                task = queue.get_nowait()
                return task
            except asyncio.QueueEmpty:
                continue
        
        return None
    
    async def get_task(self, timeout: float = 1.0) -> Optional[BackgroundTask]:
        """Get the next task, waiting if necessary"""
        # Try to get a task immediately
        task = await self.get_next_task()
        if task:
            return task
        
        # Wait for any queue to have a task
        tasks = []
        for queue in self._queues.values():
            tasks.append(asyncio.create_task(queue.get()))
        
        try:
            done, pending = await asyncio.wait(tasks, timeout=timeout, return_when=asyncio.FIRST_COMPLETED)
            
            if done:
                # Get the first completed task
                task = await done.pop()
                # Cancel remaining tasks
                for task_coro in pending:
                    task_coro.cancel()
                return task
            else:
                # Cancel all tasks if timeout
                for task_coro in pending:
                    task_coro.cancel()
                return None
        except Exception as e:
            logger.error(f"Error waiting for task: {e}")
            return None
    
    def get_task_status(self, task_id: str) -> Optional[TaskStatus]:
        """Get the status of a specific task"""
        task = self._tasks.get(task_id)
        return task.status if task else None
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get statistics about the task queues"""
        stats = {
            "total_tasks": len(self._tasks),
            "queues": {},
            "status_counts": defaultdict(int)
        }
        
        for priority, queue in self._queues.items():
            stats["queues"][priority.name] = {
                "size": queue.qsize(),
                "max_size": queue.maxsize
            }
        
        for task in self._tasks.values():
            stats["status_counts"][task.status.value] += 1
        
        return stats


class BackgroundWorker:
    """Worker that processes background tasks"""
    
    def __init__(self, worker_id: str, task_queue: BackgroundTaskQueue):
        self.worker_id = worker_id
        self.task_queue = task_queue
        self.running = False
        self.current_task: Optional[BackgroundTask] = None
        self.processed_count = 0
        self.error_count = 0
    
    async def start(self):
        """Start the worker"""
        self.running = True
        logger.info(f"Background worker {self.worker_id} started")
        
        while self.running:
            try:
                # Get next task
                task = await self.task_queue.get_task(timeout=5.0)
                if not task:
                    continue
                
                self.current_task = task
                await self._process_task(task)
                
            except asyncio.CancelledError:
                logger.info(f"Worker {self.worker_id} cancelled")
                break
            except Exception as e:
                logger.error(f"Unexpected error in worker {self.worker_id}: {e}")
                self.error_count += 1
                await asyncio.sleep(1)  # Brief pause before continuing
    
    async def stop(self):
        """Stop the worker"""
        self.running = False
        logger.info(f"Background worker {self.worker_id} stopped")
    
    async def _process_task(self, task: BackgroundTask):
        """Process a single task"""
        try:
            # Update task status
            task.status = TaskStatus.PROCESSING
            task.started_at = datetime.now(timezone.utc)
            
            logger.info(f"Worker {self.worker_id} processing task: {task.name}")
            
            # Execute the task callback if provided
            if task.callback:
                await self._execute_callback(task)
            else:
                # Default processing - just log
                await asyncio.sleep(0.1)  # Simulate work
            
            # Mark as completed
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now(timezone.utc)
            self.processed_count += 1
            
            logger.info(f"Worker {self.worker_id} completed task: {task.name}")
            
        except Exception as e:
            # Handle task failure
            task.status = TaskStatus.FAILED
            task.error_message = str(e)
            task.retry_count += 1
            self.error_count += 1
            
            logger.error(f"Worker {self.worker_id} failed task {task.name}: {e}")
            
            # Retry if under limit
            if task.retry_count < task.max_retries:
                task.status = TaskStatus.PENDING
                await self.task_queue.add_task(task)
                logger.info(f"Retrying task {task.name} (attempt {task.retry_count + 1})")
    
    async def _execute_callback(self, task: BackgroundTask):
        """Execute the task callback function"""
        if asyncio.iscoroutinefunction(task.callback):
            await task.callback(**task.task_data)
        else:
            task.callback(**task.task_data)


class BackgroundProcessor:
    """Main background processing coordinator"""
    
    def __init__(self, max_workers: int = 4, max_queue_size: int = 1000):
        self.max_workers = max_workers
        self.task_queue = BackgroundTaskQueue(max_queue_size)
        self.workers: List[BackgroundWorker] = []
        self.worker_tasks: List[asyncio.Task] = []
        self.running = False
        self.stats = {
            "total_processed": 0,
            "total_failed": 0,
            "start_time": None,
            "uptime": 0
        }
    
    async def start(self):
        """Start the background processor with worker pool"""
        if self.running:
            logger.warning("Background processor is already running")
            return
        
        self.running = True
        self.stats["start_time"] = datetime.now(timezone.utc)
        
        # Create and start workers
        for i in range(self.max_workers):
            worker = BackgroundWorker(f"worker-{i+1}", self.task_queue)
            self.workers.append(worker)
            task = asyncio.create_task(worker.start())
            self.worker_tasks.append(task)
        
        logger.info(f"Background processor started with {self.max_workers} workers")
    
    async def stop(self):
        """Stop the background processor and all workers"""
        if not self.running:
            return
        
        self.running = False
        
        # Stop all workers
        for worker in self.workers:
            await worker.stop()
        
        # Cancel all worker tasks
        for task in self.worker_tasks:
            task.cancel()
        
        # Wait for tasks to complete
        await asyncio.gather(*self.worker_tasks, return_exceptions=True)
        
        self.workers.clear()
        self.worker_tasks.clear()
        
        logger.info("Background processor stopped")
    
    async def add_task(self, name: str, callback: Optional[Callable] = None, 
                      priority: TaskPriority = TaskPriority.NORMAL,
                      task_data: Optional[Dict[str, Any]] = None,
                      max_retries: int = 3) -> str:
        """Add a new background task"""
        task = BackgroundTask(
            name=name,
            priority=priority,
            callback=callback,
            task_data=task_data or {},
            max_retries=max_retries
        )
        
        success = await self.task_queue.add_task(task)
        if success:
            logger.info(f"Added background task: {name} (ID: {task.id})")
            return task.id
        else:
            raise Exception(f"Failed to add task: {name}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get processing statistics"""
        if self.stats["start_time"]:
            self.stats["uptime"] = (datetime.now(timezone.utc) - self.stats["start_time"]).total_seconds()
        
        # Aggregate worker stats
        total_processed = sum(worker.processed_count for worker in self.workers)
        total_errors = sum(worker.error_count for worker in self.workers)
        
        stats = {
            **self.stats,
            "total_processed": total_processed,
            "total_failed": total_errors,
            "active_workers": len([w for w in self.workers if w.running]),
            "queue_stats": self.task_queue.get_queue_stats()
        }
        
        return stats
    
    def get_task_status(self, task_id: str) -> Optional[TaskStatus]:
        """Get the status of a specific task"""
        return self.task_queue.get_task_status(task_id)


# Global background processor instance
background_processor: Optional[BackgroundProcessor] = None


async def initialize_background_processor(max_workers: int = 4, max_queue_size: int = 1000):
    """Initialize the global background processor"""
    global background_processor
    
    if background_processor is None:
        background_processor = BackgroundProcessor(max_workers, max_queue_size)
        await background_processor.start()
        logger.info("Background processor initialized")
    else:
        logger.warning("Background processor already initialized")


async def shutdown_background_processor():
    """Shutdown the global background processor"""
    global background_processor
    
    if background_processor:
        await background_processor.stop()
        background_processor = None
        logger.info("Background processor shutdown")


def get_background_processor() -> Optional[BackgroundProcessor]:
    """Get the global background processor instance"""
    return background_processor
