#!/usr/bin/env python3
"""
Enhanced Episode Processor for Graphiti MCP Server
Integrates with background processing system for improved performance
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass

from background_processor import (
    BackgroundProcessor, 
    BackgroundTask, 
    TaskPriority, 
    TaskStatus,
    get_background_processor
)

logger = logging.getLogger(__name__)


@dataclass
class EpisodeProcessingConfig:
    """Configuration for episode processing"""
    batch_size: int = 5
    max_concurrent_batches: int = 3
    retry_attempts: int = 3
    timeout_seconds: int = 300
    enable_priority_processing: bool = True
    enable_batch_processing: bool = True


class EpisodeBatch:
    """Represents a batch of episodes to be processed together"""
    
    def __init__(self, batch_id: str, episodes: List[Dict[str, Any]], group_id: str):
        self.batch_id = batch_id
        self.episodes = episodes
        self.group_id = group_id
        self.created_at = datetime.now(timezone.utc)
        self.status = "pending"
        self.processed_count = 0
        self.error_count = 0


class EnhancedEpisodeProcessor:
    """Enhanced episode processor with background processing capabilities"""
    
    def __init__(self, config: EpisodeProcessingConfig = None):
        self.config = config or EpisodeProcessingConfig()
        self.background_processor = get_background_processor()
        self.pending_episodes: Dict[str, List[Dict[str, Any]]] = {}
        self.batch_counter = 0
        self.processing_stats = {
            "total_episodes": 0,
            "processed_episodes": 0,
            "failed_episodes": 0,
            "batches_processed": 0,
            "start_time": None
        }
    
    async def queue_episode(self, episode_data: Dict[str, Any], group_id: str, 
                          priority: TaskPriority = TaskPriority.NORMAL) -> str:
        """Queue a single episode for background processing"""
        if not self.background_processor:
            raise Exception("Background processor not initialized")
        
        # Add to pending episodes for batching
        if group_id not in self.pending_episodes:
            self.pending_episodes[group_id] = []
        
        self.pending_episodes[group_id].append(episode_data)
        self.processing_stats["total_episodes"] += 1
        
        # Check if we should process a batch
        if len(self.pending_episodes[group_id]) >= self.config.batch_size:
            await self._process_batch(group_id, priority)
        
        return f"Episode queued for group {group_id}"
    
    async def queue_episode_immediate(self, episode_data: Dict[str, Any], group_id: str,
                                    priority: TaskPriority = TaskPriority.HIGH) -> str:
        """Queue a single episode for immediate processing (high priority)"""
        if not self.background_processor:
            raise Exception("Background processor not initialized")
        
        # Create a single-episode batch for immediate processing
        batch_id = f"immediate-{self.batch_counter}"
        self.batch_counter += 1
        
        batch = EpisodeBatch(batch_id, [episode_data], group_id)
        
        # Queue the batch processing task
        task_id = await self.background_processor.add_task(
            name=f"Process episode batch {batch_id}",
            callback=self._process_episode_batch,
            priority=priority,
            task_data={
                "batch_id": batch_id,
                "episodes": [episode_data],
                "group_id": group_id
            }
        )
        
        self.processing_stats["total_episodes"] += 1
        return f"Episode queued for immediate processing (Task ID: {task_id})"
    
    async def _process_batch(self, group_id: str, priority: TaskPriority):
        """Process a batch of episodes for a group"""
        if group_id not in self.pending_episodes or not self.pending_episodes[group_id]:
            return
        
        # Create batch
        episodes = self.pending_episodes[group_id][:self.config.batch_size]
        self.pending_episodes[group_id] = self.pending_episodes[group_id][self.config.batch_size:]
        
        batch_id = f"batch-{self.batch_counter}-{group_id}"
        self.batch_counter += 1
        
        # Queue batch processing
        task_id = await self.background_processor.add_task(
            name=f"Process episode batch {batch_id}",
            callback=self._process_episode_batch,
            priority=priority,
            task_data={
                "batch_id": batch_id,
                "episodes": episodes,
                "group_id": group_id
            }
        )
        
        logger.info(f"Queued batch {batch_id} with {len(episodes)} episodes (Task ID: {task_id})")
    
    async def _process_episode_batch(self, batch_id: str, episodes: List[Dict[str, Any]], group_id: str):
        """Process a batch of episodes (background task callback)"""
        logger.info(f"Processing batch {batch_id} with {len(episodes)} episodes for group {group_id}")
        
        batch_stats = {
            "processed": 0,
            "failed": 0,
            "start_time": datetime.now(timezone.utc)
        }
        
        try:
            # Process episodes in parallel within the batch
            tasks = []
            for episode_data in episodes:
                task = asyncio.create_task(self._process_single_episode(episode_data, group_id))
                tasks.append(task)
            
            # Wait for all episodes in the batch to complete
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Count results
            for result in results:
                if isinstance(result, Exception):
                    batch_stats["failed"] += 1
                    logger.error(f"Episode processing failed: {result}")
                else:
                    batch_stats["processed"] += 1
            
            # Update statistics
            self.processing_stats["processed_episodes"] += batch_stats["processed"]
            self.processing_stats["failed_episodes"] += batch_stats["failed"]
            self.processing_stats["batches_processed"] += 1
            
            processing_time = (datetime.now(timezone.utc) - batch_stats["start_time"]).total_seconds()
            logger.info(f"Batch {batch_id} completed: {batch_stats['processed']} processed, "
                       f"{batch_stats['failed']} failed in {processing_time:.2f}s")
            
        except Exception as e:
            logger.error(f"Error processing batch {batch_id}: {e}")
            batch_stats["failed"] = len(episodes)
            self.processing_stats["failed_episodes"] += batch_stats["failed"]
    
    async def _process_single_episode(self, episode_data: Dict[str, Any], group_id: str) -> bool:
        """Process a single episode (placeholder for actual Graphiti processing)"""
        try:
            # Simulate episode processing
            await asyncio.sleep(0.1)  # Simulate work
            
            # Here you would integrate with the actual Graphiti client
            # For now, we'll just log the processing
            episode_name = episode_data.get("name", "Unknown")
            logger.debug(f"Processed episode: {episode_name} for group: {group_id}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to process episode {episode_data.get('name', 'Unknown')}: {e}")
            return False
    
    async def flush_pending_episodes(self, group_id: Optional[str] = None):
        """Flush all pending episodes for processing"""
        if group_id:
            # Flush specific group
            if group_id in self.pending_episodes and self.pending_episodes[group_id]:
                await self._process_batch(group_id, TaskPriority.HIGH)
        else:
            # Flush all groups
            for gid in list(self.pending_episodes.keys()):
                if self.pending_episodes[gid]:
                    await self._process_batch(gid, TaskPriority.HIGH)
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """Get processing statistics"""
        if self.processing_stats["start_time"]:
            uptime = (datetime.now(timezone.utc) - self.processing_stats["start_time"]).total_seconds()
            self.processing_stats["uptime_seconds"] = uptime
        
        # Add pending episodes count
        pending_count = sum(len(episodes) for episodes in self.pending_episodes.values())
        self.processing_stats["pending_episodes"] = pending_count
        
        # Add background processor stats
        if self.background_processor:
            self.processing_stats["background_processor"] = self.background_processor.get_stats()
        
        return self.processing_stats
    
    def get_group_stats(self, group_id: str) -> Dict[str, Any]:
        """Get statistics for a specific group"""
        pending_count = len(self.pending_episodes.get(group_id, []))
        
        return {
            "group_id": group_id,
            "pending_episodes": pending_count,
            "total_episodes": self.processing_stats["total_episodes"],
            "processed_episodes": self.processing_stats["processed_episodes"],
            "failed_episodes": self.processing_stats["failed_episodes"]
        }


# Global enhanced episode processor instance
enhanced_processor: Optional[EnhancedEpisodeProcessor] = None


async def initialize_enhanced_processor(config: EpisodeProcessingConfig = None) -> EnhancedEpisodeProcessor:
    """Initialize the global enhanced episode processor"""
    global enhanced_processor
    
    if enhanced_processor is None:
        enhanced_processor = EnhancedEpisodeProcessor(config)
        enhanced_processor.processing_stats["start_time"] = datetime.now(timezone.utc)
        logger.info("Enhanced episode processor initialized")
    
    return enhanced_processor


def get_enhanced_processor() -> Optional[EnhancedEpisodeProcessor]:
    """Get the global enhanced episode processor instance"""
    return enhanced_processor
