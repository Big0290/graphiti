#!/usr/bin/env python3
"""
Data Visualization and Reporting System for Graphiti MCP Server
Phase 3: Charts, graphs, and comprehensive reporting capabilities
"""

import asyncio
import logging
from collections import defaultdict, Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional, Tuple, Union
import json
import math

logger = logging.getLogger(__name__)


@dataclass
class ChartData:
    """Represents chart data for visualization"""
    chart_type: str  # 'line', 'bar', 'pie', 'scatter', 'heatmap'
    title: str
    data: List[Dict[str, Any]]
    x_axis: str
    y_axis: str
    labels: List[str] = field(default_factory=list)
    colors: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ReportSection:
    """Represents a section of a report"""
    title: str
    content: str
    charts: List[ChartData] = field(default_factory=list)
    tables: List[Dict[str, Any]] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Report:
    """Represents a complete report"""
    report_id: str
    title: str
    description: str
    generated_at: datetime
    sections: List[ReportSection]
    summary: Dict[str, Any]
    metadata: Dict[str, Any] = field(default_factory=dict)


class ChartGenerator:
    """Generates various types of charts and visualizations"""
    
    def __init__(self):
        self.default_colors = [
            '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF',
            '#FF9F40', '#FF6384', '#C9CBCF', '#4BC0C0', '#FF6384'
        ]
    
    def generate_line_chart(self, data: List[Dict[str, Any]], x_field: str, y_field: str, 
                           title: str = "Line Chart") -> ChartData:
        """Generate a line chart"""
        chart_data = []
        labels = []
        
        for i, point in enumerate(data):
            chart_data.append({
                'x': point.get(x_field, i),
                'y': point.get(y_field, 0)
            })
            labels.append(str(point.get(x_field, i)))
        
        return ChartData(
            chart_type='line',
            title=title,
            data=chart_data,
            x_axis=x_field,
            y_axis=y_field,
            labels=labels,
            colors=self.default_colors[:1]
        )
    
    def generate_bar_chart(self, data: List[Dict[str, Any]], x_field: str, y_field: str,
                          title: str = "Bar Chart") -> ChartData:
        """Generate a bar chart"""
        chart_data = []
        labels = []
        
        for i, point in enumerate(data):
            chart_data.append({
                'x': point.get(x_field, f"Item {i}"),
                'y': point.get(y_field, 0)
            })
            labels.append(str(point.get(x_field, f"Item {i}")))
        
        return ChartData(
            chart_type='bar',
            title=title,
            data=chart_data,
            x_axis=x_field,
            y_axis=y_field,
            labels=labels,
            colors=self.default_colors
        )
    
    def generate_pie_chart(self, data: List[Dict[str, Any]], label_field: str, value_field: str,
                          title: str = "Pie Chart") -> ChartData:
        """Generate a pie chart"""
        chart_data = []
        labels = []
        
        for i, point in enumerate(data):
            chart_data.append({
                'label': point.get(label_field, f"Item {i}"),
                'value': point.get(value_field, 0)
            })
            labels.append(str(point.get(label_field, f"Item {i}")))
        
        return ChartData(
            chart_type='pie',
            title=title,
            data=chart_data,
            x_axis=label_field,
            y_axis=value_field,
            labels=labels,
            colors=self.default_colors
        )
    
    def generate_scatter_plot(self, data: List[Dict[str, Any]], x_field: str, y_field: str,
                             title: str = "Scatter Plot") -> ChartData:
        """Generate a scatter plot"""
        chart_data = []
        labels = []
        
        for i, point in enumerate(data):
            chart_data.append({
                'x': point.get(x_field, 0),
                'y': point.get(y_field, 0)
            })
            labels.append(f"Point {i}")
        
        return ChartData(
            chart_type='scatter',
            title=title,
            data=chart_data,
            x_axis=x_field,
            y_axis=y_field,
            labels=labels,
            colors=self.default_colors
        )
    
    def generate_heatmap(self, data: List[List[float]], labels: List[str], 
                        title: str = "Heatmap") -> ChartData:
        """Generate a heatmap"""
        chart_data = []
        
        for i, row in enumerate(data):
            for j, value in enumerate(row):
                chart_data.append({
                    'x': j,
                    'y': i,
                    'value': value,
                    'label': f"{labels[i] if i < len(labels) else f'Row {i}'} - {labels[j] if j < len(labels) else f'Col {j}'}"
                })
        
        return ChartData(
            chart_type='heatmap',
            title=title,
            data=chart_data,
            x_axis='x',
            y_axis='y',
            labels=labels,
            colors=self.default_colors
        )


class ReportGenerator:
    """Generates comprehensive reports with charts and analysis"""
    
    def __init__(self):
        self.chart_generator = ChartGenerator()
        self.report_templates = {}
        self._setup_default_templates()
    
    def _setup_default_templates(self):
        """Setup default report templates"""
        self.report_templates['system_overview'] = {
            'title': 'System Overview Report',
            'sections': ['performance', 'content_analysis', 'knowledge_graph', 'alerts']
        }
        
        self.report_templates['content_analysis'] = {
            'title': 'Content Analysis Report',
            'sections': ['trends', 'quality', 'entities', 'relationships']
        }
        
        self.report_templates['performance'] = {
            'title': 'Performance Report',
            'sections': ['metrics', 'trends', 'bottlenecks', 'recommendations']
        }
    
    async def generate_system_overview_report(self, analytics_data: Dict[str, Any], 
                                            monitoring_data: Dict[str, Any]) -> Report:
        """Generate system overview report"""
        report_id = f"system_overview_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        sections = []
        
        # Performance section
        performance_section = await self._generate_performance_section(monitoring_data)
        sections.append(performance_section)
        
        # Content analysis section
        content_section = await self._generate_content_analysis_section(analytics_data)
        sections.append(content_section)
        
        # Knowledge graph section
        kg_section = await self._generate_knowledge_graph_section(analytics_data)
        sections.append(kg_section)
        
        # Alerts section
        alerts_section = await self._generate_alerts_section(monitoring_data)
        sections.append(alerts_section)
        
        # Generate summary
        summary = await self._generate_report_summary(sections)
        
        return Report(
            report_id=report_id,
            title="System Overview Report",
            description="Comprehensive system overview with performance metrics and analysis",
            generated_at=datetime.now(timezone.utc),
            sections=sections,
            summary=summary,
            metadata={'template': 'system_overview', 'version': '1.0'}
        )
    
    async def _generate_performance_section(self, monitoring_data: Dict[str, Any]) -> ReportSection:
        """Generate performance section"""
        metrics = monitoring_data.get('metrics', {})
        
        # Create performance charts
        charts = []
        
        # CPU usage chart
        if 'cpu_usage' in metrics:
            cpu_data = [
                {'time': f"T{i}", 'usage': metrics['cpu_usage']['latest']}
                for i in range(10)
            ]
            cpu_chart = self.chart_generator.generate_line_chart(
                cpu_data, 'time', 'usage', 'CPU Usage Over Time'
            )
            charts.append(cpu_chart)
        
        # Memory usage chart
        if 'memory_usage' in metrics:
            memory_data = [
                {'time': f"T{i}", 'usage': metrics['memory_usage']['latest']}
                for i in range(10)
            ]
            memory_chart = self.chart_generator.generate_line_chart(
                memory_data, 'time', 'usage', 'Memory Usage Over Time'
            )
            charts.append(memory_chart)
        
        # Processing rate chart
        if 'processing_rate' in metrics:
            processing_data = [
                {'time': f"T{i}", 'rate': metrics['processing_rate']['latest']}
                for i in range(10)
            ]
            processing_chart = self.chart_generator.generate_line_chart(
                processing_data, 'time', 'rate', 'Processing Rate Over Time'
            )
            charts.append(processing_chart)
        
        # Performance metrics table
        performance_table = {
            'headers': ['Metric', 'Current', 'Average', 'Min', 'Max', 'Trend'],
            'rows': []
        }
        
        for metric_name, metric_data in metrics.items():
            performance_table['rows'].append([
                metric_name.replace('_', ' ').title(),
                f"{metric_data['latest']:.2f}",
                f"{metric_data['avg']:.2f}",
                f"{metric_data['min']:.2f}",
                f"{metric_data['max']:.2f}",
                metric_data.get('trend', 'stable')
            ])
        
        return ReportSection(
            title="System Performance",
            content="Current system performance metrics and trends",
            charts=charts,
            tables=[performance_table],
            metrics=metrics,
            metadata={'section_type': 'performance'}
        )
    
    async def _generate_content_analysis_section(self, analytics_data: Dict[str, Any]) -> ReportSection:
        """Generate content analysis section"""
        trends = analytics_data.get('trends', [])
        quality_insights = analytics_data.get('quality_insights', [])
        
        charts = []
        
        # Content volume trend
        if trends:
            volume_trend = next((t for t in trends if t['metric_name'] == 'content_volume'), None)
            if volume_trend:
                volume_data = [
                    {'time': f"T{i}", 'volume': point}
                    for i, point in enumerate(volume_trend['data_points'])
                ]
                volume_chart = self.chart_generator.generate_line_chart(
                    volume_data, 'time', 'volume', 'Content Volume Trend'
                )
                charts.append(volume_chart)
        
        # Entity density trend
        entity_trend = next((t for t in trends if t['metric_name'] == 'entity_density'), None)
        if entity_trend:
            entity_data = [
                {'time': f"T{i}", 'density': point}
                for i, point in enumerate(entity_trend['data_points'])
            ]
            entity_chart = self.chart_generator.generate_line_chart(
                entity_data, 'time', 'density', 'Entity Density Trend'
            )
            charts.append(entity_chart)
        
        # Quality insights summary
        quality_table = {
            'headers': ['Insight Type', 'Title', 'Impact', 'Confidence'],
            'rows': []
        }
        
        for insight in quality_insights:
            quality_table['rows'].append([
                insight['insight_type'].replace('_', ' ').title(),
                insight['title'],
                insight['impact'].title(),
                f"{insight['confidence']:.2f}"
            ])
        
        return ReportSection(
            title="Content Analysis",
            content="Content analysis trends and quality insights",
            charts=charts,
            tables=[quality_table],
            metrics={'trends_count': len(trends), 'insights_count': len(quality_insights)},
            metadata={'section_type': 'content_analysis'}
        )
    
    async def _generate_knowledge_graph_section(self, analytics_data: Dict[str, Any]) -> ReportSection:
        """Generate knowledge graph section"""
        entity_metrics = analytics_data.get('entity_metrics', {})
        
        charts = []
        
        # Entity types distribution
        if 'entity_types' in entity_metrics:
            entity_types_data = [
                {'type': entity_type, 'count': count}
                for entity_type, count in entity_metrics['entity_types'].items()
            ]
            entity_types_chart = self.chart_generator.generate_pie_chart(
                entity_types_data, 'type', 'count', 'Entity Types Distribution'
            )
            charts.append(entity_types_chart)
        
        # Relationship types distribution
        if 'relationship_types' in entity_metrics:
            rel_types_data = [
                {'type': rel_type, 'count': count}
                for rel_type, count in entity_metrics['relationship_types'].items()
            ]
            rel_types_chart = self.chart_generator.generate_bar_chart(
                rel_types_data, 'type', 'count', 'Relationship Types Distribution'
            )
            charts.append(rel_types_chart)
        
        # Knowledge graph metrics table
        kg_table = {
            'headers': ['Metric', 'Value'],
            'rows': [
                ['Total Entities', entity_metrics.get('total_entities', 0)],
                ['Total Relationships', entity_metrics.get('total_relationships', 0)],
                ['Network Density', f"{entity_metrics.get('network_density', 0):.3f}"],
                ['Influence Hubs', len(entity_metrics.get('influence_hubs', []))],
                ['Communities', len(set(entity_metrics.get('community_structure', {}).values()))]
            ]
        }
        
        return ReportSection(
            title="Knowledge Graph",
            content="Knowledge graph structure and relationships",
            charts=charts,
            tables=[kg_table],
            metrics=entity_metrics,
            metadata={'section_type': 'knowledge_graph'}
        )
    
    async def _generate_alerts_section(self, monitoring_data: Dict[str, Any]) -> ReportSection:
        """Generate alerts section"""
        alerts = monitoring_data.get('alerts', {})
        active_alerts = monitoring_data.get('active_alerts', [])
        
        # Alert severity distribution
        severity_counts = defaultdict(int)
        for alert in active_alerts:
            severity_counts[alert['severity']] += 1
        
        severity_data = [
            {'severity': severity, 'count': count}
            for severity, count in severity_counts.items()
        ]
        
        charts = []
        if severity_data:
            severity_chart = self.chart_generator.generate_pie_chart(
                severity_data, 'severity', 'count', 'Alert Severity Distribution'
            )
            charts.append(severity_chart)
        
        # Active alerts table
        alerts_table = {
            'headers': ['Alert ID', 'Metric', 'Severity', 'Message', 'Triggered At'],
            'rows': []
        }
        
        for alert in active_alerts:
            alerts_table['rows'].append([
                alert['alert_id'],
                alert['metric_name'],
                alert['severity'].title(),
                alert['message'],
                alert['triggered_at'] or 'N/A'
            ])
        
        return ReportSection(
            title="System Alerts",
            content="Current system alerts and notifications",
            charts=charts,
            tables=[alerts_table],
            metrics=alerts,
            metadata={'section_type': 'alerts'}
        )
    
    async def _generate_report_summary(self, sections: List[ReportSection]) -> Dict[str, Any]:
        """Generate report summary"""
        total_charts = sum(len(section.charts) for section in sections)
        total_tables = sum(len(section.tables) for section in sections)
        
        # Calculate overall health score
        health_scores = []
        for section in sections:
            if 'metrics' in section.metadata and 'score' in section.metrics:
                health_scores.append(section.metrics['score'])
        
        overall_health = sum(health_scores) / len(health_scores) if health_scores else 0.0
        
        return {
            'total_sections': len(sections),
            'total_charts': total_charts,
            'total_tables': total_tables,
            'overall_health_score': overall_health,
            'health_status': 'healthy' if overall_health >= 0.8 else 'degraded' if overall_health >= 0.5 else 'critical',
            'key_metrics': {
                'sections_analyzed': len(sections),
                'data_points_processed': sum(len(section.charts) for section in sections),
                'alerts_active': sum(1 for section in sections if section.metadata.get('section_type') == 'alerts')
            }
        }
    
    async def generate_custom_report(self, report_type: str, data: Dict[str, Any]) -> Report:
        """Generate a custom report"""
        report_id = f"{report_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # This would be extended to support custom report types
        sections = []
        
        return Report(
            report_id=report_id,
            title=f"Custom {report_type.title()} Report",
            description=f"Custom report generated for {report_type}",
            generated_at=datetime.now(timezone.utc),
            sections=sections,
            summary={},
            metadata={'template': report_type, 'version': '1.0'}
        )
    
    def export_report_to_json(self, report: Report) -> str:
        """Export report to JSON format"""
        report_dict = {
            'report_id': report.report_id,
            'title': report.title,
            'description': report.description,
            'generated_at': report.generated_at.isoformat(),
            'sections': [
                {
                    'title': section.title,
                    'content': section.content,
                    'charts': [
                        {
                            'chart_type': chart.chart_type,
                            'title': chart.title,
                            'data': chart.data,
                            'x_axis': chart.x_axis,
                            'y_axis': chart.y_axis,
                            'labels': chart.labels,
                            'colors': chart.colors
                        }
                        for chart in section.charts
                    ],
                    'tables': section.tables,
                    'metrics': section.metrics
                }
                for section in report.sections
            ],
            'summary': report.summary,
            'metadata': report.metadata
        }
        
        return json.dumps(report_dict, indent=2)
    
    def export_report_to_csv(self, report: Report) -> str:
        """Export report tables to CSV format"""
        csv_content = []
        
        for section in report.sections:
            csv_content.append(f"# {section.title}")
            csv_content.append("")
            
            for table in section.tables:
                if 'headers' in table and 'rows' in table:
                    # Add headers
                    csv_content.append(",".join(table['headers']))
                    
                    # Add rows
                    for row in table['rows']:
                        csv_content.append(",".join(str(cell) for cell in row))
                    
                    csv_content.append("")
        
        return "\n".join(csv_content)


class DataVisualizationManager:
    """Main data visualization and reporting manager"""
    
    def __init__(self):
        self.report_generator = ReportGenerator()
        self.chart_generator = ChartGenerator()
        self.reports = {}
        self.export_formats = ['json', 'csv', 'html']
    
    async def generate_system_report(self, analytics_data: Dict[str, Any], 
                                   monitoring_data: Dict[str, Any]) -> Report:
        """Generate comprehensive system report"""
        report = await self.report_generator.generate_system_overview_report(
            analytics_data, monitoring_data
        )
        
        # Store report
        self.reports[report.report_id] = report
        
        logger.info(f"Generated system report: {report.report_id}")
        return report
    
    async def generate_content_report(self, content_data: List[Dict[str, Any]]) -> Report:
        """Generate content-specific report"""
        # This would analyze content data and generate specific reports
        report_id = f"content_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        sections = []
        
        # Content volume analysis
        content_volume_data = [
            {'time': f"T{i}", 'volume': len(content_data) // 10}
            for i in range(10)
        ]
        volume_chart = self.chart_generator.generate_line_chart(
            content_volume_data, 'time', 'volume', 'Content Volume'
        )
        
        sections.append(ReportSection(
            title="Content Volume",
            content="Content volume analysis over time",
            charts=[volume_chart],
            metrics={'total_content': len(content_data)}
        ))
        
        report = Report(
            report_id=report_id,
            title="Content Analysis Report",
            description="Detailed content analysis report",
            generated_at=datetime.now(timezone.utc),
            sections=sections,
            summary={'total_content': len(content_data)},
            metadata={'template': 'content_analysis'}
        )
        
        self.reports[report.report_id] = report
        return report
    
    def get_report(self, report_id: str) -> Optional[Report]:
        """Get a specific report by ID"""
        return self.reports.get(report_id)
    
    def list_reports(self) -> List[Dict[str, Any]]:
        """List all available reports"""
        return [
            {
                'report_id': report.report_id,
                'title': report.title,
                'generated_at': report.generated_at.isoformat(),
                'sections_count': len(report.sections),
                'charts_count': sum(len(section.charts) for section in report.sections)
            }
            for report in self.reports.values()
        ]
    
    def export_report(self, report_id: str, format: str = 'json') -> Optional[str]:
        """Export report in specified format"""
        report = self.get_report(report_id)
        if not report:
            return None
        
        if format == 'json':
            return self.report_generator.export_report_to_json(report)
        elif format == 'csv':
            return self.report_generator.export_report_to_csv(report)
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    async def get_visualization_summary(self) -> Dict[str, Any]:
        """Get visualization system summary"""
        return {
            'total_reports': len(self.reports),
            'available_formats': self.export_formats,
            'chart_types_supported': ['line', 'bar', 'pie', 'scatter', 'heatmap'],
            'last_report_generated': max(
                (report.generated_at for report in self.reports.values()),
                default=None
            ).isoformat() if self.reports else None
        }


# Global data visualization manager instance
data_visualization_manager: Optional[DataVisualizationManager] = None


def get_data_visualization_manager() -> DataVisualizationManager:
    """Get the global data visualization manager instance"""
    global data_visualization_manager
    if data_visualization_manager is None:
        data_visualization_manager = DataVisualizationManager()
    return data_visualization_manager
