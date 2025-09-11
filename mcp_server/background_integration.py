#!/usr/bin/env python3
"""
Background Processing Integration for Graphiti MCP Server
Integrates background processing with existing MCP server functionality
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional, Union
from datetime import datetime, timezone

from background_processor import (
    initialize_background_processor,
    shutdown_background_processor,
    get_background_processor,
    TaskPriority
)
from enhanced_episode_processor import (
    initialize_enhanced_processor,
    get_enhanced_processor,
    EpisodeProcessingConfig
)

logger = logging.getLogger(__name__)


class BackgroundIntegrationManager:
    """Manages integration between background processing and MCP server"""
    
    def __init__(self):
        self.background_processor = None
        self.enhanced_processor = None
        self.initialized = False
        self.integration_stats = {
            "start_time": None,
            "total_requests": 0,
            "background_requests": 0,
            "immediate_requests": 0,
            "errors": 0
        }
    
    async def initialize(self, max_workers: int = 4, max_queue_size: int = 1000,
                        episode_config: EpisodeProcessingConfig = None):
        """Initialize background processing integration"""
        if self.initialized:
            logger.warning("Background integration already initialized")
            return
        
        try:
            # Initialize background processor
            await initialize_background_processor(max_workers, max_queue_size)
            self.background_processor = get_background_processor()
            
            # Initialize enhanced episode processor
            self.enhanced_processor = await initialize_enhanced_processor(episode_config)
            
            self.initialized = True
            self.integration_stats["start_time"] = datetime.now(timezone.utc)
            
            logger.info("Background processing integration initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize background integration: {e}")
            raise
    
    async def shutdown(self):
        """Shutdown background processing integration"""
        if not self.initialized:
            return
        
        try:
            # Flush any pending episodes
            if self.enhanced_processor:
                await self.enhanced_processor.flush_pending_episodes()
            
            # Shutdown background processor
            await shutdown_background_processor()
            
            self.initialized = False
            logger.info("Background processing integration shutdown")
            
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
    
    async def queue_episode_background(self, episode_data: Dict[str, Any], group_id: str,
                                     priority: TaskPriority = TaskPriority.NORMAL) -> str:
        """Queue an episode for background processing"""
        if not self.initialized:
            raise Exception("Background integration not initialized")
        
        try:
            self.integration_stats["total_requests"] += 1
            self.integration_stats["background_requests"] += 1
            
            result = await self.enhanced_processor.queue_episode(episode_data, group_id, priority)
            return result
            
        except Exception as e:
            self.integration_stats["errors"] += 1
            logger.error(f"Error queuing episode for background processing: {e}")
            raise
    
    async def queue_episode_immediate(self, episode_data: Dict[str, Any], group_id: str) -> str:
        """Queue an episode for immediate processing"""
        if not self.initialized:
            raise Exception("Background integration not initialized")
        
        try:
            self.integration_stats["total_requests"] += 1
            self.integration_stats["immediate_requests"] += 1
            
            result = await self.enhanced_processor.queue_episode_immediate(episode_data, group_id)
            return result
            
        except Exception as e:
            self.integration_stats["errors"] += 1
            logger.error(f"Error queuing episode for immediate processing: {e}")
            raise
    
    async def add_custom_background_task(self, name: str, callback, task_data: Dict[str, Any] = None,
                                       priority: TaskPriority = TaskPriority.NORMAL) -> str:
        """Add a custom background task"""
        if not self.initialized:
            raise Exception("Background integration not initialized")
        
        try:
            task_id = await self.background_processor.add_task(
                name=name,
                callback=callback,
                priority=priority,
                task_data=task_data or {}
            )
            return task_id
            
        except Exception as e:
            self.integration_stats["errors"] += 1
            logger.error(f"Error adding custom background task: {e}")
            raise
    
    def get_integration_stats(self) -> Dict[str, Any]:
        """Get integration statistics"""
        stats = {
            **self.integration_stats,
            "initialized": self.initialized,
            "background_processor_available": self.background_processor is not None,
            "enhanced_processor_available": self.enhanced_processor is not None
        }
        
        if self.initialized and self.background_processor:
            stats["background_processor_stats"] = self.background_processor.get_stats()
        
        if self.enhanced_processor:
            stats["enhanced_processor_stats"] = self.enhanced_processor.get_processing_stats()
        
        return stats
    
    def get_group_processing_stats(self, group_id: str) -> Dict[str, Any]:
        """Get processing statistics for a specific group"""
        if not self.enhanced_processor:
            return {"error": "Enhanced processor not available"}
        
        return self.enhanced_processor.get_group_stats(group_id)
    
    async def flush_group_episodes(self, group_id: str):
        """Flush all pending episodes for a specific group"""
        if not self.enhanced_processor:
            raise Exception("Enhanced processor not available")
        
        await self.enhanced_processor.flush_pending_episodes(group_id)
    
    async def get_task_status(self, task_id: str) -> Optional[str]:
        """Get the status of a background task"""
        if not self.background_processor:
            return None
        
        status = self.background_processor.get_task_status(task_id)
        return status.value if status else None


# Global integration manager instance
integration_manager: Optional[BackgroundIntegrationManager] = None


async def initialize_background_integration(max_workers: int = 4, max_queue_size: int = 1000,
                                          episode_config: EpisodeProcessingConfig = None) -> BackgroundIntegrationManager:
    """Initialize the global background integration manager"""
    global integration_manager
    
    if integration_manager is None:
        integration_manager = BackgroundIntegrationManager()
        await integration_manager.initialize(max_workers, max_queue_size, episode_config)
        logger.info("Background integration manager initialized")
    
    return integration_manager


async def shutdown_background_integration():
    """Shutdown the global background integration manager"""
    global integration_manager
    
    if integration_manager:
        await integration_manager.shutdown()
        integration_manager = None
        logger.info("Background integration manager shutdown")


def get_integration_manager() -> Optional[BackgroundIntegrationManager]:
    """Get the global background integration manager instance"""
    return integration_manager


# Convenience functions for easy integration
async def queue_episode_background(episode_data: Dict[str, Any], group_id: str,
                                 priority: TaskPriority = TaskPriority.NORMAL) -> str:
    """Queue an episode for background processing"""
    manager = get_integration_manager()
    if not manager:
        raise Exception("Background integration not initialized")
    
    return await manager.queue_episode_background(episode_data, group_id, priority)


async def queue_episode_immediate(episode_data: Dict[str, Any], group_id: str) -> str:
    """Queue an episode for immediate processing"""
    manager = get_integration_manager()
    if not manager:
        raise Exception("Background integration not initialized")
    
    return await manager.queue_episode_immediate(episode_data, group_id)


def get_background_stats() -> Dict[str, Any]:
    """Get background processing statistics"""
    manager = get_integration_manager()
    if not manager:
        return {"error": "Background integration not initialized"}
    
    return manager.get_integration_stats()
