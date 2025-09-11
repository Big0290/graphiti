#!/usr/bin/env python3
"""
Comprehensive System Integrity Test for Graphiti MCP Server
Tests all phases and components to ensure system integrity
"""

import asyncio
import logging
import sys
import os
from datetime import datetime, timezone
from typing import Dict, Any, List
import json

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import all components
from background_integration import (
    initialize_background_integration,
    shutdown_background_integration,
    get_integration_manager,
    queue_episode_background,
    queue_episode_immediate,
    get_background_stats
)
from phase2_integration import (
    get_phase2_integration_manager,
    process_episode_with_phase2,
    get_phase2_stats,
    enable_phase2_feature,
    disable_phase2_feature
)
from intelligent_content_analyzer import get_intelligent_analyzer
from knowledge_graph_updater import get_knowledge_graph_updater
from proactive_discovery import get_proactive_discovery_manager
from background_processor import TaskPriority

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SystemIntegrityTester:
    """Comprehensive system integrity tester"""
    
    def __init__(self):
        self.test_results = {
            'total_tests': 0,
            'passed_tests': 0,
            'failed_tests': 0,
            'component_tests': {},
            'integration_tests': {},
            'performance_tests': {},
            'error_handling_tests': {},
            'start_time': datetime.now(timezone.utc)
        }
        self.test_data = self._create_test_data()
    
    def _create_test_data(self) -> List[Dict[str, Any]]:
        """Create comprehensive test data"""
        return [
            {
                "name": "System Integration Test Episode 1",
                "content": """
                This is a comprehensive test of the Graphiti MCP server system.
                We are testing background processing, intelligent content analysis,
                knowledge graph updates, and proactive discovery.
                
                Key components being tested:
                - Background task queue management
                - Entity extraction and analysis
                - Knowledge graph real-time updates
                - Proactive content discovery
                - Phase 1 and Phase 2 integration
                
                Technical details:
                - Python programming language
                - Asyncio for asynchronous processing
                - Docker containerization
                - Neo4j graph database
                - OpenAI API integration
                """,
                "content_type": "system_test",
                "group_id": "system-integrity-test",
                "source": "integrity_test",
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "name": "Performance Test Episode 2",
                "content": """
                Performance testing for the Graphiti MCP server system.
                Testing high-volume processing, concurrent operations,
                and system stability under load.
                
                Performance metrics:
                - Processing speed: episodes per second
                - Memory usage: RAM consumption
                - CPU utilization: processor load
                - Response time: latency measurements
                
                Load testing scenarios:
                - Batch processing: multiple episodes
                - Concurrent processing: parallel operations
                - Stress testing: high volume data
                - Endurance testing: long-running operations
                """,
                "content_type": "performance_test",
                "group_id": "system-integrity-test",
                "source": "integrity_test",
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "name": "Error Handling Test Episode 3",
                "content": """
                Error handling and recovery testing for the system.
                Testing various error conditions and recovery mechanisms.
                
                Error scenarios:
                - Invalid content: malformed data
                - Network errors: connection failures
                - Resource exhaustion: memory/CPU limits
                - Timeout conditions: long-running operations
                
                Recovery mechanisms:
                - Automatic retry: failed operations
                - Graceful degradation: partial failures
                - Error isolation: preventing cascading failures
                - Logging and monitoring: error tracking
                """,
                "content_type": "error_test",
                "group_id": "system-integrity-test",
                "source": "integrity_test",
                "created_at": datetime.now(timezone.utc).isoformat()
            }
        ]
    
    async def run_comprehensive_test(self):
        """Run comprehensive system integrity test"""
        print("🔍 Starting Comprehensive System Integrity Test")
        print("=" * 80)
        
        try:
            # Initialize system
            await self._initialize_system()
            
            # Run component tests
            await self._test_individual_components()
            
            # Run integration tests
            await self._test_component_integration()
            
            # Run end-to-end tests
            await self._test_end_to_end_workflow()
            
            # Run performance tests
            await self._test_system_performance()
            
            # Run error handling tests
            await self._test_error_handling()
            
            # Generate final report
            await self._generate_integrity_report()
            
        except Exception as e:
            logger.error(f"System integrity test failed: {e}")
            self.test_results['failed_tests'] += 1
            print(f"❌ System integrity test failed: {e}")
        
        finally:
            # Cleanup
            await self._cleanup_system()
    
    async def _initialize_system(self):
        """Initialize the entire system"""
        print("\n🔧 Initializing System Components...")
        
        try:
            # Initialize background processing
            from background_integration import initialize_background_integration
            from enhanced_episode_processor import EpisodeProcessingConfig
            
            config = EpisodeProcessingConfig(
                batch_size=3,
                max_concurrent_batches=2,
                retry_attempts=3,
                timeout_seconds=60
            )
            
            await initialize_background_integration(
                max_workers=4,
                max_queue_size=100,
                episode_config=config
            )
            
            print("   ✅ Background processing initialized")
            self.test_results['component_tests']['background_processing'] = 'PASS'
            
        except Exception as e:
            print(f"   ❌ Background processing initialization failed: {e}")
            self.test_results['component_tests']['background_processing'] = 'FAIL'
            raise
    
    async def _test_individual_components(self):
        """Test individual components"""
        print("\n🧪 Testing Individual Components...")
        
        # Test 1: Background Processor
        await self._test_background_processor()
        
        # Test 2: Intelligent Content Analyzer
        await self._test_intelligent_analyzer()
        
        # Test 3: Knowledge Graph Updater
        await self._test_knowledge_graph_updater()
        
        # Test 4: Proactive Discovery Manager
        await self._test_proactive_discovery()
        
        # Test 5: Phase 2 Integration
        await self._test_phase2_integration()
    
    async def _test_background_processor(self):
        """Test background processor component"""
        print("   Testing Background Processor...")
        
        try:
            integration_manager = get_integration_manager()
            if not integration_manager:
                raise Exception("Integration manager not available")
            
            # Test basic functionality
            stats = integration_manager.get_integration_stats()
            assert stats['initialized'] == True, "Background processor not initialized"
            assert stats['background_processor_available'] == True, "Background processor not available"
            
            print("     ✅ Background processor component test passed")
            self.test_results['component_tests']['background_processor'] = 'PASS'
            
        except Exception as e:
            print(f"     ❌ Background processor test failed: {e}")
            self.test_results['component_tests']['background_processor'] = 'FAIL'
            self.test_results['failed_tests'] += 1
        
        self.test_results['total_tests'] += 1
    
    async def _test_intelligent_analyzer(self):
        """Test intelligent content analyzer component"""
        print("   Testing Intelligent Content Analyzer...")
        
        try:
            analyzer = get_intelligent_analyzer()
            
            # Test content analysis
            test_content = "Python is a programming language. Django is a web framework."
            analysis = await analyzer.analyze_content(test_content, "text")
            
            assert analysis is not None, "Content analysis returned None"
            assert len(analysis.entities) > 0, "No entities extracted"
            assert analysis.sentiment in ['positive', 'negative', 'neutral'], "Invalid sentiment"
            assert analysis.language is not None, "Language not detected"
            
            print("     ✅ Intelligent analyzer component test passed")
            self.test_results['component_tests']['intelligent_analyzer'] = 'PASS'
            
        except Exception as e:
            print(f"     ❌ Intelligent analyzer test failed: {e}")
            self.test_results['component_tests']['intelligent_analyzer'] = 'FAIL'
            self.test_results['failed_tests'] += 1
        
        self.test_results['total_tests'] += 1
    
    async def _test_knowledge_graph_updater(self):
        """Test knowledge graph updater component"""
        print("   Testing Knowledge Graph Updater...")
        
        try:
            kg_updater = get_knowledge_graph_updater()
            
            # Test basic functionality
            stats = await kg_updater.get_knowledge_graph_stats()
            assert 'total_entities' in stats, "Missing total_entities in stats"
            assert 'total_relationships' in stats, "Missing total_relationships in stats"
            assert 'pending_updates' in stats, "Missing pending_updates in stats"
            
            print("     ✅ Knowledge graph updater component test passed")
            self.test_results['component_tests']['knowledge_graph_updater'] = 'PASS'
            
        except Exception as e:
            print(f"     ❌ Knowledge graph updater test failed: {e}")
            self.test_results['component_tests']['knowledge_graph_updater'] = 'FAIL'
            self.test_results['failed_tests'] += 1
        
        self.test_results['total_tests'] += 1
    
    async def _test_proactive_discovery(self):
        """Test proactive discovery component"""
        print("   Testing Proactive Discovery Manager...")
        
        try:
            discovery_manager = get_proactive_discovery_manager()
            
            # Test basic functionality
            stats = await discovery_manager.get_discovery_stats()
            assert 'total_agents' in stats, "Missing total_agents in stats"
            assert 'enabled_agents' in stats, "Missing enabled_agents in stats"
            assert stats['total_agents'] > 0, "No discovery agents available"
            
            print("     ✅ Proactive discovery component test passed")
            self.test_results['component_tests']['proactive_discovery'] = 'PASS'
            
        except Exception as e:
            print(f"     ❌ Proactive discovery test failed: {e}")
            self.test_results['component_tests']['proactive_discovery'] = 'FAIL'
            self.test_results['failed_tests'] += 1
        
        self.test_results['total_tests'] += 1
    
    async def _test_phase2_integration(self):
        """Test Phase 2 integration component"""
        print("   Testing Phase 2 Integration...")
        
        try:
            phase2_manager = get_phase2_integration_manager()
            
            # Test basic functionality
            stats = await phase2_manager.get_phase2_stats()
            assert 'phase2_stats' in stats, "Missing phase2_stats"
            assert 'discovery_stats' in stats, "Missing discovery_stats"
            assert 'knowledge_graph_stats' in stats, "Missing knowledge_graph_stats"
            
            print("     ✅ Phase 2 integration component test passed")
            self.test_results['component_tests']['phase2_integration'] = 'PASS'
            
        except Exception as e:
            print(f"     ❌ Phase 2 integration test failed: {e}")
            self.test_results['component_tests']['phase2_integration'] = 'FAIL'
            self.test_results['failed_tests'] += 1
        
        self.test_results['total_tests'] += 1
    
    async def _test_component_integration(self):
        """Test integration between components"""
        print("\n🔗 Testing Component Integration...")
        
        # Test 1: Background Processing + Phase 2 Integration
        await self._test_background_phase2_integration()
        
        # Test 2: Content Analysis + Knowledge Graph Updates
        await self._test_analysis_knowledge_integration()
        
        # Test 3: Discovery + Knowledge Graph Integration
        await self._test_discovery_knowledge_integration()
    
    async def _test_background_phase2_integration(self):
        """Test background processing with Phase 2 integration"""
        print("   Testing Background + Phase 2 Integration...")
        
        try:
            # Queue episode with background processing
            episode_data = self.test_data[0]
            result = await queue_episode_background(episode_data, episode_data['group_id'], TaskPriority.HIGH)
            
            assert result is not None, "Background queuing failed"
            assert "queued" in result.lower(), "Unexpected queuing result"
            
            # Wait for processing
            await asyncio.sleep(2)
            
            # Check Phase 2 stats
            phase2_stats = await get_phase2_stats()
            assert phase2_stats['phase2_stats']['total_content_analyzed'] > 0, "No content analyzed"
            
            print("     ✅ Background + Phase 2 integration test passed")
            self.test_results['integration_tests']['background_phase2'] = 'PASS'
            
        except Exception as e:
            print(f"     ❌ Background + Phase 2 integration test failed: {e}")
            self.test_results['integration_tests']['background_phase2'] = 'FAIL'
            self.test_results['failed_tests'] += 1
        
        self.test_results['total_tests'] += 1
    
    async def _test_analysis_knowledge_integration(self):
        """Test content analysis with knowledge graph integration"""
        print("   Testing Analysis + Knowledge Graph Integration...")
        
        try:
            # Process episode with Phase 2
            episode_data = self.test_data[1]
            result = await process_episode_with_phase2(episode_data, episode_data['group_id'])
            
            assert result['status'] == 'success', f"Phase 2 processing failed: {result.get('error', 'Unknown error')}"
            assert result['content_analysis']['entities_count'] > 0, "No entities extracted"
            assert result['knowledge_updates'] > 0, "No knowledge updates made"
            
            print("     ✅ Analysis + Knowledge Graph integration test passed")
            self.test_results['integration_tests']['analysis_knowledge'] = 'PASS'
            
        except Exception as e:
            print(f"     ❌ Analysis + Knowledge Graph integration test failed: {e}")
            self.test_results['integration_tests']['analysis_knowledge'] = 'FAIL'
            self.test_results['failed_tests'] += 1
        
        self.test_results['total_tests'] += 1
    
    async def _test_discovery_knowledge_integration(self):
        """Test discovery with knowledge graph integration"""
        print("   Testing Discovery + Knowledge Graph Integration...")
        
        try:
            # Run discovery
            discovery_manager = get_proactive_discovery_manager()
            results = await discovery_manager.run_discovery("system-integrity-test", max_agents=2)
            
            assert len(results) > 0, "No discovery results"
            
            # Check that discovery agents are working
            total_suggestions = sum(
                len(r.content_suggestions) + len(r.entity_suggestions) + len(r.relationship_suggestions)
                for r in results
            )
            
            print(f"     ✅ Discovery + Knowledge Graph integration test passed ({total_suggestions} suggestions)")
            self.test_results['integration_tests']['discovery_knowledge'] = 'PASS'
            
        except Exception as e:
            print(f"     ❌ Discovery + Knowledge Graph integration test failed: {e}")
            self.test_results['integration_tests']['discovery_knowledge'] = 'FAIL'
            self.test_results['failed_tests'] += 1
        
        self.test_results['total_tests'] += 1
    
    async def _test_end_to_end_workflow(self):
        """Test complete end-to-end workflow"""
        print("\n🔄 Testing End-to-End Workflow...")
        
        try:
            # Test complete workflow: Episode -> Analysis -> Knowledge Graph -> Discovery
            episode_data = self.test_data[2]
            
            # Step 1: Queue episode for background processing
            queue_result = await queue_episode_background(episode_data, episode_data['group_id'], TaskPriority.NORMAL)
            assert "queued" in queue_result.lower(), "Episode queuing failed"
            
            # Step 2: Process with Phase 2 (immediate processing)
            phase2_result = await process_episode_with_phase2(episode_data, episode_data['group_id'])
            assert phase2_result['status'] == 'success', f"Phase 2 processing failed: {phase2_result.get('error', 'Unknown error')}"
            
            # Step 3: Verify knowledge graph updates
            kg_updater = get_knowledge_graph_updater()
            kg_stats = await kg_updater.get_knowledge_graph_stats()
            assert kg_stats['total_entities'] > 0, "No entities in knowledge graph"
            
            # Step 4: Run discovery
            discovery_manager = get_proactive_discovery_manager()
            discovery_results = await discovery_manager.run_discovery(episode_data['group_id'], max_agents=2)
            assert len(discovery_results) > 0, "No discovery results"
            
            print("     ✅ End-to-end workflow test passed")
            self.test_results['integration_tests']['end_to_end'] = 'PASS'
            
        except Exception as e:
            print(f"     ❌ End-to-end workflow test failed: {e}")
            self.test_results['integration_tests']['end_to_end'] = 'FAIL'
            self.test_results['failed_tests'] += 1
        
        self.test_results['total_tests'] += 1
    
    async def _test_system_performance(self):
        """Test system performance"""
        print("\n⚡ Testing System Performance...")
        
        try:
            # Test batch processing performance
            start_time = datetime.now(timezone.utc)
            
            # Process multiple episodes in batch
            batch_results = []
            for episode in self.test_data:
                result = await process_episode_with_phase2(episode, episode['group_id'])
                batch_results.append(result)
            
            end_time = datetime.now(timezone.utc)
            processing_time = (end_time - start_time).total_seconds()
            
            # Calculate performance metrics
            episodes_processed = len(batch_results)
            processing_rate = episodes_processed / processing_time if processing_time > 0 else 0
            
            print(f"     Processed {episodes_processed} episodes in {processing_time:.2f} seconds")
            print(f"     Processing rate: {processing_rate:.2f} episodes/second")
            
            # Performance assertions
            assert processing_rate > 0, "Processing rate should be positive"
            assert all(r['status'] == 'success' for r in batch_results), "Not all episodes processed successfully"
            
            print("     ✅ System performance test passed")
            self.test_results['performance_tests']['batch_processing'] = 'PASS'
            
        except Exception as e:
            print(f"     ❌ System performance test failed: {e}")
            self.test_results['performance_tests']['batch_processing'] = 'FAIL'
            self.test_results['failed_tests'] += 1
        
        self.test_results['total_tests'] += 1
    
    async def _test_error_handling(self):
        """Test error handling and recovery"""
        print("\n🛡️ Testing Error Handling...")
        
        try:
            # Test 1: Invalid content handling
            invalid_episode = {
                "name": "Invalid Test Episode",
                "content": "",  # Empty content
                "content_type": "text",
                "group_id": "error-test"
            }
            
            result = await process_episode_with_phase2(invalid_episode, "error-test")
            # Should handle gracefully, not crash
            assert result is not None, "System should handle invalid content gracefully"
            
            # Test 2: Feature disabling/enabling
            await disable_phase2_feature('content_analysis')
            await enable_phase2_feature('content_analysis')
            
            # Test 3: System recovery
            # Process normal episode after error conditions
            normal_episode = self.test_data[0]
            recovery_result = await process_episode_with_phase2(normal_episode, "recovery-test")
            assert recovery_result['status'] == 'success', "System should recover from error conditions"
            
            print("     ✅ Error handling test passed")
            self.test_results['error_handling_tests']['error_recovery'] = 'PASS'
            
        except Exception as e:
            print(f"     ❌ Error handling test failed: {e}")
            self.test_results['error_handling_tests']['error_recovery'] = 'FAIL'
            self.test_results['failed_tests'] += 1
        
        self.test_results['total_tests'] += 1
    
    async def _generate_integrity_report(self):
        """Generate comprehensive integrity report"""
        print("\n📊 Generating System Integrity Report...")
        
        # Calculate test results
        self.test_results['passed_tests'] = self.test_results['total_tests'] - self.test_results['failed_tests']
        success_rate = (self.test_results['passed_tests'] / self.test_results['total_tests']) * 100 if self.test_results['total_tests'] > 0 else 0
        
        # Calculate test duration
        test_duration = (datetime.now(timezone.utc) - self.test_results['start_time']).total_seconds()
        
        print("\n" + "=" * 80)
        print("📋 SYSTEM INTEGRITY REPORT")
        print("=" * 80)
        
        print(f"🕐 Test Duration: {test_duration:.2f} seconds")
        print(f"📊 Total Tests: {self.test_results['total_tests']}")
        print(f"✅ Passed: {self.test_results['passed_tests']}")
        print(f"❌ Failed: {self.test_results['failed_tests']}")
        print(f"📈 Success Rate: {success_rate:.1f}%")
        
        print("\n🔧 Component Test Results:")
        for component, result in self.test_results['component_tests'].items():
            status_icon = "✅" if result == 'PASS' else "❌"
            print(f"   {status_icon} {component.replace('_', ' ').title()}: {result}")
        
        print("\n🔗 Integration Test Results:")
        for integration, result in self.test_results['integration_tests'].items():
            status_icon = "✅" if result == 'PASS' else "❌"
            print(f"   {status_icon} {integration.replace('_', ' ').title()}: {result}")
        
        print("\n⚡ Performance Test Results:")
        for performance, result in self.test_results['performance_tests'].items():
            status_icon = "✅" if result == 'PASS' else "❌"
            print(f"   {status_icon} {performance.replace('_', ' ').title()}: {result}")
        
        print("\n🛡️ Error Handling Test Results:")
        for error_test, result in self.test_results['error_handling_tests'].items():
            status_icon = "✅" if result == 'PASS' else "❌"
            print(f"   {status_icon} {error_test.replace('_', ' ').title()}: {result}")
        
        # Overall system status
        if success_rate >= 90:
            print(f"\n🎉 SYSTEM INTEGRITY: EXCELLENT ({success_rate:.1f}%)")
            print("   All major components are working correctly!")
        elif success_rate >= 80:
            print(f"\n✅ SYSTEM INTEGRITY: GOOD ({success_rate:.1f}%)")
            print("   Most components are working correctly with minor issues.")
        elif success_rate >= 70:
            print(f"\n⚠️ SYSTEM INTEGRITY: FAIR ({success_rate:.1f}%)")
            print("   Some components have issues that need attention.")
        else:
            print(f"\n❌ SYSTEM INTEGRITY: POOR ({success_rate:.1f}%)")
            print("   Multiple components have significant issues.")
        
        print("\n🔍 Detailed Component Status:")
        
        # Get detailed stats from all components
        try:
            background_stats = get_background_stats()
            phase2_stats = await get_phase2_stats()
            
            print(f"   Background Processing: {background_stats.get('total_requests', 0)} requests processed")
            print(f"   Phase 2 Processing: {phase2_stats['phase2_stats']['total_content_analyzed']} content analyzed")
            print(f"   Entities Extracted: {phase2_stats['phase2_stats']['total_entities_extracted']}")
            print(f"   Knowledge Updates: {phase2_stats['phase2_stats']['total_knowledge_updates']}")
            print(f"   Discoveries Made: {phase2_stats['phase2_stats']['total_discoveries_made']}")
            
        except Exception as e:
            print(f"   ⚠️ Could not retrieve detailed stats: {e}")
        
        print("\n" + "=" * 80)
        
        if success_rate >= 80:
            print("🎉 SYSTEM INTEGRITY VERIFICATION: PASSED")
            print("   The Graphiti MCP server system is functioning correctly!")
        else:
            print("❌ SYSTEM INTEGRITY VERIFICATION: FAILED")
            print("   The system has issues that need to be addressed.")
    
    async def _cleanup_system(self):
        """Cleanup system after testing"""
        print("\n🧹 Cleaning up system...")
        
        try:
            await shutdown_background_integration()
            print("   ✅ System cleanup completed")
        except Exception as e:
            print(f"   ⚠️ Cleanup warning: {e}")


async def main():
    """Main test function"""
    tester = SystemIntegrityTester()
    await tester.run_comprehensive_test()


if __name__ == "__main__":
    asyncio.run(main())
