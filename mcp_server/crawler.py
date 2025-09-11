import asyncio
import aiohttp
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import json
import time
import logging
from typing import Dict, List, Optional, Set, Tuple, Any, Callable
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import re
from pathlib import Path
import pickle
import threading
from collections import OrderedDict
import gzip
import zlib
import base64
import difflib
import json
from datetime import timedelta
import csv
import xml.etree.ElementTree as ET
import yaml
import sqlite3
import uuid
import hashlib
import secrets
import jwt
from typing import Optional, Dict, Any, List, Union
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity
import matplotlib.pyplot as plt
import seaborn as sns
from flask import Flask, render_template, jsonify, request
import threading
import queue
import time

# OpenAI imports
from openai import AsyncOpenAI
from dotenv import load_dotenv
import os

# Playwright imports
try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    # Logger not yet defined, will log later

# Git imports
try:
    import git
    from git import Repo, InvalidGitRepositoryError
    GIT_AVAILABLE = True
except ImportError:
    GIT_AVAILABLE = False

# Code analysis imports
try:
    import pygments
    from pygments import highlight
    from pygments.lexers import get_lexer_by_name, guess_lexer_for_filename
    from pygments.formatters import TextFormatter
    PYGMENTS_AVAILABLE = True
except ImportError:
    PYGMENTS_AVAILABLE = False

# Tree-sitter imports for advanced code analysis
try:
    import tree_sitter
    from tree_sitter import Language, Parser
    TREE_SITTER_AVAILABLE = True
except ImportError:
    TREE_SITTER_AVAILABLE = False

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SmartCache:
    """Intelligent caching system with TTL and memory management."""
    
    def __init__(self, max_size: int = 1000, ttl_seconds: int = 3600):
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self.cache = OrderedDict()
        self.timestamps = {}
        self.lock = threading.RLock()
        self.hit_count = 0
        self.miss_count = 0
    
    def _is_expired(self, key: str) -> bool:
        """Check if a cache entry has expired."""
        if key not in self.timestamps:
            return True
        return time.time() - self.timestamps[key] > self.ttl_seconds
    
    def _evict_expired(self):
        """Remove expired entries from cache."""
        current_time = time.time()
        expired_keys = [
            key for key, timestamp in self.timestamps.items()
            if current_time - timestamp > self.ttl_seconds
        ]
        for key in expired_keys:
            self.cache.pop(key, None)
            self.timestamps.pop(key, None)
    
    def _evict_lru(self):
        """Evict least recently used entries."""
        while len(self.cache) >= self.max_size:
            if self.cache:
                key, _ = self.cache.popitem(last=False)
                self.timestamps.pop(key, None)
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        with self.lock:
            if key in self.cache and not self._is_expired(key):
                # Move to end (most recently used)
                value = self.cache.pop(key)
                self.cache[key] = value
                self.hit_count += 1
                return value
            else:
                self.miss_count += 1
                return None
    
    def set(self, key: str, value: Any):
        """Set value in cache."""
        with self.lock:
            self._evict_expired()
            self._evict_lru()
            
            self.cache[key] = value
            self.timestamps[key] = time.time()
    
    def get_or_compute(self, key: str, compute_func: Callable[[], Any]) -> Any:
        """Get from cache or compute and cache the result."""
        result = self.get(key)
        if result is None:
            result = compute_func()
            self.set(key, result)
        return result
    
    def clear(self):
        """Clear all cache entries."""
        with self.lock:
            self.cache.clear()
            self.timestamps.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_requests = self.hit_count + self.miss_count
        hit_rate = (self.hit_count / total_requests * 100) if total_requests > 0 else 0
        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "hit_count": self.hit_count,
            "miss_count": self.miss_count,
            "hit_rate": f"{hit_rate:.1f}%"
        }


class ProgressTracker:
    """Track and report progress of crawling operations."""
    
    def __init__(self, total: int, description: str = "Processing"):
        self.total = total
        self.processed = 0
        self.description = description
        self.start_time = time.time()
        self.last_update = 0
        self.lock = threading.RLock()
    
    def update(self, increment: int = 1, item_name: str = ""):
        """Update progress."""
        with self.lock:
            self.processed += increment
            current_time = time.time()
            
            # Only update every 2 seconds to avoid spam
            if current_time - self.last_update >= 2.0 or self.processed >= self.total:
                self.last_update = current_time
                self._log_progress(item_name)
    
    def _log_progress(self, item_name: str = ""):
        """Log current progress."""
        progress = (self.processed / self.total) * 100
        elapsed = time.time() - self.start_time
        
        if self.processed > 0:
            eta = (elapsed / self.processed) * (self.total - self.processed)
            eta_str = f"ETA: {eta:.1f}s" if eta > 0 else "ETA: calculating..."
        else:
            eta_str = "ETA: calculating..."
        
        status = f"{self.description}: {self.processed}/{self.total} ({progress:.1f}%) - {eta_str}"
        if item_name:
            status += f" - Current: {item_name[:50]}"
        
        logger.info(status)
    
    def complete(self):
        """Mark as complete."""
        with self.lock:
            self.processed = self.total
            self._log_progress("Complete")


class ContentCompressor:
    """Compress and decompress content for storage efficiency."""
    
    @staticmethod
    def compress_text(text: str, method: str = "gzip") -> str:
        """Compress text content."""
        if not text:
            return ""
        
        text_bytes = text.encode('utf-8')
        
        if method == "gzip":
            compressed = gzip.compress(text_bytes)
        elif method == "zlib":
            compressed = zlib.compress(text_bytes)
        else:
            return text  # No compression
        
        # Encode as base64 for safe storage
        return base64.b64encode(compressed).decode('ascii')
    
    @staticmethod
    def decompress_text(compressed_text: str, method: str = "gzip") -> str:
        """Decompress text content."""
        if not compressed_text:
            return ""
        
        try:
            # Decode from base64
            compressed_bytes = base64.b64decode(compressed_text.encode('ascii'))
            
            if method == "gzip":
                decompressed = gzip.decompress(compressed_bytes)
            elif method == "zlib":
                decompressed = zlib.decompress(compressed_bytes)
            else:
                return compressed_text  # No decompression
            
            return decompressed.decode('utf-8')
        except Exception as e:
            logger.warning(f"Failed to decompress content: {e}")
            return compressed_text  # Return original if decompression fails
    
    @staticmethod
    def get_compression_ratio(original: str, compressed: str) -> float:
        """Calculate compression ratio."""
        if not original or not compressed:
            return 1.0
        return len(compressed) / len(original)


class QualityAnalyzer:
    """Analyze content quality and provide metrics."""
    
    @staticmethod
    def analyze_content_quality(content: str, content_type: str = "text") -> Dict[str, Any]:
        """Analyze content quality and return metrics."""
        metrics = {
            "word_count": 0,
            "sentence_count": 0,
            "paragraph_count": 0,
            "readability_score": 0.0,
            "completeness_score": 0.0,
            "quality_issues": [],
            "overall_quality": "unknown"
        }
        
        if not content:
            return metrics
        
        # Basic text analysis
        words = content.split()
        sentences = content.split('.')
        paragraphs = content.split('\n\n')
        
        metrics["word_count"] = len(words)
        metrics["sentence_count"] = len([s for s in sentences if s.strip()])
        metrics["paragraph_count"] = len([p for p in paragraphs if p.strip()])
        
        # Readability score (simplified Flesch Reading Ease)
        if metrics["sentence_count"] > 0 and metrics["word_count"] > 0:
            avg_words_per_sentence = metrics["word_count"] / metrics["sentence_count"]
            avg_syllables_per_word = QualityAnalyzer._estimate_syllables(words)
            metrics["readability_score"] = 206.835 - (1.015 * avg_words_per_sentence) - (84.6 * avg_syllables_per_word)
        
        # Completeness score
        metrics["completeness_score"] = QualityAnalyzer._calculate_completeness(content, content_type)
        
        # Quality issues
        metrics["quality_issues"] = QualityAnalyzer._identify_quality_issues(content, content_type)
        
        # Overall quality assessment
        metrics["overall_quality"] = QualityAnalyzer._assess_overall_quality(metrics)
        
        return metrics
    
    @staticmethod
    def _estimate_syllables(words: List[str]) -> float:
        """Estimate average syllables per word."""
        total_syllables = 0
        for word in words:
            # Simple syllable estimation
            word = word.lower().strip('.,!?;:"')
            if not word:
                continue
            vowels = 'aeiouy'
            syllable_count = 0
            prev_was_vowel = False
            for char in word:
                is_vowel = char in vowels
                if is_vowel and not prev_was_vowel:
                    syllable_count += 1
                prev_was_vowel = is_vowel
            if word.endswith('e'):
                syllable_count -= 1
            if syllable_count == 0:
                syllable_count = 1
            total_syllables += syllable_count
        return total_syllables / len(words) if words else 0
    
    @staticmethod
    def _calculate_completeness(content: str, content_type: str) -> float:
        """Calculate content completeness score (0-1)."""
        if not content:
            return 0.0
        
        score = 0.0
        
        # Length check
        if len(content) > 100:
            score += 0.3
        elif len(content) > 50:
            score += 0.2
        else:
            score += 0.1
        
        # Structure check
        if content_type == "code":
            if any(keyword in content for keyword in ["def ", "function", "class ", "import"]):
                score += 0.3
            if any(keyword in content for keyword in ["return", "print", "console.log"]):
                score += 0.2
        else:
            if any(keyword in content for keyword in ["summary", "description", "overview"]):
                score += 0.3
            if len(content.split('.')) > 3:  # Multiple sentences
                score += 0.2
        
        # Completeness indicators
        if content.strip().endswith('.') or content.strip().endswith('!'):
            score += 0.1
        if not content.strip().startswith('...'):
            score += 0.1
        
        return min(score, 1.0)
    
    @staticmethod
    def _identify_quality_issues(content: str, content_type: str) -> List[str]:
        """Identify quality issues in content."""
        issues = []
        
        if not content:
            issues.append("Empty content")
            return issues
        
        # Length issues
        if len(content) < 20:
            issues.append("Very short content")
        elif len(content) > 10000:
            issues.append("Very long content")
        
        # Structure issues
        if content_type == "code":
            if "TODO" in content or "FIXME" in content:
                issues.append("Contains TODO/FIXME comments")
            if content.count('{') != content.count('}'):
                issues.append("Unbalanced braces")
        else:
            if content.count('(') != content.count(')'):
                issues.append("Unbalanced parentheses")
            if content.count('[') != content.count(']'):
                issues.append("Unbalanced brackets")
        
        # Language issues
        if content.count('...') > 3:
            issues.append("Excessive ellipsis usage")
        if content.count('!!!') > 0:
            issues.append("Excessive exclamation marks")
        
        return issues
    
    @staticmethod
    def _assess_overall_quality(metrics: Dict[str, Any]) -> str:
        """Assess overall content quality."""
        score = 0.0
        
        # Readability score (0-100, higher is better)
        readability = metrics.get("readability_score", 0)
        if readability > 60:
            score += 0.3
        elif readability > 30:
            score += 0.2
        else:
            score += 0.1
        
        # Completeness score (0-1)
        completeness = metrics.get("completeness_score", 0)
        score += completeness * 0.4
        
        # Quality issues penalty
        issues = metrics.get("quality_issues", [])
        score -= len(issues) * 0.1
        
        # Word count bonus
        word_count = metrics.get("word_count", 0)
        if word_count > 100:
            score += 0.1
        elif word_count > 50:
            score += 0.05
        
        if score >= 0.8:
            return "excellent"
        elif score >= 0.6:
            return "good"
        elif score >= 0.4:
            return "fair"
        else:
            return "poor"


class CrossReferenceAnalyzer:
    """Analyze cross-references and relationships between entities."""
    
    def __init__(self):
        self.entity_graph = {}  # entity -> {related_entities: set, usage_count: int}
        self.function_calls = {}  # function -> {called_functions: set, callers: set}
        self.import_relationships = {}  # module -> {imported_by: set, imports: set}
        self.class_hierarchy = {}  # class -> {parent: str, children: set, methods: set}
    
    def analyze_relationships(self, files: List[Dict]) -> Dict[str, Any]:
        """Analyze relationships across all files."""
        relationships = {
            "entity_relationships": {},
            "function_dependencies": {},
            "import_graph": {},
            "class_hierarchy": {},
            "cross_file_references": {},
            "complexity_metrics": {}
        }
        
        # Analyze each file
        for file_data in files:
            self._analyze_file_relationships(file_data)
        
        # Build relationship graphs
        relationships["entity_relationships"] = self._build_entity_relationships(files)
        relationships["function_dependencies"] = self._build_function_dependencies(files)
        relationships["import_graph"] = self._build_import_graph(files)
        relationships["class_hierarchy"] = self._build_class_hierarchy(files)
        relationships["cross_file_references"] = self._find_cross_file_references(files)
        relationships["complexity_metrics"] = self._calculate_complexity_metrics(files)
        
        return relationships
    
    def _analyze_file_relationships(self, file_data: Dict):
        """Analyze relationships within a single file."""
        file_path = file_data.get("file_path", "")
        entities = file_data.get("entities", [])
        structure = file_data.get("structure", {})
        
        # Track entity usage
        for entity in entities:
            if entity not in self.entity_graph:
                self.entity_graph[entity] = {"related_entities": set(), "usage_count": 0}
            self.entity_graph[entity]["usage_count"] += 1
        
        # Track function calls
        functions = structure.get("functions", [])
        for func in functions:
            func_name = func.get("name", "") if isinstance(func, dict) else str(func)
            if func_name:
                self.function_calls[func_name] = {
                    "called_functions": set(),
                    "callers": set(),
                    "file": file_path
                }
        
        # Track imports
        imports = structure.get("imports", [])
        for imp in imports:
            if imp not in self.import_relationships:
                self.import_relationships[imp] = {"imported_by": set(), "imports": set()}
            self.import_relationships[imp]["imported_by"].add(file_path)
    
    def _build_entity_relationships(self, files: List[Dict]) -> Dict[str, Any]:
        """Build entity relationship graph."""
        relationships = {}
        
        for entity, data in self.entity_graph.items():
            relationships[entity] = {
                "usage_count": data["usage_count"],
                "related_entities": list(data["related_entities"]),
                "files_used_in": []
            }
        
        # Find entities that appear together
        for file_data in files:
            file_entities = file_data.get("entities", [])
            for i, entity1 in enumerate(file_entities):
                for entity2 in file_entities[i+1:]:
                    if entity1 in relationships and entity2 in relationships:
                        relationships[entity1]["related_entities"].append(entity2)
                        relationships[entity2]["related_entities"].append(entity1)
        
        return relationships
    
    def _build_function_dependencies(self, files: List[Dict]) -> Dict[str, Any]:
        """Build function dependency graph."""
        dependencies = {}
        
        for func_name, data in self.function_calls.items():
            dependencies[func_name] = {
                "called_functions": list(data["called_functions"]),
                "callers": list(data["callers"]),
                "file": data["file"],
                "complexity": len(data["called_functions"])
            }
        
        return dependencies
    
    def _build_import_graph(self, files: List[Dict]) -> Dict[str, Any]:
        """Build import relationship graph."""
        import_graph = {}
        
        for module, data in self.import_relationships.items():
            import_graph[module] = {
                "imported_by": list(data["imported_by"]),
                "imports": list(data["imports"]),
                "usage_count": len(data["imported_by"])
            }
        
        return import_graph
    
    def _build_class_hierarchy(self, files: List[Dict]) -> Dict[str, Any]:
        """Build class hierarchy graph."""
        hierarchy = {}
        
        for file_data in files:
            structure = file_data.get("structure", {})
            classes = structure.get("classes", [])
            
            for class_info in classes:
                if isinstance(class_info, dict):
                    class_name = class_info.get("name", "")
                    methods = class_info.get("methods", [])
                    parent = class_info.get("parent", "")
                else:
                    class_name = str(class_info)
                    methods = []
                    parent = ""
                
                if class_name:
                    hierarchy[class_name] = {
                        "parent": parent,
                        "children": [],
                        "methods": methods,
                        "file": file_data.get("file_path", ""),
                        "complexity": len(methods)
                    }
        
        # Build parent-child relationships
        for class_name, data in hierarchy.items():
            parent = data["parent"]
            if parent and parent in hierarchy:
                hierarchy[parent]["children"].append(class_name)
        
        return hierarchy
    
    def _find_cross_file_references(self, files: List[Dict]) -> Dict[str, Any]:
        """Find references between files."""
        cross_refs = {}
        
        # Build file content map
        file_contents = {}
        for file_data in files:
            file_path = file_data.get("file_path", "")
            content = file_data.get("summary", "") + " " + " ".join(file_data.get("paragraphs", []))
            file_contents[file_path] = content
        
        # Initialize cross-refs for all files first
        for file_data in files:
            file_path = file_data.get("file_path", "")
            cross_refs[file_path] = {
                "references_to": [],
                "referenced_by": [],
                "shared_entities": []
            }
        
        # Find cross-references
        for file_data in files:
            file_path = file_data.get("file_path", "")
            entities = file_data.get("entities", [])
            
            # Find entities from this file in other files
            for other_file, other_content in file_contents.items():
                if other_file == file_path:
                    continue
                
                shared_entities = []
                for entity in entities:
                    if entity.lower() in other_content.lower():
                        shared_entities.append(entity)
                        if other_file not in cross_refs[file_path]["references_to"]:
                            cross_refs[file_path]["references_to"].append(other_file)
                        if file_path not in cross_refs[other_file]["referenced_by"]:
                            cross_refs[other_file]["referenced_by"].append(file_path)
                
                if shared_entities:
                    cross_refs[file_path]["shared_entities"].extend(shared_entities)
        
        return cross_refs
    
    def _calculate_complexity_metrics(self, files: List[Dict]) -> Dict[str, Any]:
        """Calculate complexity metrics for the codebase."""
        metrics = {
            "total_functions": 0,
            "total_classes": 0,
            "total_entities": 0,
            "average_complexity": 0.0,
            "most_complex_files": [],
            "coupling_score": 0.0,
            "cohesion_score": 0.0
        }
        
        total_complexity = 0
        file_complexities = []
        
        for file_data in files:
            structure = file_data.get("structure", {})
            functions = structure.get("functions", [])
            classes = structure.get("classes", [])
            entities = file_data.get("entities", [])
            
            file_complexity = len(functions) + len(classes) * 2
            file_complexities.append({
                "file": file_data.get("file_path", ""),
                "complexity": file_complexity,
                "functions": len(functions),
                "classes": len(classes),
                "entities": len(entities)
            })
            
            metrics["total_functions"] += len(functions)
            metrics["total_classes"] += len(classes)
            metrics["total_entities"] += len(entities)
            total_complexity += file_complexity
        
        if files:
            metrics["average_complexity"] = total_complexity / len(files)
        
        # Sort by complexity
        file_complexities.sort(key=lambda x: x["complexity"], reverse=True)
        metrics["most_complex_files"] = file_complexities[:5]
        
        # Calculate coupling and cohesion scores
        metrics["coupling_score"] = self._calculate_coupling_score(files)
        metrics["cohesion_score"] = self._calculate_cohesion_score(files)
        
        return metrics
    
    def _calculate_coupling_score(self, files: List[Dict]) -> float:
        """Calculate coupling score (0-1, higher is more coupled)."""
        if len(files) < 2:
            return 0.0
        
        total_shared_entities = 0
        total_entities = 0
        
        for file_data in files:
            entities = file_data.get("entities", [])
            total_entities += len(entities)
            
            # Count entities shared with other files
            for other_file in files:
                if other_file == file_data:
                    continue
                other_entities = other_file.get("entities", [])
                shared = set(entities) & set(other_entities)
                total_shared_entities += len(shared)
        
        if total_entities == 0:
            return 0.0
        
        return min(total_shared_entities / total_entities, 1.0)
    
    def _calculate_cohesion_score(self, files: List[Dict]) -> float:
        """Calculate cohesion score (0-1, higher is more cohesive)."""
        if not files:
            return 0.0
        
        total_cohesion = 0
        
        for file_data in files:
            entities = file_data.get("entities", [])
            if len(entities) < 2:
                total_cohesion += 1.0
                continue
            
            # Calculate entity similarity within file
            similarity_score = 0
            for i, entity1 in enumerate(entities):
                for entity2 in entities[i+1:]:
                    # Simple similarity based on common words
                    words1 = set(entity1.lower().split())
                    words2 = set(entity2.lower().split())
                    if words1 & words2:
                        similarity_score += 1
            
            max_similarity = len(entities) * (len(entities) - 1) / 2
            cohesion = similarity_score / max_similarity if max_similarity > 0 else 1.0
            total_cohesion += cohesion
        
        return total_cohesion / len(files)


class AdvancedCodeAnalyzer:
    """Advanced code analysis using tree-sitter and semantic understanding."""
    
    def __init__(self):
        self.language_parsers = {}
        self._initialize_parsers()
    
    def _initialize_parsers(self):
        """Initialize tree-sitter parsers for different languages."""
        if not TREE_SITTER_AVAILABLE:
            logger.warning("Tree-sitter not available, using fallback analysis")
            return
        
        try:
            # Initialize parsers for supported languages
            languages = {
                'python': 'tree_sitter_python',
                'javascript': 'tree_sitter_javascript', 
                'typescript': 'tree_sitter_typescript',
                'java': 'tree_sitter_java',
                'cpp': 'tree_sitter_cpp',
                'rust': 'tree_sitter_rust',
                'go': 'tree_sitter_go'
            }
            
            for lang, module_name in languages.items():
                try:
                    # This would need to be implemented with actual tree-sitter setup
                    # For now, we'll use a placeholder
                    self.language_parsers[lang] = None
                except ImportError:
                    logger.warning(f"Tree-sitter parser for {lang} not available")
                    
        except Exception as e:
            logger.warning(f"Failed to initialize tree-sitter parsers: {e}")
    
    def analyze_code_semantics(self, code: str, language: str) -> Dict[str, Any]:
        """Perform advanced semantic analysis of code."""
        analysis = {
            "language": language,
            "complexity_metrics": {},
            "semantic_elements": {},
            "dependencies": [],
            "patterns": [],
            "quality_issues": [],
            "suggestions": []
        }
        
        if language in self.language_parsers and self.language_parsers[language]:
            # Use tree-sitter for advanced analysis
            analysis.update(self._analyze_with_tree_sitter(code, language))
        else:
            # Fallback to regex-based analysis
            analysis.update(self._analyze_with_regex(code, language))
        
        return analysis
    
    def _analyze_with_tree_sitter(self, code: str, language: str) -> Dict[str, Any]:
        """Analyze code using tree-sitter (placeholder implementation)."""
        # This would be implemented with actual tree-sitter parsing
        return {
            "complexity_metrics": {
                "cyclomatic_complexity": 0,
                "cognitive_complexity": 0,
                "nesting_depth": 0
            },
            "semantic_elements": {
                "functions": [],
                "classes": [],
                "variables": [],
                "imports": []
            }
        }
    
    def _analyze_with_regex(self, code: str, language: str) -> Dict[str, Any]:
        """Fallback regex-based code analysis."""
        analysis = {
            "complexity_metrics": self._calculate_complexity_metrics(code, language),
            "semantic_elements": self._extract_semantic_elements(code, language),
            "dependencies": self._extract_dependencies(code, language),
            "patterns": self._identify_patterns(code, language),
            "quality_issues": self._identify_quality_issues(code, language),
            "suggestions": self._generate_suggestions(code, language)
        }
        
        return analysis
    
    def _calculate_complexity_metrics(self, code: str, language: str) -> Dict[str, int]:
        """Calculate complexity metrics for code."""
        metrics = {
            "cyclomatic_complexity": 1,  # Base complexity
            "cognitive_complexity": 0,
            "nesting_depth": 0,
            "line_count": len(code.splitlines()),
            "function_count": 0,
            "class_count": 0
        }
        
        # Count control structures
        control_structures = ['if', 'elif', 'else', 'for', 'while', 'try', 'except', 'case', 'switch']
        for structure in control_structures:
            metrics["cyclomatic_complexity"] += code.count(f' {structure} ')
            metrics["cyclomatic_complexity"] += code.count(f'\n{structure} ')
        
        # Count nesting
        indent_levels = []
        for line in code.splitlines():
            if line.strip():
                indent = len(line) - len(line.lstrip())
                indent_levels.append(indent)
        
        if indent_levels:
            metrics["nesting_depth"] = max(indent_levels) // 4  # Assuming 4-space indentation
        
        # Count functions and classes
        if language == 'python':
            metrics["function_count"] = code.count('def ')
            metrics["class_count"] = code.count('class ')
        elif language in ['javascript', 'typescript']:
            metrics["function_count"] = code.count('function ') + code.count('=>')
            metrics["class_count"] = code.count('class ')
        elif language == 'java':
            metrics["function_count"] = code.count('public ') + code.count('private ') + code.count('protected ')
            metrics["class_count"] = code.count('class ')
        
        return metrics
    
    def _extract_semantic_elements(self, code: str, language: str) -> Dict[str, List[str]]:
        """Extract semantic elements from code."""
        elements = {
            "functions": [],
            "classes": [],
            "variables": [],
            "imports": []
        }
        
        import re
        
        if language == 'python':
            # Extract function definitions
            func_pattern = r'def\s+(\w+)\s*\('
            elements["functions"] = re.findall(func_pattern, code)
            
            # Extract class definitions
            class_pattern = r'class\s+(\w+)'
            elements["classes"] = re.findall(class_pattern, code)
            
            # Extract imports
            import_pattern = r'import\s+(\w+)'
            from_pattern = r'from\s+(\w+)'
            elements["imports"] = re.findall(import_pattern, code) + re.findall(from_pattern, code)
            
        elif language in ['javascript', 'typescript']:
            # Extract function definitions
            func_pattern = r'function\s+(\w+)\s*\('
            arrow_pattern = r'(\w+)\s*=>'
            elements["functions"] = re.findall(func_pattern, code) + re.findall(arrow_pattern, code)
            
            # Extract class definitions
            class_pattern = r'class\s+(\w+)'
            elements["classes"] = re.findall(class_pattern, code)
            
            # Extract imports
            import_pattern = r'import\s+.*?from\s+[\'"]([^\'"]+)[\'"]'
            elements["imports"] = re.findall(import_pattern, code)
        
        return elements
    
    def _extract_dependencies(self, code: str, language: str) -> List[str]:
        """Extract dependencies from code."""
        dependencies = []
        
        import re
        
        if language == 'python':
            # Extract pip-style imports
            import_pattern = r'import\s+(\w+)'
            from_pattern = r'from\s+(\w+)'
            dependencies = re.findall(import_pattern, code) + re.findall(from_pattern, code)
            
        elif language in ['javascript', 'typescript']:
            # Extract npm-style imports
            import_pattern = r'import\s+.*?from\s+[\'"]([^\'"]+)[\'"]'
            require_pattern = r'require\([\'"]([^\'"]+)[\'"]\)'
            dependencies = re.findall(import_pattern, code) + re.findall(require_pattern, code)
        
        return list(set(dependencies))  # Remove duplicates
    
    def _identify_patterns(self, code: str, language: str) -> List[str]:
        """Identify common code patterns."""
        patterns = []
        
        # Design patterns
        if 'class ' in code and 'def __init__' in code:
            patterns.append("Class-based design")
        
        if 'def ' in code and 'return ' in code:
            patterns.append("Functional programming")
        
        if 'try:' in code and 'except:' in code:
            patterns.append("Error handling")
        
        if 'async ' in code or 'await ' in code:
            patterns.append("Asynchronous programming")
        
        if 'yield ' in code:
            patterns.append("Generator pattern")
        
        # Anti-patterns
        if code.count('if ') > 5:
            patterns.append("Complex conditional logic")
        
        if len(code.splitlines()) > 100:
            patterns.append("Long function/file")
        
        return patterns
    
    def _identify_quality_issues(self, code: str, language: str) -> List[str]:
        """Identify code quality issues."""
        issues = []
        
        # Check for common issues
        if 'TODO' in code or 'FIXME' in code:
            issues.append("Contains TODO/FIXME comments")
        
        if 'print(' in code and language == 'python':
            issues.append("Contains print statements (consider logging)")
        
        if 'console.log' in code and language in ['javascript', 'typescript']:
            issues.append("Contains console.log statements")
        
        if code.count('    ') > 20:  # Deep nesting
            issues.append("Deep nesting detected")
        
        if len(code.splitlines()) > 200:
            issues.append("File is very long")
        
        if code.count('def ') > 10:
            issues.append("Function has many methods")
        
        return issues
    
    def _generate_suggestions(self, code: str, language: str) -> List[str]:
        """Generate improvement suggestions."""
        suggestions = []
        
        # Complexity suggestions
        if len(code.splitlines()) > 100:
            suggestions.append("Consider breaking this into smaller functions")
        
        if code.count('if ') > 5:
            suggestions.append("Consider using a strategy pattern for complex conditionals")
        
        # Language-specific suggestions
        if language == 'python':
            if 'import *' in code:
                suggestions.append("Avoid wildcard imports for better clarity")
            
            if 'print(' in code:
                suggestions.append("Consider using logging instead of print statements")
        
        elif language in ['javascript', 'typescript']:
            if 'var ' in code:
                suggestions.append("Consider using let/const instead of var")
            
            if '===' not in code and '==' in code:
                suggestions.append("Use strict equality (===) instead of loose equality (==)")
        
        return suggestions


class ExportImportManager:
    """Manages data export and import in multiple formats."""
    
    def __init__(self, output_dir: str = "exports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def export_data(self, data: Dict, format: str, filename: str = None) -> str:
        """Export data in specified format."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"crawl_data_{timestamp}.{format}"
        
        file_path = self.output_dir / filename
        
        if format == "json":
            return self._export_json(data, file_path)
        elif format == "csv":
            return self._export_csv(data, file_path)
        elif format == "xml":
            return self._export_xml(data, file_path)
        elif format == "yaml":
            return self._export_yaml(data, file_path)
        elif format == "sqlite":
            return self._export_sqlite(data, file_path)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def _export_json(self, data: Dict, file_path: Path) -> str:
        """Export data as JSON."""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        return str(file_path)
    
    def _export_csv(self, data: Dict, file_path: Path) -> str:
        """Export data as CSV."""
        pages = data.get("pages", [])
        if not pages:
            return str(file_path)
        
        with open(file_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write header
            headers = ["url", "title", "summary", "entities", "topics", "content_type", "crawled_at"]
            writer.writerow(headers)
            
            # Write data
            for page in pages:
                row = [
                    page.get("url", ""),
                    page.get("title", ""),
                    page.get("summary", ""),
                    ", ".join(page.get("entities", [])),
                    ", ".join(page.get("topics", [])),
                    page.get("content_type", ""),
                    page.get("crawled_at", "")
                ]
                writer.writerow(row)
        
        return str(file_path)
    
    def _export_xml(self, data: Dict, file_path: Path) -> str:
        """Export data as XML."""
        root = ET.Element("crawl_data")
        
        # Add metadata
        metadata = ET.SubElement(root, "metadata")
        metadata.set("crawl_started", data.get("crawl_started", ""))
        metadata.set("crawl_completed", data.get("crawl_completed", ""))
        metadata.set("pages_crawled", str(data.get("pages_crawled", 0)))
        
        # Add pages
        pages_elem = ET.SubElement(root, "pages")
        for page in data.get("pages", []):
            page_elem = ET.SubElement(pages_elem, "page")
            page_elem.set("url", page.get("url", ""))
            page_elem.set("title", page.get("title", ""))
            page_elem.set("content_type", page.get("content_type", ""))
            
            # Add summary
            summary_elem = ET.SubElement(page_elem, "summary")
            summary_elem.text = page.get("summary", "")
            
            # Add entities
            entities_elem = ET.SubElement(page_elem, "entities")
            for entity in page.get("entities", []):
                entity_elem = ET.SubElement(entities_elem, "entity")
                entity_elem.text = entity
            
            # Add topics
            topics_elem = ET.SubElement(page_elem, "topics")
            for topic in page.get("topics", []):
                topic_elem = ET.SubElement(topics_elem, "topic")
                topic_elem.text = topic
        
        # Write XML
        tree = ET.ElementTree(root)
        tree.write(file_path, encoding='utf-8', xml_declaration=True)
        return str(file_path)
    
    def _export_yaml(self, data: Dict, file_path: Path) -> str:
        """Export data as YAML."""
        with open(file_path, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
        return str(file_path)
    
    def _export_sqlite(self, data: Dict, file_path: Path) -> str:
        """Export data as SQLite database."""
        conn = sqlite3.connect(file_path)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pages (
                id TEXT PRIMARY KEY,
                url TEXT,
                title TEXT,
                summary TEXT,
                content_type TEXT,
                crawled_at TEXT,
                content_hash TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS entities (
                id TEXT PRIMARY KEY,
                page_id TEXT,
                entity TEXT,
                FOREIGN KEY (page_id) REFERENCES pages (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS topics (
                id TEXT PRIMARY KEY,
                page_id TEXT,
                topic TEXT,
                FOREIGN KEY (page_id) REFERENCES pages (id)
            )
        ''')
        
        # Insert data
        for page in data.get("pages", []):
            page_id = str(uuid.uuid4())
            cursor.execute('''
                INSERT INTO pages (id, url, title, summary, content_type, crawled_at, content_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                page_id,
                page.get("url", ""),
                page.get("title", ""),
                page.get("summary", ""),
                page.get("content_type", ""),
                page.get("crawled_at", ""),
                page.get("content_hash", "")
            ))
            
            # Insert entities
            for entity in page.get("entities", []):
                entity_id = str(uuid.uuid4())
                cursor.execute('''
                    INSERT INTO entities (id, page_id, entity)
                    VALUES (?, ?, ?)
                ''', (entity_id, page_id, entity))
            
            # Insert topics
            for topic in page.get("topics", []):
                topic_id = str(uuid.uuid4())
                cursor.execute('''
                    INSERT INTO topics (id, page_id, topic)
                    VALUES (?, ?, ?)
                ''', (topic_id, page_id, topic))
        
        conn.commit()
        conn.close()
        return str(file_path)
    
    def import_data(self, file_path: str, format: str) -> Dict:
        """Import data from specified format."""
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if format == "json":
            return self._import_json(file_path)
        elif format == "csv":
            return self._import_csv(file_path)
        elif format == "xml":
            return self._import_xml(file_path)
        elif format == "yaml":
            return self._import_yaml(file_path)
        elif format == "sqlite":
            return self._import_sqlite(file_path)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def _import_json(self, file_path: Path) -> Dict:
        """Import data from JSON."""
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _import_csv(self, file_path: Path) -> Dict:
        """Import data from CSV."""
        data = {"pages": []}
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                page = {
                    "url": row.get("url", ""),
                    "title": row.get("title", ""),
                    "summary": row.get("summary", ""),
                    "entities": row.get("entities", "").split(", ") if row.get("entities") else [],
                    "topics": row.get("topics", "").split(", ") if row.get("topics") else [],
                    "content_type": row.get("content_type", ""),
                    "crawled_at": row.get("crawled_at", "")
                }
                data["pages"].append(page)
        
        return data
    
    def _import_xml(self, file_path: Path) -> Dict:
        """Import data from XML."""
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        data = {
            "pages": [],
            "crawl_started": root.find("metadata").get("crawl_started", ""),
            "crawl_completed": root.find("metadata").get("crawl_completed", ""),
            "pages_crawled": int(root.find("metadata").get("pages_crawled", 0))
        }
        
        for page_elem in root.find("pages"):
            page = {
                "url": page_elem.get("url", ""),
                "title": page_elem.get("title", ""),
                "content_type": page_elem.get("content_type", ""),
                "summary": page_elem.find("summary").text if page_elem.find("summary") is not None else "",
                "entities": [entity.text for entity in page_elem.find("entities")],
                "topics": [topic.text for topic in page_elem.find("topics")]
            }
            data["pages"].append(page)
        
        return data
    
    def _import_yaml(self, file_path: Path) -> Dict:
        """Import data from YAML."""
        with open(file_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def _import_sqlite(self, file_path: Path) -> Dict:
        """Import data from SQLite."""
        conn = sqlite3.connect(file_path)
        cursor = conn.cursor()
        
        data = {"pages": []}
        
        # Get pages
        cursor.execute('SELECT * FROM pages')
        pages_data = cursor.fetchall()
        
        for page_row in pages_data:
            page_id = page_row[0]
            page = {
                "url": page_row[1],
                "title": page_row[2],
                "summary": page_row[3],
                "content_type": page_row[4],
                "crawled_at": page_row[5],
                "content_hash": page_row[6],
                "entities": [],
                "topics": []
            }
            
            # Get entities
            cursor.execute('SELECT entity FROM entities WHERE page_id = ?', (page_id,))
            entities = cursor.fetchall()
            page["entities"] = [entity[0] for entity in entities]
            
            # Get topics
            cursor.execute('SELECT topic FROM topics WHERE page_id = ?', (page_id,))
            topics = cursor.fetchall()
            page["topics"] = [topic[0] for topic in topics]
            
            data["pages"].append(page)
        
        conn.close()
        return data


class ContentValidator:
    """Validates content integrity and quality."""
    
    def __init__(self):
        self.validation_rules = {
            "min_content_length": 10,
            "max_content_length": 1000000,
            "required_fields": ["url", "title", "summary"],
            "max_entities": 50,
            "max_topics": 20
        }
    
    def validate_content(self, content: Dict) -> Dict[str, Any]:
        """Validate content against quality rules."""
        validation_result = {
            "is_valid": True,
            "errors": [],
            "warnings": [],
            "quality_score": 0.0,
            "suggestions": []
        }
        
        # Check required fields
        for field in self.validation_rules["required_fields"]:
            if field not in content or not content[field]:
                validation_result["errors"].append(f"Missing required field: {field}")
                validation_result["is_valid"] = False
        
        # Check content length
        content_text = content.get("summary", "") + " " + content.get("title", "")
        content_length = len(content_text)
        
        if content_length < self.validation_rules["min_content_length"]:
            validation_result["errors"].append(f"Content too short: {content_length} chars")
            validation_result["is_valid"] = False
        elif content_length > self.validation_rules["max_content_length"]:
            validation_result["warnings"].append(f"Content very long: {content_length} chars")
        
        # Check entities count
        entities = content.get("entities", [])
        if len(entities) > self.validation_rules["max_entities"]:
            validation_result["warnings"].append(f"Too many entities: {len(entities)}")
        
        # Check topics count
        topics = content.get("topics", [])
        if len(topics) > self.validation_rules["max_topics"]:
            validation_result["warnings"].append(f"Too many topics: {len(topics)}")
        
        # Check for quality issues
        quality_issues = self._check_quality_issues(content)
        validation_result["warnings"].extend(quality_issues)
        
        # Calculate quality score
        validation_result["quality_score"] = self._calculate_quality_score(content, validation_result)
        
        # Generate suggestions
        validation_result["suggestions"] = self._generate_validation_suggestions(content, validation_result)
        
        return validation_result
    
    def _check_quality_issues(self, content: Dict) -> List[str]:
        """Check for content quality issues."""
        issues = []
        
        # Check for empty or very short summaries
        summary = content.get("summary", "")
        if len(summary) < 20:
            issues.append("Summary is very short")
        
        # Check for repetitive content
        title = content.get("title", "")
        if title.lower() in summary.lower():
            issues.append("Summary repeats title")
        
        # Check for missing entities
        entities = content.get("entities", [])
        if len(entities) < 3:
            issues.append("Very few entities extracted")
        
        # Check for missing topics
        topics = content.get("topics", [])
        if len(topics) < 2:
            issues.append("Very few topics identified")
        
        return issues
    
    def _calculate_quality_score(self, content: Dict, validation_result: Dict) -> float:
        """Calculate overall quality score."""
        score = 1.0
        
        # Deduct for errors
        score -= len(validation_result["errors"]) * 0.3
        
        # Deduct for warnings
        score -= len(validation_result["warnings"]) * 0.1
        
        # Bonus for good content
        if len(content.get("summary", "")) > 50:
            score += 0.1
        
        if len(content.get("entities", [])) > 5:
            score += 0.1
        
        if len(content.get("topics", [])) > 3:
            score += 0.1
        
        return max(0.0, min(1.0, score))
    
    def _generate_validation_suggestions(self, content: Dict, validation_result: Dict) -> List[str]:
        """Generate suggestions for content improvement."""
        suggestions = []
        
        if len(content.get("summary", "")) < 50:
            suggestions.append("Consider expanding the summary for better context")
        
        if len(content.get("entities", [])) < 5:
            suggestions.append("Try to extract more entities for better searchability")
        
        if len(content.get("topics", [])) < 3:
            suggestions.append("Identify more topics to improve categorization")
        
        if validation_result["quality_score"] < 0.7:
            suggestions.append("Overall content quality could be improved")
        
        return suggestions


class RateLimiter:
    """Handles rate limiting and retry logic for API calls."""
    
    def __init__(self, max_requests_per_minute: int = 60, max_retries: int = 3):
        self.max_requests_per_minute = max_requests_per_minute
        self.max_retries = max_retries
        self.requests = []
        self.lock = threading.Lock()
    
    async def wait_if_needed(self):
        """Wait if rate limit would be exceeded."""
        with self.lock:
            now = time.time()
            # Remove requests older than 1 minute
            self.requests = [req_time for req_time in self.requests if now - req_time < 60]
            
            if len(self.requests) >= self.max_requests_per_minute:
                # Calculate wait time
                oldest_request = min(self.requests)
                wait_time = 60 - (now - oldest_request) + 1  # Add 1 second buffer
                
                if wait_time > 0:
                    logger.info(f"Rate limit reached, waiting {wait_time:.1f} seconds")
                    await asyncio.sleep(wait_time)
            
            # Record this request
            self.requests.append(now)
    
    async def execute_with_retry(self, func, *args, **kwargs):
        """Execute function with retry logic."""
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                await self.wait_if_needed()
                return await func(*args, **kwargs)
            except Exception as e:
                last_exception = e
                
                if attempt < self.max_retries:
                    wait_time = 2 ** attempt  # Exponential backoff
                    logger.warning(f"Attempt {attempt + 1} failed: {e}, retrying in {wait_time}s")
                    await asyncio.sleep(wait_time)
                else:
                    logger.error(f"All {self.max_retries + 1} attempts failed: {e}")
        
        raise last_exception


class PluginManager:
    """Manages extensible plugins for custom processing."""
    
    def __init__(self):
        self.plugins = {}
        self.hooks = {
            "before_crawl": [],
            "after_crawl": [],
            "before_page_process": [],
            "after_page_process": [],
            "before_episode_create": [],
            "after_episode_create": []
        }
    
    def register_plugin(self, name: str, plugin_class):
        """Register a plugin."""
        self.plugins[name] = plugin_class
        logger.info(f"Plugin registered: {name}")
    
    def add_hook(self, hook_name: str, callback):
        """Add a callback to a hook."""
        if hook_name in self.hooks:
            self.hooks[hook_name].append(callback)
        else:
            logger.warning(f"Unknown hook: {hook_name}")
    
    async def execute_hook(self, hook_name: str, *args, **kwargs):
        """Execute all callbacks for a hook."""
        if hook_name in self.hooks:
            for callback in self.hooks[hook_name]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(*args, **kwargs)
                    else:
                        callback(*args, **kwargs)
                except Exception as e:
                    logger.error(f"Plugin hook {hook_name} failed: {e}")
    
    def get_plugin(self, name: str):
        """Get a plugin by name."""
        return self.plugins.get(name)


class MLContentClassifier:
    """Machine learning-powered content classification and optimization."""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.clusterer = KMeans(n_clusters=5, random_state=42)
        self.is_trained = False
        self.content_embeddings = []
        self.content_labels = []
    
    def train_classifier(self, content_data: List[Dict]):
        """Train the ML classifier on content data."""
        if not content_data:
            logger.warning("No training data provided for ML classifier")
            return
        
        # Extract text features
        texts = []
        labels = []
        
        for item in content_data:
            text = f"{item.get('title', '')} {item.get('summary', '')}"
            texts.append(text)
            labels.append(item.get('content_type', 'unknown'))
        
        # Check if we have enough samples for clustering
        if len(texts) < 2:
            logger.warning(f"Insufficient training data ({len(texts)} samples), skipping ML training")
            return
        
        # Adjust number of clusters if we have fewer samples
        n_clusters = min(5, len(texts))
        if n_clusters != self.clusterer.n_clusters:
            self.clusterer = KMeans(n_clusters=n_clusters, random_state=42)
        
        # Fit vectorizer and transform texts
        self.content_embeddings = self.vectorizer.fit_transform(texts)
        self.content_labels = labels
        
        # Train clusterer
        self.clusterer.fit(self.content_embeddings)
        self.is_trained = True
        
        logger.info(f"ML classifier trained on {len(content_data)} samples with {n_clusters} clusters")
    
    def classify_content(self, text: str) -> Dict[str, Any]:
        """Classify content using trained ML model."""
        if not self.is_trained:
            return {"classification": "unknown", "confidence": 0.0}
        
        # Transform text
        text_vector = self.vectorizer.transform([text])
        
        # Predict cluster
        cluster = self.clusterer.predict(text_vector)[0]
        
        # Calculate confidence based on distance to cluster center
        distances = self.clusterer.transform(text_vector)
        confidence = 1.0 / (1.0 + distances[0][cluster])
        
        # Map cluster to content type
        cluster_mapping = {
            0: "technical",
            1: "educational", 
            2: "news",
            3: "documentation",
            4: "tutorial"
        }
        
        classification = cluster_mapping.get(cluster, "unknown")
        
        return {
            "classification": classification,
            "confidence": float(confidence),
            "cluster": int(cluster)
        }
    
    def find_similar_content(self, text: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Find similar content using cosine similarity."""
        if not self.is_trained:
            return []
        
        # Transform text
        text_vector = self.vectorizer.transform([text])
        
        # Calculate similarities
        similarities = cosine_similarity(text_vector, self.content_embeddings)[0]
        
        # Get top-k similar items
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        
        similar_items = []
        for idx in top_indices:
            if similarities[idx] > 0.1:  # Minimum similarity threshold
                similar_items.append({
                    "index": int(idx),
                    "similarity": float(similarities[idx]),
                    "label": self.content_labels[idx]
                })
        
        return similar_items
    
    def optimize_content(self, content: Dict) -> Dict[str, Any]:
        """Optimize content using ML insights."""
        text = f"{content.get('title', '')} {content.get('summary', '')}"
        
        # Classify content
        classification = self.classify_content(text)
        
        # Find similar content
        similar = self.find_similar_content(text, top_k=3)
        
        # Generate optimization suggestions
        suggestions = []
        
        if classification["confidence"] < 0.7:
            suggestions.append("Content classification is uncertain - consider improving clarity")
        
        if len(similar) < 2:
            suggestions.append("Content is unique - consider adding more context")
        
        if classification["classification"] == "technical" and len(content.get("entities", [])) < 5:
            suggestions.append("Technical content should have more entities for better searchability")
        
        return {
            "classification": classification,
            "similar_content": similar,
            "optimization_suggestions": suggestions,
            "optimization_score": self._calculate_optimization_score(content, classification)
        }
    
    def _calculate_optimization_score(self, content: Dict, classification: Dict) -> float:
        """Calculate content optimization score."""
        score = 0.0
        
        # Base score from classification confidence
        score += classification["confidence"] * 0.4
        
        # Score from content completeness
        if content.get("title") and len(content.get("title", "")) > 10:
            score += 0.2
        
        if content.get("summary") and len(content.get("summary", "")) > 50:
            score += 0.2
        
        if content.get("entities") and len(content.get("entities", [])) > 3:
            score += 0.1
        
        if content.get("topics") and len(content.get("topics", [])) > 2:
            score += 0.1
        
        return min(1.0, score)


class SecurityManager:
    """Advanced security features for the crawler."""
    
    def __init__(self, secret_key: str = None):
        self.secret_key = secret_key or secrets.token_hex(32)
        self.allowed_domains = set()
        self.blocked_domains = set()
        self.rate_limits = {}
        # Generate a proper Fernet key
        from cryptography.fernet import Fernet
        self.encryption_key = Fernet.generate_key()
    
    def add_allowed_domain(self, domain: str):
        """Add domain to allowed list."""
        self.allowed_domains.add(domain)
        logger.info(f"Added allowed domain: {domain}")
    
    def add_blocked_domain(self, domain: str):
        """Add domain to blocked list."""
        self.blocked_domains.add(domain)
        logger.info(f"Added blocked domain: {domain}")
    
    def is_domain_allowed(self, url: str) -> bool:
        """Check if domain is allowed."""
        from urllib.parse import urlparse
        domain = urlparse(url).netloc
        
        if domain in self.blocked_domains:
            return False
        
        if self.allowed_domains and domain not in self.allowed_domains:
            return False
        
        return True
    
    def check_rate_limit(self, identifier: str, max_requests: int = 100, window_minutes: int = 60) -> bool:
        """Check if rate limit is exceeded."""
        now = time.time()
        window_start = now - (window_minutes * 60)
        
        if identifier not in self.rate_limits:
            self.rate_limits[identifier] = []
        
        # Remove old requests
        self.rate_limits[identifier] = [
            req_time for req_time in self.rate_limits[identifier] 
            if req_time > window_start
        ]
        
        # Check if limit exceeded
        if len(self.rate_limits[identifier]) >= max_requests:
            return False
        
        # Add current request
        self.rate_limits[identifier].append(now)
        return True
    
    def encrypt_sensitive_data(self, data: str) -> str:
        """Encrypt sensitive data."""
        from cryptography.fernet import Fernet
        f = Fernet(self.encryption_key)
        encrypted_data = f.encrypt(data.encode())
        return encrypted_data.decode()
    
    def decrypt_sensitive_data(self, encrypted_data: str, key: bytes) -> str:
        """Decrypt sensitive data."""
        from cryptography.fernet import Fernet
        f = Fernet(key)
        decrypted_data = f.decrypt(encrypted_data.encode())
        return decrypted_data.decode()
    
    def generate_api_token(self, user_id: str, expires_hours: int = 24) -> str:
        """Generate JWT API token."""
        payload = {
            "user_id": user_id,
            "exp": time.time() + (expires_hours * 3600),
            "iat": time.time()
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256")
    
    def verify_api_token(self, token: str) -> Dict[str, Any]:
        """Verify JWT API token."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            return {"valid": True, "user_id": payload.get("user_id")}
        except jwt.ExpiredSignatureError:
            return {"valid": False, "error": "Token expired"}
        except jwt.InvalidTokenError:
            return {"valid": False, "error": "Invalid token"}


class RealTimeMonitor:
    """Real-time monitoring dashboard for the crawler."""
    
    def __init__(self, port: int = 5000):
        self.port = port
        self.app = Flask(__name__)
        self.metrics_queue = queue.Queue()
        self.active_crawls = {}
        self.crawl_history = []
        self.setup_routes()
        self.monitor_thread = None
        self.is_running = False
    
    def setup_routes(self):
        """Setup Flask routes for the dashboard."""
        
        @self.app.route('/')
        def dashboard():
            return render_template('dashboard.html')
        
        @self.app.route('/api/metrics')
        def get_metrics():
            return jsonify({
                "active_crawls": len(self.active_crawls),
                "total_crawls": len(self.crawl_history),
                "current_metrics": self.get_current_metrics()
            })
        
        @self.app.route('/api/crawls')
        def get_crawls():
            return jsonify(self.crawl_history[-10:])  # Last 10 crawls
        
        @self.app.route('/api/crawls/<crawl_id>')
        def get_crawl_details(crawl_id):
            crawl = next((c for c in self.crawl_history if c.get('id') == crawl_id), None)
            if crawl:
                return jsonify(crawl)
            return jsonify({"error": "Crawl not found"}), 404
        
        @self.app.route('/api/start_crawl', methods=['POST'])
        def start_crawl():
            data = request.json
            crawl_id = str(uuid.uuid4())
            
            crawl_info = {
                "id": crawl_id,
                "url": data.get("url"),
                "started_at": time.time(),
                "status": "running",
                "pages_crawled": 0,
                "errors": []
            }
            
            self.active_crawls[crawl_id] = crawl_info
            return jsonify({"crawl_id": crawl_id, "status": "started"})
        
        @self.app.route('/api/stop_crawl/<crawl_id>', methods=['POST'])
        def stop_crawl(crawl_id):
            if crawl_id in self.active_crawls:
                self.active_crawls[crawl_id]["status"] = "stopped"
                self.crawl_history.append(self.active_crawls[crawl_id])
                del self.active_crawls[crawl_id]
                return jsonify({"status": "stopped"})
            return jsonify({"error": "Crawl not found"}), 404
    
    def start_monitoring(self):
        """Start the monitoring dashboard."""
        if not self.is_running:
            self.monitor_thread = threading.Thread(target=self._run_dashboard)
            self.monitor_thread.daemon = True
            self.monitor_thread.start()
            self.is_running = True
            logger.info(f"Real-time monitor started on port {self.port}")
    
    def _run_dashboard(self):
        """Run the Flask dashboard."""
        self.app.run(host='0.0.0.0', port=self.port, debug=False)
    
    def update_crawl_metrics(self, crawl_id: str, metrics: Dict[str, Any]):
        """Update metrics for a specific crawl."""
        if crawl_id in self.active_crawls:
            self.active_crawls[crawl_id].update(metrics)
    
    def get_current_metrics(self) -> Dict[str, Any]:
        """Get current system metrics."""
        total_pages = sum(crawl.get("pages_crawled", 0) for crawl in self.active_crawls.values())
        total_errors = sum(len(crawl.get("errors", [])) for crawl in self.active_crawls.values())
        
        return {
            "total_pages_crawled": total_pages,
            "total_errors": total_errors,
            "active_crawls": len(self.active_crawls),
            "uptime": time.time() - getattr(self, 'start_time', time.time())
        }
    
    def log_crawl_event(self, crawl_id: str, event_type: str, data: Dict[str, Any]):
        """Log a crawl event."""
        event = {
            "timestamp": time.time(),
            "crawl_id": crawl_id,
            "event_type": event_type,
            "data": data
        }
        self.metrics_queue.put(event)


class DistributedProcessor:
    """Distributed processing for multi-node crawling."""
    
    def __init__(self, node_id: str = None):
        self.node_id = node_id or f"node_{uuid.uuid4().hex[:8]}"
        self.worker_nodes = {}
        self.task_queue = queue.Queue()
        self.result_queue = queue.Queue()
        self.is_coordinator = False
    
    def register_worker_node(self, node_id: str, node_info: Dict[str, Any]):
        """Register a worker node."""
        self.worker_nodes[node_id] = {
            "id": node_id,
            "info": node_info,
            "status": "active",
            "last_seen": time.time(),
            "tasks_completed": 0
        }
        logger.info(f"Registered worker node: {node_id}")
    
    def distribute_tasks(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Distribute tasks across worker nodes."""
        if not self.worker_nodes:
            logger.warning("No worker nodes available for task distribution")
            return []
        
        # Simple round-robin distribution
        active_nodes = [node_id for node_id, node in self.worker_nodes.items() 
                       if node["status"] == "active"]
        
        if not active_nodes:
            logger.warning("No active worker nodes available")
            return []
        
        distributed_tasks = []
        for i, task in enumerate(tasks):
            node_id = active_nodes[i % len(active_nodes)]
            task["assigned_node"] = node_id
            distributed_tasks.append(task)
        
        return distributed_tasks
    
    def collect_results(self, timeout: int = 300) -> List[Dict[str, Any]]:
        """Collect results from worker nodes."""
        results = []
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                result = self.result_queue.get(timeout=1)
                results.append(result)
            except queue.Empty:
                continue
        
        return results
    
    def update_node_status(self, node_id: str, status: str):
        """Update worker node status."""
        if node_id in self.worker_nodes:
            self.worker_nodes[node_id]["status"] = status
            self.worker_nodes[node_id]["last_seen"] = time.time()
    
    def get_cluster_status(self) -> Dict[str, Any]:
        """Get cluster status information."""
        active_nodes = sum(1 for node in self.worker_nodes.values() 
                          if node["status"] == "active")
        total_tasks = self.task_queue.qsize()
        
        return {
            "node_id": self.node_id,
            "is_coordinator": self.is_coordinator,
            "total_nodes": len(self.worker_nodes),
            "active_nodes": active_nodes,
            "pending_tasks": total_tasks,
            "worker_nodes": self.worker_nodes
        }


class AdvancedAnalytics:
    """Advanced analytics and reporting for crawled content."""
    
    def __init__(self):
        self.analytics_data = {
            "content_trends": [],
            "quality_metrics": [],
            "performance_stats": [],
            "entity_relationships": {},
            "topic_distribution": {}
        }
    
    def analyze_content_trends(self, content_data: List[Dict]) -> Dict[str, Any]:
        """Analyze content trends over time."""
        if not content_data:
            return {}
        
        # Group by time periods
        time_periods = {}
        for item in content_data:
            crawled_at = item.get("crawled_at", "")
            if crawled_at:
                # Extract date (simplified)
                date = crawled_at.split("T")[0] if "T" in crawled_at else crawled_at
                if date not in time_periods:
                    time_periods[date] = []
                time_periods[date].append(item)
        
        # Calculate trends
        trends = {
            "daily_content_count": {date: len(items) for date, items in time_periods.items()},
            "content_types": self._analyze_content_types(content_data),
            "quality_trends": self._analyze_quality_trends(content_data),
            "entity_trends": self._analyze_entity_trends(content_data)
        }
        
        return trends
    
    def _analyze_content_types(self, content_data: List[Dict]) -> Dict[str, int]:
        """Analyze content type distribution."""
        type_counts = {}
        for item in content_data:
            content_type = item.get("content_type", "unknown")
            type_counts[content_type] = type_counts.get(content_type, 0) + 1
        return type_counts
    
    def _analyze_quality_trends(self, content_data: List[Dict]) -> Dict[str, float]:
        """Analyze quality trends."""
        quality_scores = []
        for item in content_data:
            if "quality_metrics" in item:
                quality_scores.append(item["quality_metrics"].get("overall_quality", 0))
        
        if not quality_scores:
            return {}
        
        return {
            "average_quality": np.mean(quality_scores),
            "quality_std": np.std(quality_scores),
            "min_quality": np.min(quality_scores),
            "max_quality": np.max(quality_scores)
        }
    
    def _analyze_entity_trends(self, content_data: List[Dict]) -> Dict[str, int]:
        """Analyze entity frequency trends."""
        entity_counts = {}
        for item in content_data:
            entities = item.get("entities", [])
            for entity in entities:
                entity_counts[entity] = entity_counts.get(entity, 0) + 1
        
        # Return top entities
        sorted_entities = sorted(entity_counts.items(), key=lambda x: x[1], reverse=True)
        return dict(sorted_entities[:20])  # Top 20 entities
    
    def generate_insights_report(self, content_data: List[Dict]) -> Dict[str, Any]:
        """Generate comprehensive insights report."""
        if not content_data:
            return {"error": "No content data available"}
        
        report = {
            "summary": {
                "total_items": len(content_data),
                "analysis_timestamp": time.time()
            },
            "content_analysis": self.analyze_content_trends(content_data),
            "quality_insights": self._generate_quality_insights(content_data),
            "entity_insights": self._generate_entity_insights(content_data),
            "recommendations": self._generate_recommendations(content_data)
        }
        
        return report
    
    def _generate_quality_insights(self, content_data: List[Dict]) -> Dict[str, Any]:
        """Generate quality insights."""
        quality_scores = []
        for item in content_data:
            if "quality_metrics" in item:
                quality_scores.append(item["quality_metrics"].get("overall_quality", 0))
        
        if not quality_scores:
            return {"message": "No quality data available"}
        
        return {
            "average_quality": np.mean(quality_scores),
            "quality_distribution": {
                "excellent": sum(1 for score in quality_scores if score > 0.8),
                "good": sum(1 for score in quality_scores if 0.6 < score <= 0.8),
                "fair": sum(1 for score in quality_scores if 0.4 < score <= 0.6),
                "poor": sum(1 for score in quality_scores if score <= 0.4)
            }
        }
    
    def _generate_entity_insights(self, content_data: List[Dict]) -> Dict[str, Any]:
        """Generate entity insights."""
        all_entities = []
        for item in content_data:
            all_entities.extend(item.get("entities", []))
        
        if not all_entities:
            return {"message": "No entities found"}
        
        entity_counts = {}
        for entity in all_entities:
            entity_counts[entity] = entity_counts.get(entity, 0) + 1
        
        return {
            "total_unique_entities": len(entity_counts),
            "most_common_entities": dict(sorted(entity_counts.items(), key=lambda x: x[1], reverse=True)[:10]),
            "entity_diversity": len(entity_counts) / len(all_entities) if all_entities else 0
        }
    
    def _generate_recommendations(self, content_data: List[Dict]) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []
        
        # Analyze content quality
        quality_scores = []
        for item in content_data:
            if "quality_metrics" in item:
                quality_scores.append(item["quality_metrics"].get("overall_quality", 0))
        
        if quality_scores and np.mean(quality_scores) < 0.6:
            recommendations.append("Content quality is below average - consider improving content extraction and processing")
        
        # Analyze entity coverage
        items_with_entities = sum(1 for item in content_data if item.get("entities"))
        if items_with_entities / len(content_data) < 0.8:
            recommendations.append("Entity extraction coverage is low - consider improving entity extraction algorithms")
        
        # Analyze content diversity
        content_types = set(item.get("content_type", "unknown") for item in content_data)
        if len(content_types) < 3:
            recommendations.append("Content diversity is low - consider crawling more varied content types")
        
        return recommendations


class IncrementalUpdateManager:
    """Manages incremental updates and delta processing."""
    
    def __init__(self, storage_path: str = "crawl_state"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        self.state_file = self.storage_path / "crawl_state.json"
        self.delta_file = self.storage_path / "delta_changes.json"
    
    def save_crawl_state(self, crawl_data: Dict, project_name: str):
        """Save current crawl state for future comparison."""
        state = {
            "project_name": project_name,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "pages": {page["url"]: page for page in crawl_data.get("pages", [])},
            "files": {file["file_path"]: file for file in crawl_data.get("files", [])},
            "content_hashes": crawl_data.get("content_hashes", set()),
            "visited_urls": crawl_data.get("visited", set())
        }
        
        with open(self.state_file, 'w') as f:
            json.dump(state, f, indent=2, default=str)
        
        logger.info(f"Crawl state saved for {project_name}")
    
    def load_crawl_state(self, project_name: str) -> Optional[Dict]:
        """Load previous crawl state."""
        if not self.state_file.exists():
            return None
        
        try:
            with open(self.state_file, 'r') as f:
                state = json.load(f)
            
            if state.get("project_name") != project_name:
                return None
            
            return state
        except Exception as e:
            logger.warning(f"Failed to load crawl state: {e}")
            return None
    
    def calculate_delta(self, old_data: Dict, new_data: Dict) -> Dict[str, Any]:
        """Calculate delta between old and new crawl data."""
        delta = {
            "added_pages": [],
            "updated_pages": [],
            "removed_pages": [],
            "added_files": [],
            "updated_files": [],
            "removed_files": [],
            "changes_summary": {}
        }
        
        # Compare pages
        old_pages = {page["url"]: page for page in old_data.get("pages", [])}
        new_pages = {page["url"]: page for page in new_data.get("pages", [])}
        
        for url, new_page in new_pages.items():
            if url not in old_pages:
                delta["added_pages"].append(new_page)
            else:
                old_page = old_pages[url]
                if self._has_content_changed(old_page, new_page):
                    delta["updated_pages"].append({
                        "url": url,
                        "old_hash": old_page.get("content_hash"),
                        "new_hash": new_page.get("content_hash"),
                        "changes": self._get_content_diff(old_page, new_page)
                    })
        
        for url, old_page in old_pages.items():
            if url not in new_pages:
                delta["removed_pages"].append(old_page)
        
        # Compare files (for Git repositories)
        old_files = {file["file_path"]: file for file in old_data.get("files", [])}
        new_files = {file["file_path"]: file for file in new_data.get("files", [])}
        
        for file_path, new_file in new_files.items():
            if file_path not in old_files:
                delta["added_files"].append(new_file)
            else:
                old_file = old_files[file_path]
                if self._has_content_changed(old_file, new_file):
                    delta["updated_files"].append({
                        "file_path": file_path,
                        "old_hash": old_file.get("content_hash"),
                        "new_hash": new_file.get("content_hash"),
                        "changes": self._get_content_diff(old_file, new_file)
                    })
        
        for file_path, old_file in old_files.items():
            if file_path not in new_files:
                delta["removed_files"].append(old_file)
        
        # Generate summary
        delta["changes_summary"] = {
            "total_changes": len(delta["added_pages"]) + len(delta["updated_pages"]) + 
                           len(delta["removed_pages"]) + len(delta["added_files"]) + 
                           len(delta["updated_files"]) + len(delta["removed_files"]),
            "pages_changed": len(delta["added_pages"]) + len(delta["updated_pages"]) + len(delta["removed_pages"]),
            "files_changed": len(delta["added_files"]) + len(delta["updated_files"]) + len(delta["removed_files"])
        }
        
        return delta
    
    def _has_content_changed(self, old_item: Dict, new_item: Dict) -> bool:
        """Check if content has changed between two items."""
        old_hash = old_item.get("content_hash", "")
        new_hash = new_item.get("content_hash", "")
        return old_hash != new_hash
    
    def _get_content_diff(self, old_item: Dict, new_item: Dict) -> List[str]:
        """Get content differences between two items."""
        old_content = " ".join(old_item.get("paragraphs", []))
        new_content = " ".join(new_item.get("paragraphs", []))
        
        if not old_content or not new_content:
            return ["Content structure changed"]
        
        diff = list(difflib.unified_diff(
            old_content.splitlines(keepends=True),
            new_content.splitlines(keepends=True),
            fromfile="old",
            tofile="new",
            lineterm=""
        ))
        
        return diff[:10]  # Limit to first 10 changes
    
    def save_delta(self, delta: Dict[str, Any], project_name: str):
        """Save delta information."""
        delta_info = {
            "project_name": project_name,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "delta": delta
        }
        
        with open(self.delta_file, 'w') as f:
            json.dump(delta_info, f, indent=2, default=str)
        
        logger.info(f"Delta saved for {project_name}: {delta['changes_summary']['total_changes']} changes")


class ContentDeduplicator:
    """Smart content deduplication and merging."""
    
    def __init__(self, similarity_threshold: float = 0.8):
        self.similarity_threshold = similarity_threshold
        self.content_signatures = {}  # content_hash -> signature
    
    def deduplicate_content(self, items: List[Dict]) -> List[Dict]:
        """Remove duplicate content and merge similar items."""
        if not items:
            return items
        
        # Group items by content type
        content_groups = {}
        for item in items:
            content_type = item.get("content_type", "unknown")
            if content_type not in content_groups:
                content_groups[content_type] = []
            content_groups[content_type].append(item)
        
        deduplicated = []
        
        for content_type, group_items in content_groups.items():
            if content_type == "code":
                # For code, use exact matching
                deduplicated.extend(self._deduplicate_code(group_items))
            else:
                # For text, use similarity matching
                deduplicated.extend(self._deduplicate_text(group_items))
        
        return deduplicated
    
    def _deduplicate_code(self, items: List[Dict]) -> List[Dict]:
        """Deduplicate code content using exact matching."""
        seen_hashes = set()
        deduplicated = []
        
        for item in items:
            content_hash = item.get("content_hash", "")
            if content_hash and content_hash not in seen_hashes:
                seen_hashes.add(content_hash)
                deduplicated.append(item)
            elif not content_hash:
                # If no hash, use content signature
                signature = self._get_content_signature(item)
                if signature not in self.content_signatures:
                    self.content_signatures[signature] = item
                    deduplicated.append(item)
        
        return deduplicated
    
    def _deduplicate_text(self, items: List[Dict]) -> List[Dict]:
        """Deduplicate text content using similarity matching."""
        if len(items) <= 1:
            return items
        
        # Create content signatures
        signatures = []
        for i, item in enumerate(items):
            signature = self._get_content_signature(item)
            signatures.append((i, signature, item))
        
        # Find similar items
        similar_groups = []
        processed = set()
        
        for i, (idx1, sig1, item1) in enumerate(signatures):
            if idx1 in processed:
                continue
            
            similar_group = [item1]
            processed.add(idx1)
            
            for j, (idx2, sig2, item2) in enumerate(signatures[i+1:], i+1):
                if idx2 in processed:
                    continue
                
                similarity = self._calculate_similarity(sig1, sig2)
                if similarity >= self.similarity_threshold:
                    similar_group.append(item2)
                    processed.add(idx2)
            
            similar_groups.append(similar_group)
        
        # Merge similar groups
        deduplicated = []
        for group in similar_groups:
            if len(group) == 1:
                deduplicated.append(group[0])
            else:
                merged_item = self._merge_similar_items(group)
                deduplicated.append(merged_item)
        
        return deduplicated
    
    def _get_content_signature(self, item: Dict) -> str:
        """Get content signature for similarity comparison."""
        content_parts = []
        
        # Add title
        if "title" in item:
            content_parts.append(item["title"].lower())
        
        # Add summary
        if "summary" in item:
            content_parts.append(item["summary"].lower())
        
        # Add key entities
        if "entities" in item:
            content_parts.extend([e.lower() for e in item["entities"][:5]])
        
        # Add topics
        if "topics" in item:
            content_parts.extend([t.lower() for t in item["topics"][:3]])
        
        return " ".join(content_parts)
    
    def _calculate_similarity(self, sig1: str, sig2: str) -> float:
        """Calculate similarity between two content signatures."""
        if not sig1 or not sig2:
            return 0.0
        
        words1 = set(sig1.split())
        words2 = set(sig2.split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1 & words2
        union = words1 | words2
        
        return len(intersection) / len(union) if union else 0.0
    
    def _merge_similar_items(self, items: List[Dict]) -> Dict:
        """Merge similar items into a single item."""
        if not items:
            return {}
        
        if len(items) == 1:
            return items[0]
        
        # Use the first item as base
        merged = items[0].copy()
        
        # Merge entities
        all_entities = set(merged.get("entities", []))
        for item in items[1:]:
            all_entities.update(item.get("entities", []))
        merged["entities"] = list(all_entities)
        
        # Merge topics
        all_topics = set(merged.get("topics", []))
        for item in items[1:]:
            all_topics.update(item.get("topics", []))
        merged["topics"] = list(all_topics)
        
        # Merge key points
        all_key_points = set(merged.get("key_points", []))
        for item in items[1:]:
            all_key_points.update(item.get("key_points", []))
        merged["key_points"] = list(all_key_points)
        
        # Add merge metadata
        merged["merged_from"] = [item.get("url", item.get("file_path", "unknown")) for item in items]
        merged["merge_count"] = len(items)
        
        return merged


class PerformanceMonitor:
    """Real-time performance monitoring and metrics."""
    
    def __init__(self):
        self.metrics = {
            "start_time": None,
            "end_time": None,
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "llm_calls": 0,
            "llm_tokens_used": 0,
            "bytes_processed": 0,
            "compression_savings": 0,
            "quality_scores": [],
            "processing_times": []
        }
        self.start_time = None
        self.is_monitoring = False
    
    def start_monitoring(self):
        """Start performance monitoring."""
        self.start_time = time.time()
        self.metrics["start_time"] = datetime.now(timezone.utc).isoformat()
        self.is_monitoring = True
        logger.info("Performance monitoring started")
    
    def stop_monitoring(self):
        """Stop performance monitoring."""
        if self.start_time:
            self.metrics["end_time"] = datetime.now(timezone.utc).isoformat()
            self.metrics["total_duration"] = time.time() - self.start_time
            logger.info(f"Performance monitoring stopped. Duration: {self.metrics['total_duration']:.2f}s")
        self.is_monitoring = False
    
    def record_request(self, success: bool = True):
        """Record a request."""
        self.metrics["total_requests"] += 1
        if success:
            self.metrics["successful_requests"] += 1
        else:
            self.metrics["failed_requests"] += 1
    
    def record_cache_operation(self, hit: bool = True):
        """Record a cache operation."""
        if hit:
            self.metrics["cache_hits"] += 1
        else:
            self.metrics["cache_misses"] += 1
    
    def record_llm_call(self, tokens_used: int = 0):
        """Record an LLM API call."""
        self.metrics["llm_calls"] += 1
        self.metrics["llm_tokens_used"] += tokens_used
    
    def record_bytes_processed(self, bytes_count: int):
        """Record bytes processed."""
        self.metrics["bytes_processed"] += bytes_count
    
    def record_compression_savings(self, original_size: int, compressed_size: int):
        """Record compression savings."""
        savings = original_size - compressed_size
        self.metrics["compression_savings"] += savings
    
    def record_quality_score(self, score: float):
        """Record a quality score."""
        self.metrics["quality_scores"].append(score)
    
    def record_processing_time(self, duration: float):
        """Record processing time for an item."""
        self.metrics["processing_times"].append(duration)
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary."""
        if not self.metrics["total_requests"]:
            return {"status": "No data collected"}
        
        success_rate = (self.metrics["successful_requests"] / self.metrics["total_requests"]) * 100
        cache_hit_rate = (self.metrics["cache_hits"] / (self.metrics["cache_hits"] + self.metrics["cache_misses"])) * 100 if (self.metrics["cache_hits"] + self.metrics["cache_misses"]) > 0 else 0
        
        avg_quality = sum(self.metrics["quality_scores"]) / len(self.metrics["quality_scores"]) if self.metrics["quality_scores"] else 0
        avg_processing_time = sum(self.metrics["processing_times"]) / len(self.metrics["processing_times"]) if self.metrics["processing_times"] else 0
        
        return {
            "duration": self.metrics.get("total_duration", 0),
            "total_requests": self.metrics["total_requests"],
            "success_rate": f"{success_rate:.1f}%",
            "cache_hit_rate": f"{cache_hit_rate:.1f}%",
            "llm_calls": self.metrics["llm_calls"],
            "llm_tokens_used": self.metrics["llm_tokens_used"],
            "bytes_processed": self.metrics["bytes_processed"],
            "compression_savings": self.metrics["compression_savings"],
            "avg_quality_score": f"{avg_quality:.2f}",
            "avg_processing_time": f"{avg_processing_time:.2f}s"
        }


@dataclass
class CrawlConfig:
    """Configuration for web crawling."""
    max_depth: int = 2
    max_pages: int = 20
    max_concurrent: int = 5
    delay_between_requests: float = 0.5
    timeout: int = 30
    user_agent: str = "MCP-Crawler/1.0"
    allowed_domains: Optional[List[str]] = None
    excluded_paths: List[str] = None
    min_content_length: int = 100
    llm_model: str = "gpt-4o-mini"
    # Memory management
    memory_batch_size: int = 10  # Process pages in batches
    max_memory_pages: int = 100  # Max pages to keep in memory
    enable_streaming: bool = True  # Stream results instead of storing all
    
    # JavaScript rendering
    enable_js_rendering: bool = True  # Enable JavaScript rendering with Playwright
    js_wait_time: int = 3  # Seconds to wait for JS content to load
    js_timeout: int = 30  # Timeout for JS rendering
    fallback_to_html: bool = True  # Fallback to HTML if JS fails
    
    # Timeout protection
    max_crawl_time: int = 300  # Maximum total crawl time in seconds (5 minutes)
    url_timeout: int = 120  # Timeout per URL in seconds (2 minutes)
    llm_timeout: int = 60  # Timeout for LLM API calls in seconds (1 minute)
    
    # Git repository crawling
    enable_git_crawling: bool = True  # Enable Git repository crawling
    git_max_files: int = 100  # Maximum number of files to process from Git repo
    git_max_file_size: int = 100000  # Maximum file size in bytes (100KB)
    git_excluded_extensions: List[str] = None  # File extensions to exclude
    git_excluded_directories: List[str] = None  # Directories to exclude
    git_include_binary: bool = False  # Include binary files
    git_analyze_commits: bool = True  # Analyze commit history
    git_max_commits: int = 50  # Maximum number of commits to analyze
    
    # Caching and performance
    enable_caching: bool = True  # Enable intelligent caching
    cache_max_size: int = 1000  # Maximum cache entries
    cache_ttl_seconds: int = 3600  # Cache time-to-live in seconds
    enable_progress_tracking: bool = True  # Enable progress tracking
    processing_batch_size: int = 5  # Batch size for parallel processing
    enable_compression: bool = True  # Enable content compression
    
    # Content analysis and quality
    enable_quality_analysis: bool = True  # Enable content quality analysis
    enable_cross_reference_analysis: bool = True  # Enable cross-reference analysis
    compression_method: str = "gzip"  # Compression method: gzip, zlib, none
    quality_threshold: float = 0.5  # Minimum quality score for content
    enable_relationship_mapping: bool = True  # Enable entity relationship mapping
    
    # Advanced features
    enable_incremental_updates: bool = True  # Enable incremental update processing
    enable_deduplication: bool = True  # Enable content deduplication
    similarity_threshold: float = 0.8  # Similarity threshold for deduplication
    enable_performance_monitoring: bool = True  # Enable performance monitoring
    state_storage_path: str = "crawl_state"  # Path for storing crawl state
    
    # Phase 4 features
    enable_advanced_code_analysis: bool = True  # Enable advanced code analysis
    enable_content_validation: bool = True  # Enable content validation
    enable_rate_limiting: bool = True  # Enable rate limiting for API calls
    max_requests_per_minute: int = 60  # Maximum requests per minute
    max_retries: int = 3  # Maximum retry attempts
    enable_export_import: bool = True  # Enable export/import functionality
    export_formats: List[str] = None  # Supported export formats
    enable_plugin_system: bool = True  # Enable plugin system
    
    # Phase 5 features
    enable_ml_classification: bool = True  # Enable ML content classification
    enable_security_features: bool = True  # Enable security features
    enable_real_time_monitoring: bool = True  # Enable real-time monitoring dashboard
    monitoring_port: int = 5000  # Port for monitoring dashboard
    enable_distributed_processing: bool = False  # Enable distributed processing
    enable_advanced_analytics: bool = True  # Enable advanced analytics
    security_secret_key: str = None  # Secret key for security features
    allowed_domains: List[str] = None  # Allowed domains for crawling
    blocked_domains: List[str] = None  # Blocked domains for crawling
    
    def __post_init__(self):
        if self.excluded_paths is None:
            self.excluded_paths = [
                '/api/', '/admin/', '/login/', '/logout/', '/register/',
                '/search?', '/tag/', '/category/', '/author/',
                '.pdf', '.doc', '.docx', '.zip', '.tar', '.gz'
            ]
        
        if self.git_excluded_extensions is None:
            self.git_excluded_extensions = [
                '.pyc', '.pyo', '.pyd', '.so', '.dll', '.exe', '.bin',
                '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.ico', '.svg',
                '.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm',
                '.mp3', '.wav', '.flac', '.aac', '.ogg',
                '.zip', '.tar', '.gz', '.rar', '.7z',
                '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx'
            ]
        
        if self.git_excluded_directories is None:
            self.git_excluded_directories = [
                '.git', '__pycache__', 'node_modules', '.venv', 'venv',
                'env', '.env', 'build', 'dist', 'target', 'out',
                '.idea', '.vscode', '.vs', '.sublime-text',
                'coverage', '.coverage', 'htmlcov', '.pytest_cache',
                '.mypy_cache', '.tox', '.cache', 'logs', 'log'
            ]


class GraphitiCrawler:
    """Enhanced web crawler that integrates with Graphiti MCP server."""
    
    def __init__(self, config: CrawlConfig = None):
        self.config = config or CrawlConfig()
        self.client = AsyncOpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.session: Optional[aiohttp.ClientSession] = None
        self.visited: Set[str] = set()
        self.content_hashes: Set[str] = set()
        self.semaphore = asyncio.Semaphore(self.config.max_concurrent)
        self.playwright = None
        self.browser = None
        
        # Initialize caching and progress tracking
        if self.config.enable_caching:
            self.cache = SmartCache(
                max_size=self.config.cache_max_size,
                ttl_seconds=self.config.cache_ttl_seconds
            )
        else:
            self.cache = None
        
        self.progress_tracker: Optional[ProgressTracker] = None
        
        # Initialize analysis tools
        self.quality_analyzer = QualityAnalyzer() if self.config.enable_quality_analysis else None
        self.compressor = ContentCompressor() if self.config.enable_compression else None
        self.cross_ref_analyzer = CrossReferenceAnalyzer() if self.config.enable_cross_reference_analysis else None
        
        # Initialize advanced features
        self.incremental_manager = IncrementalUpdateManager(self.config.state_storage_path) if self.config.enable_incremental_updates else None
        self.deduplicator = ContentDeduplicator(self.config.similarity_threshold) if self.config.enable_deduplication else None
        self.performance_monitor = PerformanceMonitor() if self.config.enable_performance_monitoring else None
        
        # Initialize Phase 4 features
        self.advanced_code_analyzer = AdvancedCodeAnalyzer() if self.config.enable_advanced_code_analysis else None
        self.content_validator = ContentValidator() if self.config.enable_content_validation else None
        self.rate_limiter = RateLimiter(self.config.max_requests_per_minute, self.config.max_retries) if self.config.enable_rate_limiting else None
        self.export_manager = ExportImportManager() if self.config.enable_export_import else None
        self.plugin_manager = PluginManager() if self.config.enable_plugin_system else None
        
        # Initialize Phase 5 features
        self.ml_classifier = MLContentClassifier() if self.config.enable_ml_classification else None
        self.security_manager = SecurityManager(self.config.security_secret_key) if self.config.enable_security_features else None
        self.real_time_monitor = RealTimeMonitor(self.config.monitoring_port) if self.config.enable_real_time_monitoring else None
        self.distributed_processor = DistributedProcessor() if self.config.enable_distributed_processing else None
        self.advanced_analytics = AdvancedAnalytics() if self.config.enable_advanced_analytics else None
        
        # Configure security settings
        if self.security_manager:
            if self.config.allowed_domains:
                for domain in self.config.allowed_domains:
                    self.security_manager.add_allowed_domain(domain)
            if self.config.blocked_domains:
                for domain in self.config.blocked_domains:
                    self.security_manager.add_blocked_domain(domain)
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=self.config.timeout),
            headers={'User-Agent': self.config.user_agent}
        )
        
        # Initialize Playwright if JS rendering is enabled
        if self.config.enable_js_rendering and PLAYWRIGHT_AVAILABLE:
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(
                headless=True,
                args=['--no-sandbox', '--disable-dev-shm-usage']
            )
        
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
        
        # Clean up Playwright
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

    def _extract_json_from_response(self, response_text: str) -> Dict:
        """Extract JSON from LLM response, handling various formats."""
        import re
        
        # Clean up the response text
        response_text = response_text.strip()
        
        # Try to find JSON in the response using multiple patterns
        json_patterns = [
            r'```json\s*(\{.*?\})\s*```',  # JSON in code blocks
            r'```\s*(\{.*?\})\s*```',     # JSON in generic code blocks
            r'(\{[^{}]*"gist"[^{}]*\})',  # JSON with gist field
            r'(\{.*?\})',                  # Any JSON object
        ]
        
        for pattern in json_patterns:
            matches = re.findall(pattern, response_text, re.DOTALL)
            for match in matches:
                try:
                    # Clean up the match
                    cleaned_match = match.strip()
                    # Remove any trailing commas before closing braces
                    cleaned_match = re.sub(r',\s*}', '}', cleaned_match)
                    cleaned_match = re.sub(r',\s*]', ']', cleaned_match)
                    
                    result = json.loads(cleaned_match)
                    # Validate that it has the expected structure
                    if isinstance(result, dict) and 'gist' in result:
                        return result
                except json.JSONDecodeError as e:
                    logger.debug(f"JSON decode error for pattern {pattern}: {e}")
                    continue
        
        # If no JSON found, try to parse the entire response
        try:
            result = json.loads(response_text)
            if isinstance(result, dict) and 'gist' in result:
                return result
        except json.JSONDecodeError:
            pass
        
        # Try to fix common JSON issues
        try:
            # Remove any text before the first {
            start_idx = response_text.find('{')
            if start_idx != -1:
                json_part = response_text[start_idx:]
                # Remove any text after the last }
                end_idx = json_part.rfind('}')
                if end_idx != -1:
                    json_part = json_part[:end_idx + 1]
                    result = json.loads(json_part)
                    if isinstance(result, dict) and 'gist' in result:
                        return result
        except json.JSONDecodeError:
            pass
        
        # If still no JSON, return None to trigger fallback
        return None

    def _create_fallback_summary(self, text: str) -> Dict:
        """Create a fallback summary when LLM fails."""
        return {
            "gist": text[:200] + "..." if len(text) > 200 else text,
            "entities": [],
            "topics": [],
            "key_points": [],
            "content_type": "unknown"
        }
    
    def _estimate_tokens(self, text: str) -> int:
        """Estimate token count for text (rough approximation: 1 token ≈ 4 characters)."""
        return len(text) // 4
    
    def _chunk_content_for_llm(self, text: str, max_tokens: int = 1500) -> List[str]:
        """Split content into chunks that fit within token limits."""
        chunks = []
        current_chunk = ""
        
        # Split by sentences first
        sentences = text.split('. ')
        
        for sentence in sentences:
            # Add period back if it was removed by split
            if not sentence.endswith('.') and sentence.strip():
                sentence += '.'
            
            # Check if adding this sentence would exceed token limit
            test_chunk = current_chunk + " " + sentence if current_chunk else sentence
            if self._estimate_tokens(test_chunk) > max_tokens:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    current_chunk = sentence
                else:
                    # Single sentence is too long, truncate it
                    truncated = sentence[:max_tokens * 4]  # 4 chars per token
                    chunks.append(truncated.strip())
                    current_chunk = ""
            else:
                current_chunk = test_chunk
        
        # Add the last chunk if it exists
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        return chunks

    def test_json_parsing(self) -> bool:
        """Test the JSON parsing function with sample responses."""
        test_cases = [
            # Valid JSON
            '{"gist": "Test summary", "entities": ["test"], "topics": ["topic"], "key_points": ["point"], "content_type": "documentation"}',
            # JSON in code block
            '```json\n{"gist": "Test summary", "entities": ["test"], "topics": ["topic"], "key_points": ["point"], "content_type": "documentation"}\n```',
            # JSON with extra text
            'Here is the analysis:\n{"gist": "Test summary", "entities": ["test"], "topics": ["topic"], "key_points": ["point"], "content_type": "documentation"}\nEnd of analysis',
            # Malformed JSON (should fail)
            '{"gist": "Test summary", "entities": ["test"], "topics": ["topic"], "key_points": ["point"], "content_type": "documentation",}',
        ]
        
        for i, test_case in enumerate(test_cases):
            result = self._extract_json_from_response(test_case)
            if i < 3:  # First 3 should succeed
                if result is None:
                    logger.error(f"Test case {i+1} failed: Expected JSON but got None")
                    return False
                if not isinstance(result, dict) or 'gist' not in result:
                    logger.error(f"Test case {i+1} failed: Invalid result structure")
                    return False
            else:  # Last one should fail gracefully
                if result is not None:
                    logger.warning(f"Test case {i+1}: Expected failure but got result: {result}")
        
        logger.info("JSON parsing tests passed")
        return True

    async def summarize_with_llm(self, text: str, context: str = "") -> Dict:
        """Summarize text using OpenAI API with robust JSON parsing."""
        # Check cache first
        content_hash = self.get_content_hash(text + context)
        
        if self.cache:
            cached_result = self.cache.get(f"llm_{content_hash}")
            if cached_result:
                logger.debug(f"Cache hit for LLM analysis: {content_hash[:8]}")
                return cached_result
        
        try:
            # Use smaller model for initial classification with conservative token limits
            if len(text) < 1000:
                model = "gpt-4o-mini"
                max_tokens = 300  # Reduced to prevent token overflow
            else:
                model = "gpt-4o-mini"  # Use smaller model for all content
                max_tokens = 500  # Reduced to prevent token overflow
            
            system_prompt = """You are a web content analyzer. You MUST respond with valid JSON only. 
            Extract key information and return a JSON object with these exact fields:
            {
                "gist": "A concise summary of the main content",
                "entities": ["list", "of", "important", "entities"],
                "topics": ["list", "of", "main", "topics"],
                "key_points": ["key", "point", "1", "key", "point", "2"],
                "content_type": "documentation|blog|tutorial|reference|guide|other"
            }
            
            IMPORTANT: Return ONLY the JSON object, no markdown, no explanations, no code blocks."""
            
            # Use token-aware content chunking
            content_chunks = self._chunk_content_for_llm(text, max_tokens=1200)  # Leave room for context
            if not content_chunks:
                logger.warning("No content chunks generated, using fallback")
                result = self._create_fallback_summary(text)
                if self.cache:
                    self.cache.set(f"llm_{content_hash}", result)
                return result
            
            # Use the first chunk for analysis (most important content)
            content_to_analyze = content_chunks[0]
            user_prompt = f"Context: {context}\n\nContent to analyze:\n{content_to_analyze}"
            
            # Add timeout protection for LLM API calls
            try:
                response = await asyncio.wait_for(
                    self.client.chat.completions.create(
                        model=model,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        temperature=0.1,  # Lower temperature for more consistent JSON
                        max_tokens=max_tokens
                    ),
                    timeout=self.config.llm_timeout  # Configurable timeout for LLM calls
                )
            except asyncio.TimeoutError:
                logger.warning("LLM API call timed out, using fallback")
                result = self._create_fallback_summary(text)
                if not hasattr(self, '_llm_cache'):
                    self._llm_cache = {}
                self._llm_cache[content_hash] = result
                return result
            
            response_text = response.choices[0].message.content.strip()
            logger.debug(f"LLM Response: {response_text[:200]}...")
            
            # Try to extract JSON from the response
            result = self._extract_json_from_response(response_text)
            
            if result is None:
                logger.warning(f"Failed to extract JSON from LLM response: {response_text[:100]}...")
                result = self._create_fallback_summary(text)
            else:
                # Validate that we have the required fields
                required_fields = ["gist", "entities", "topics", "key_points", "content_type"]
                for field in required_fields:
                    if field not in result:
                        result[field] = "" if field == "gist" else []
                
                logger.debug(f"Successfully parsed LLM response: {result}")
            
            # Cache result
            if self.cache:
                self.cache.set(f"llm_{content_hash}", result)
            
            return result
            
        except Exception as e:
            logger.error(f"LLM summarization failed: {e}")
            result = self._create_fallback_summary(text)
            
            # Cache fallback result
            if self.cache:
                self.cache.set(f"llm_{content_hash}", result)
            
            return result


    def extract_text_blocks(self, soup: BeautifulSoup, max_blocks: int = 10) -> List[str]:
        """Extract meaningful text blocks from HTML with enhanced content detection and token management."""
        blocks = []
        
        # Remove unwanted elements first
        for unwanted in soup(['script', 'style', 'nav', 'footer', 'header', 'aside', 'noscript', 'form']):
            unwanted.decompose()
        
        # Enhanced content selectors for documentation sites
        content_selectors = [
            # Documentation-specific selectors
            ("article", 15),
            ("main", 12),
            ("[role='main']", 12),
            (".documentation", 11),
            (".docs-content", 11),
            (".content", 10),
            (".markdown", 10),
            (".prose", 10),
            (".doc-content", 10),
            (".page-content", 10),
            (".post", 9),
            (".article", 9),
            (".tutorial", 9),
            (".guide", 9),
            (".manual", 9),
            ("section", 8),
            (".section", 8),
            (".chapter", 8),
            (".lesson", 8),
            # Headings with higher priority
            ("h1", 7),
            ("h2", 6),
            ("h3", 5),
            ("h4", 4),
            # Code and technical content
            ("pre", 8),
            ("code", 6),
            (".code", 7),
            (".highlight", 7),
            (".syntax", 7),
            # Lists and structured content
            ("ol", 5),
            ("ul", 5),
            ("li", 3),
            # Regular content
            ("p", 4),
            ("blockquote", 3),
            ("div", 2)
        ]
        
        # Extract content with enhanced scoring
        scored_content = []
        
        for selector, weight in content_selectors:
            for tag in soup.select(selector):
                text = tag.get_text(" ", strip=True)
                if len(text.split()) >= 3 and len(text) >= self.config.min_content_length:
                    # Clean up the text
                    text = re.sub(r'\s+', ' ', text)
                    
                    # Enhanced scoring based on content type and length
                    content_length = len(text)
                    word_count = len(text.split())
                    
                    # Bonus for code content
                    if tag.name in ['pre', 'code'] or 'code' in tag.get('class', []):
                        weight *= 1.5
                    
                    # Bonus for documentation keywords
                    doc_keywords = ['tutorial', 'guide', 'documentation', 'api', 'reference', 'example', 'usage']
                    if any(keyword in text.lower() for keyword in doc_keywords):
                        weight *= 1.3
                    
                    # Calculate final score
                    score = weight * min(content_length, 2000) / 2000 * min(word_count, 100) / 100
                    # Limit text length to prevent token overflow (roughly 1500 tokens max)
                    scored_content.append((score, text[:2000]))  # Reduced max length for token safety
        
        # Sort by score and take top blocks
        scored_content.sort(key=lambda x: x[0], reverse=True)
        
        # Remove duplicates while preserving order and manage total token count
        seen_texts = set()
        total_chars = 0
        max_total_chars = 8000  # Roughly 2000 tokens total
        
        for _, text in scored_content[:max_blocks * 2]:  # Get more candidates
            if text not in seen_texts and len(text.strip()) > 50:
                # Check if adding this text would exceed our token limit
                if total_chars + len(text) > max_total_chars:
                    break
                    
                seen_texts.add(text)
                blocks.append(text)
                total_chars += len(text)
                if len(blocks) >= max_blocks:
                    break
            
        return blocks

    async def fetch_page_with_js(self, url: str) -> Optional[Dict]:
        """Fetch and parse a page using Playwright for JavaScript rendering."""
        if not self.browser or not PLAYWRIGHT_AVAILABLE:
            return None
            
        try:
            page = await self.browser.new_page()
            
            # Set user agent and viewport
            await page.set_extra_http_headers({'User-Agent': self.config.user_agent})
            await page.set_viewport_size({"width": 1920, "height": 1080})
            
            # Navigate to page with timeout
            await page.goto(url, wait_until='networkidle', timeout=self.config.js_timeout * 1000)
            
            # Wait for content to load
            await asyncio.sleep(self.config.js_wait_time)
            
            # Wait for common documentation content selectors
            try:
                await page.wait_for_selector('article, main, [role="main"], .content, .documentation', timeout=5000)
            except:
                pass  # Continue even if selectors not found
            
            # Get the rendered HTML
            html = await page.content()
            await page.close()
            
            # Parse with BeautifulSoup
            soup = BeautifulSoup(html, 'html.parser')
            
            # Extract metadata
            title = soup.find('title')
            title_text = title.get_text().strip() if title else ""
            
            desc_tag = soup.find("meta", attrs={"name": "description"})
            description = desc_tag.get("content", "").strip() if desc_tag else ""
            
            # Extract main content using enhanced selectors
            blocks = self.extract_text_blocks(soup)
            if not blocks:
                logger.info(f"No meaningful content found with JS rendering: {url}")
                return None
                
            # Check for content duplication
            content_text = " ".join(blocks)
            content_hash = self.get_content_hash(content_text)
            if content_hash in self.content_hashes:
                logger.info(f"Duplicate content detected (JS): {url}")
                return None
            self.content_hashes.add(content_hash)
            
            # Summarize content
            context = f"Page: {title_text}\nURL: {url}\nRendered with JavaScript"
            summary_data = await self.summarize_with_llm(content_text, context)
            
            # Extract links
            links = []
            for tag in soup.find_all("a", href=True):
                href = tag["href"]
                full_url = urljoin(url, href)
                if self.should_crawl_url(full_url, urlparse(url).netloc):
                    links.append(full_url)
            
                    page_data = {
                        "url": url,
                        "title": title_text,
                        "description": description,
                        "summary": summary_data.get("gist", ""),
                        "entities": summary_data.get("entities", []),
                        "topics": summary_data.get("topics", []),
                        "key_points": summary_data.get("key_points", []),
                        "content_type": summary_data.get("content_type", "unknown"),
                        "paragraphs": blocks,
                        "links": sorted(set(links)),
                        "crawled_at": datetime.now(timezone.utc).isoformat(),
                        "content_hash": content_hash,
                        "rendered_with_js": True
                    }
                    
                    # Add quality analysis if enabled
                    if self.quality_analyzer:
                        content_text = " ".join(blocks)
                        quality_metrics = self.quality_analyzer.analyze_content_quality(
                            content_text, 
                            summary_data.get("content_type", "text")
                        )
                        page_data["quality_metrics"] = quality_metrics
                    
                    # Add compression if enabled
                    if self.compressor and self.config.enable_compression:
                        compressed_content = self.compressor.compress_text(
                            content_text, 
                            self.config.compression_method
                        )
                        page_data["compressed_content"] = compressed_content
                        page_data["compression_ratio"] = self.compressor.get_compression_ratio(
                            content_text, compressed_content
                        )
                    
                    return page_data
            
        except Exception as e:
            logger.error(f"Error fetching {url} with JS rendering: {e}")
            return None

    def should_crawl_url(self, url: str, base_domain: str) -> bool:
        """Check if URL should be crawled based on configuration."""
        parsed = urlparse(url)
        
        # Check domain restrictions
        if self.config.allowed_domains:
            if parsed.netloc not in self.config.allowed_domains:
                return False
        
        # Check excluded paths
        for excluded in self.config.excluded_paths:
            if excluded in url:
                return False
                
        # Must be same domain
        if parsed.netloc != base_domain:
            return False
            
        # Must be HTTP/HTTPS
        if parsed.scheme not in ['http', 'https']:
            return False
            
        return True

    def get_content_hash(self, content: str) -> str:
        """Generate hash for content deduplication."""
        return hashlib.md5(content.encode()).hexdigest()

    async def fetch_page(self, url: str, max_retries: int = 3) -> Optional[Dict]:
        """Fetch and parse a single page with retry logic and JS fallback."""
        async with self.semaphore:
            # Try HTML first
            html_result = await self._fetch_page_html(url, max_retries)
            
            # If HTML fails and JS rendering is enabled, try JavaScript
            if html_result is None and self.config.enable_js_rendering and PLAYWRIGHT_AVAILABLE:
                logger.info(f"HTML extraction failed, trying JavaScript rendering for {url}")
                js_result = await self.fetch_page_with_js(url)
                if js_result is not None:
                    return js_result
            
            # If both fail and fallback is enabled, try HTML again with different approach
            if html_result is None and self.config.fallback_to_html:
                logger.info(f"Trying HTML fallback for {url}")
                return await self._fetch_page_html_fallback(url)
            
            return html_result

    async def _fetch_page_html(self, url: str, max_retries: int = 3) -> Optional[Dict]:
        """Fetch page using standard HTML approach."""
        for attempt in range(max_retries):
            try:
                await asyncio.sleep(self.config.delay_between_requests)
                
                async with self.session.get(url) as response:
                    if response.status == 429:  # Rate limited
                        wait_time = 2 ** attempt  # Exponential backoff
                        logger.warning(f"Rate limited, waiting {wait_time}s before retry {attempt + 1}")
                        await asyncio.sleep(wait_time)
                        continue
                        
                    if response.status not in [200, 301, 302]:
                        logger.warning(f"HTTP {response.status} for {url}")
                        if attempt == max_retries - 1:
                            return None
                        continue
                        
                    content_type = response.headers.get('content-type', '')
                    if 'text/html' not in content_type:
                        logger.info(f"Skipping non-HTML content: {url}")
                        return None
                        
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Extract metadata
                    title = soup.find('title')
                    title_text = title.get_text().strip() if title else ""
                    
                    desc_tag = soup.find("meta", attrs={"name": "description"})
                    description = desc_tag.get("content", "").strip() if desc_tag else ""
                    
                    # Extract main content
                    blocks = self.extract_text_blocks(soup)
                    if not blocks:
                        logger.info(f"No meaningful content found: {url}")
                        return None
                        
                    # Check for content duplication
                    content_text = " ".join(blocks)
                    content_hash = self.get_content_hash(content_text)
                    if content_hash in self.content_hashes:
                        logger.info(f"Duplicate content detected: {url}")
                        return None
                    self.content_hashes.add(content_hash)
                    
                    # Summarize content
                    context = f"Page: {title_text}\nURL: {url}"
                    summary_data = await self.summarize_with_llm(content_text, context)

                    # Extract links
                    links = []
                    for tag in soup.find_all("a", href=True):
                        href = tag["href"]
                        full_url = urljoin(url, href)
                        if self.should_crawl_url(full_url, urlparse(url).netloc):
                            links.append(full_url)
                    
                    page_data = {
                        "url": url,
                        "title": title_text,
                        "description": description,
                        "summary": summary_data.get("gist", ""),
                        "entities": summary_data.get("entities", []),
                        "topics": summary_data.get("topics", []),
                        "key_points": summary_data.get("key_points", []),
                        "content_type": summary_data.get("content_type", "unknown"),
                        "paragraphs": blocks,
                        "links": sorted(set(links)),
                        "crawled_at": datetime.now(timezone.utc).isoformat(),
                        "content_hash": content_hash,
                        "rendered_with_js": False
                    }
                    
                    # Add quality analysis if enabled
                    if self.quality_analyzer:
                        content_text = " ".join(blocks)
                        quality_metrics = self.quality_analyzer.analyze_content_quality(
                            content_text, 
                            summary_data.get("content_type", "text")
                        )
                        page_data["quality_metrics"] = quality_metrics
                    
                    # Add compression if enabled
                    if self.compressor and self.config.enable_compression:
                        compressed_content = self.compressor.compress_text(
                            content_text, 
                            self.config.compression_method
                        )
                        page_data["compressed_content"] = compressed_content
                        page_data["compression_ratio"] = self.compressor.get_compression_ratio(
                            content_text, compressed_content
                        )
                    
                    return page_data
                    
            except aiohttp.ClientError as e:
                logger.warning(f"Client error fetching {url} (attempt {attempt + 1}): {e}")
                if attempt == max_retries - 1:
                    return None
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
                
            except asyncio.TimeoutError:
                logger.warning(f"Timeout fetching {url} (attempt {attempt + 1})")
                if attempt == max_retries - 1:
                    return None
                await asyncio.sleep(2 ** attempt)

            except Exception as e:
                logger.error(f"Unexpected error fetching {url} (attempt {attempt + 1}): {e}")
                if attempt == max_retries - 1:
                    return None
                await asyncio.sleep(2 ** attempt)
        
        return None

    async def _fetch_page_html_fallback(self, url: str) -> Optional[Dict]:
        """Fallback HTML extraction with more lenient content detection."""
        try:
            async with self.session.get(url) as response:
                if response.status != 200:
                    return None
                    
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                # More lenient content extraction
                title = soup.find('title')
                title_text = title.get_text().strip() if title else ""
                
                # Try to extract any text content
                all_text = soup.get_text(" ", strip=True)
                if len(all_text) < 100:
                    return None
                
                # Create basic content blocks
                blocks = [all_text[:2000]]  # Take first 2000 chars

                return {
                    "url": url,
                    "title": title_text,
                    "description": "",
                    "summary": all_text[:200] + "...",
                    "entities": [],
                    "topics": [],
                    "key_points": [],
                    "content_type": "unknown",
                    "paragraphs": blocks,
                    "links": [],
                    "crawled_at": datetime.now(timezone.utc).isoformat(),
                    "content_hash": self.get_content_hash(all_text),
                    "rendered_with_js": False
                }
        except Exception as e:
            logger.error(f"Fallback HTML extraction failed for {url}: {e}")
            return None

    async def discover_sitemap_urls(self, base_url: str) -> List[str]:
        """Discover URLs from sitemap.xml for better coverage."""
        sitemap_urls = []
        parsed = urlparse(base_url)
        base_domain = f"{parsed.scheme}://{parsed.netloc}"
        
        # Common sitemap locations
        sitemap_locations = [
            f"{base_domain}/sitemap.xml",
            f"{base_domain}/sitemap_index.xml",
            f"{base_domain}/sitemaps/sitemap.xml",
            f"{base_domain}/docs/sitemap.xml"
        ]
        
        for sitemap_url in sitemap_locations:
            try:
                async with self.session.get(sitemap_url) as response:
                    if response.status == 200:
                        content = await response.text()
                        # Simple XML parsing for URLs
                        import re
                        urls = re.findall(r'<loc>(.*?)</loc>', content)
                        for url in urls:
                            if self.should_crawl_url(url, parsed.netloc):
                                sitemap_urls.append(url)
                        logger.info(f"Found {len(urls)} URLs in sitemap: {sitemap_url}")
                        break
            except Exception as e:
                logger.debug(f"Could not fetch sitemap {sitemap_url}: {e}")
                continue
                
        return sitemap_urls[:50]  # Limit to first 50 URLs

    async def crawl_website(self, base_url: str) -> Dict:
        """Crawl website with true async BFS processing and timeout protection."""
        parsed = urlparse(base_url)
        base_domain = f"{parsed.scheme}://{parsed.netloc}"
        
        # Initialize crawl data
        crawl_data = {
            "base_url": base_url,
            "domain": base_domain,
            "crawl_started": datetime.now(timezone.utc).isoformat(),
            "pages": [],
            "total_pages": 0,
            "errors": []
        }
        
        # Start performance monitoring
        if self.performance_monitor:
            self.performance_monitor.start_monitoring()
        
        # Initialize progress tracking
        if self.config.enable_progress_tracking:
            self.progress_tracker = ProgressTracker(
                total=self.config.max_pages,
                description="Crawling website"
            )
        
        # Use asyncio.Queue for proper async BFS
        url_queue = asyncio.Queue()
        await url_queue.put((base_url, 0))
        
        # Discover additional URLs from sitemap
        sitemap_urls = await self.discover_sitemap_urls(base_url)
        for url in sitemap_urls:
            await url_queue.put((url, 1))  # Add as depth 1
        
        # Track active tasks to prevent memory issues
        active_tasks = set()
        pages_lock = asyncio.Lock()
        
        # Add timeout protection
        max_crawl_time = self.config.max_crawl_time
        start_time = time.time()
        
        try:
            while (not url_queue.empty() or active_tasks) and (time.time() - start_time) < max_crawl_time:
                elapsed_time = time.time() - start_time
                logger.debug(f"Crawl progress: {len(self.visited)} visited, {len(active_tasks)} active tasks, {elapsed_time:.1f}s elapsed")
                
                # Start new tasks up to concurrency limit
                while (len(active_tasks) < self.config.max_concurrent and 
                       not url_queue.empty() and 
                       len(self.visited) < self.config.max_pages):
                    
                    try:
                        current_url, depth = url_queue.get_nowait()
                        
                        if current_url in self.visited or depth > self.config.max_depth:
                            continue
                            
                        self.visited.add(current_url)
                        
                        # Create task for this URL with timeout
                        task = asyncio.create_task(
                            self._process_url_with_links(
                                current_url, depth, url_queue, pages_lock, crawl_data
                            )
                        )
                        active_tasks.add(task)
                        
                    except asyncio.QueueEmpty:
                        break
                
                # Wait for at least one task to complete with timeout
                if active_tasks:
                    try:
                        # Use timeout to prevent hanging
                        wait_timeout = min(30, max_crawl_time - (time.time() - start_time))
                        if wait_timeout <= 0:
                            break
                            
                        done, active_tasks = await asyncio.wait(
                            active_tasks, 
                            return_when=asyncio.FIRST_COMPLETED,
                            timeout=wait_timeout
                        )
                        
                        # Handle completed tasks
                        for task in done:
                            try:
                                await task
                            except asyncio.CancelledError:
                                logger.debug("Task was cancelled")
                            except Exception as e:
                                logger.error(f"Task failed: {e}")
                                crawl_data["errors"].append(str(e))
                                
                    except asyncio.TimeoutError:
                        logger.warning("Task wait timeout, cancelling remaining tasks")
                        # Cancel all active tasks on timeout
                        for task in active_tasks:
                            task.cancel()
                        break
                
                # Safety check: if no progress is being made, break
                if not url_queue.empty() and not active_tasks:
                    logger.warning("No active tasks but queue not empty - possible deadlock, breaking")
                    break
                
                # Add small delay to prevent busy waiting
                await asyncio.sleep(0.1)
        
        except Exception as e:
            logger.error(f"Crawl failed: {e}")
            crawl_data["errors"].append(str(e))
        finally:
            # Cancel any remaining tasks
            for task in active_tasks:
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
        
        crawl_data["crawl_completed"] = datetime.now(timezone.utc).isoformat()
        crawl_data["pages_crawled"] = len(crawl_data["pages"])
        crawl_data["total_pages"] = len(self.visited)
        
        # Complete progress tracking
        if self.progress_tracker:
            self.progress_tracker.complete()
        
        # Stop performance monitoring
        if self.performance_monitor:
            self.performance_monitor.stop_monitoring()
            performance_summary = self.performance_monitor.get_performance_summary()
            crawl_data["performance_metrics"] = performance_summary
            logger.info(f"Performance summary: {performance_summary}")
        
        # Log cache statistics
        if self.cache:
            stats = self.cache.get_stats()
            logger.info(f"Cache statistics: {stats}")
        
        # Add cross-reference analysis if enabled
        if self.cross_ref_analyzer and crawl_data["pages"]:
            logger.info("Analyzing cross-references and relationships...")
            relationships = self.cross_ref_analyzer.analyze_relationships(crawl_data["pages"])
            crawl_data["relationships"] = relationships
            
            # Log relationship statistics
            entity_count = len(relationships.get("entity_relationships", {}))
            function_count = len(relationships.get("function_dependencies", {}))
            complexity_metrics = relationships.get("complexity_metrics", {})
            
            logger.info(f"Relationship analysis complete:")
            logger.info(f"  Entities: {entity_count}")
            logger.info(f"  Functions: {function_count}")
            logger.info(f"  Coupling score: {complexity_metrics.get('coupling_score', 0):.2f}")
            logger.info(f"  Cohesion score: {complexity_metrics.get('cohesion_score', 0):.2f}")
        
        # Add deduplication if enabled
        if self.deduplicator and crawl_data["pages"]:
            logger.info("Deduplicating content...")
            original_count = len(crawl_data["pages"])
            crawl_data["pages"] = self.deduplicator.deduplicate_content(crawl_data["pages"])
            deduplicated_count = len(crawl_data["pages"])
            removed_count = original_count - deduplicated_count
            logger.info(f"Deduplication complete: {removed_count} duplicates removed")
        
        return crawl_data

    async def _process_url_with_links(
        self, 
        url: str, 
        depth: int, 
        url_queue: asyncio.Queue, 
        pages_lock: asyncio.Lock,
        crawl_data: Dict
    ) -> None:
        """Process a single URL and add discovered links to queue with timeout protection."""
        try:
            logger.info(f"Crawling (depth {depth}): {url}")
            
            # Add timeout protection for individual URL processing
            page_data = await asyncio.wait_for(
                self.fetch_page(url),
                timeout=self.config.url_timeout  # Configurable timeout per URL
            )
            
            if page_data:
                async with pages_lock:
                    crawl_data["pages"].append(page_data)
                
                # Update progress
                if self.progress_tracker:
                    self.progress_tracker.update(1, page_data.get("title", url))
                
                # Add new links to queue if within depth limit
                if depth < self.config.max_depth:
                    for link in page_data.get("links", []):
                        if link not in self.visited:
                            try:
                                await url_queue.put((link, depth + 1))
                            except Exception as e:
                                logger.warning(f"Failed to add link to queue: {e}")
                            
        except asyncio.TimeoutError:
            logger.warning(f"Timeout processing {url}")
            async with pages_lock:
                crawl_data["errors"].append(f"{url}: Timeout")
        except Exception as e:
            logger.error(f"Error processing {url}: {e}")
            async with pages_lock:
                crawl_data["errors"].append(f"{url}: {str(e)}")

    def prepare_for_graphiti(self, crawl_data: Dict, project_name: str = None) -> List[Dict]:
        """Prepare crawl data for Graphiti add_memory calls in a more Graphiti-friendly format."""
        if not project_name:
            project_name = crawl_data.get("domain", "crawled_site")
            
        group_id = f"crawl_{project_name}_{int(time.time())}"
        episodes = []
        
        # Create main project episode with natural language description
        project_summary_text = f"""
        Project: {project_name}
        Website: {crawl_data["base_url"]}
        Domain: {crawl_data["domain"]}
        Total Pages Crawled: {crawl_data["pages_crawled"]}
        Crawl Duration: {crawl_data.get("crawl_completed", "")}
        
        This project contains documentation and content from {crawl_data["base_url"]}. 
        The crawl discovered {crawl_data["pages_crawled"]} pages of content including documentation, 
        guides, tutorials, and reference materials.
        
        Content Types Found:
        {', '.join(set(page.get("content_type", "unknown") for page in crawl_data["pages"]))}
        
        Main Topics Covered:
        {', '.join(set(topic for page in crawl_data["pages"] for topic in page.get("topics", [])))}
        
        Key Entities:
        {', '.join(set(entity for page in crawl_data["pages"] for entity in page.get("entities", [])))}
        """
        
        episodes.append({
            "name": f"{project_name} - Project Overview",
            "episode_body": project_summary_text.strip(),
            "source": "text",
            "source_description": f"Project overview for {project_name}",
            "group_id": group_id
        })
        
        # Create individual page episodes with natural language content
        for page in crawl_data["pages"]:
            # Create natural language description of the page
            page_content = f"""
            Page Title: {page['title']}
            URL: {page['url']}
            Content Type: {page.get('content_type', 'unknown')}
            Description: {page.get('description', 'No description available')}
            
            Summary: {page.get('summary', 'No summary available')}
            
            Main Topics: {', '.join(page.get('topics', []))}
            Key Entities: {', '.join(page.get('entities', []))}
            Key Points: {', '.join(page.get('key_points', []))}
            
            Content:
            {chr(10).join(page.get('paragraphs', [])[:5])}  # First 5 paragraphs
            
            This page contains information about {', '.join(page.get('topics', ['general topics']))} 
            and covers {', '.join(page.get('key_points', ['various topics']))}.
            """
            
            page_episode = {
                "name": f"{project_name} - {page['title'][:50]}",
                "episode_body": page_content.strip(),
                "source": "text",
                "source_description": f"Page content from {page['url']}",
                "group_id": group_id
            }
            episodes.append(page_episode)
            
        return episodes

    def create_structured_episodes(self, crawl_data: Dict, project_name: str = None) -> List[Dict]:
        """Create structured episodes optimized for Graphiti entity extraction."""
        if not project_name:
            project_name = crawl_data.get("domain", "crawled_site")
            
        group_id = f"crawl_{project_name}_{int(time.time())}"
        episodes = []
        
        # Create project overview episode
        project_overview = {
            "project_name": project_name,
            "website_url": crawl_data["base_url"],
            "domain": crawl_data["domain"],
            "total_pages": crawl_data["pages_crawled"],
            "crawl_date": crawl_data.get("crawl_completed", ""),
            "content_types": list(set(page.get("content_type", "unknown") for page in crawl_data["pages"])),
            "all_topics": list(set(topic for page in crawl_data["pages"] for topic in page.get("topics", []))),
            "all_entities": list(set(entity for page in crawl_data["pages"] for entity in page.get("entities", []))),
            "page_summaries": [
                {
                    "url": page["url"],
                    "title": page["title"],
                    "content_type": page.get("content_type", "unknown"),
                    "topics": page.get("topics", []),
                    "entities": page.get("entities", [])
                }
                for page in crawl_data["pages"]
            ]
        }
        
        episodes.append({
            "name": f"{project_name} - Project Overview",
            "episode_body": json.dumps(project_overview, ensure_ascii=False),
            "source": "json",
            "source_description": f"Project overview for {project_name}",
            "group_id": group_id
        })
        
        # Create individual page episodes with structured data
        for page in crawl_data["pages"]:
            # Create structured page data
            page_data = {
                "page_title": page['title'],
                "page_url": page['url'],
                "page_description": page.get('description', ''),
                "content_type": page.get('content_type', 'unknown'),
                "summary": page.get('summary', ''),
                "topics": page.get('topics', []),
                "entities": page.get('entities', []),
                "key_points": page.get('key_points', []),
                "main_content": page.get('paragraphs', [])[:3],  # First 3 paragraphs
                "crawled_at": page.get('crawled_at', ''),
                "rendered_with_js": page.get('rendered_with_js', False)
            }
            
            page_episode = {
                "name": f"{project_name} - {page['title'][:50]}",
                "episode_body": json.dumps(page_data, ensure_ascii=False),
                "source": "json",
                "source_description": f"Page content from {page['url']}",
                "group_id": group_id
            }
            episodes.append(page_episode)
            
        return episodes

    def create_entity_focused_episodes(self, crawl_data: Dict, project_name: str = None) -> List[Dict]:
        """Create episodes focused on entities and relationships for better Graphiti search."""
        if not project_name:
            project_name = crawl_data.get("domain", "crawled_site")
            
        group_id = f"crawl_{project_name}_{int(time.time())}"
        episodes = []
        
        # Initialize progress tracking for episode creation
        if self.config.enable_progress_tracking:
            total_episodes = len(crawl_data["pages"]) + 1  # +1 for project overview
            self.progress_tracker = ProgressTracker(
                total=total_episodes,
                description="Creating episodes"
            )
        
        # Extract all unique entities and topics
        all_entities = set()
        all_topics = set()
        entity_to_pages = {}
        topic_to_pages = {}
        
        for page in crawl_data["pages"]:
            page_entities = page.get("entities", [])
            page_topics = page.get("topics", [])
            
            for entity in page_entities:
                all_entities.add(entity)
                if entity not in entity_to_pages:
                    entity_to_pages[entity] = []
                entity_to_pages[entity].append({
                    "url": page["url"],
                    "title": page["title"],
                    "content_type": page.get("content_type", "unknown")
                })
            
            for topic in page_topics:
                all_topics.add(topic)
                if topic not in topic_to_pages:
                    topic_to_pages[topic] = []
                topic_to_pages[topic].append({
                    "url": page["url"],
                    "title": page["title"],
                    "content_type": page.get("content_type", "unknown")
                })
        
        # Create project overview episode
        project_overview = f"""
        Project: {project_name}
        Website: {crawl_data["base_url"]}
        Domain: {crawl_data["domain"]}
        Total Pages: {crawl_data["pages_crawled"]}
        
        This project contains documentation from {crawl_data["base_url"]} with the following key entities and topics:
        
        Key Entities: {', '.join(sorted(all_entities))}
        Main Topics: {', '.join(sorted(all_topics))}
        
        Content Types: {', '.join(set(page.get("content_type", "unknown") for page in crawl_data["pages"]))}
        """
        
        episodes.append({
            "name": f"{project_name} - Project Overview",
            "episode_body": project_overview.strip(),
            "source": "text",
            "source_description": f"Project overview for {project_name}",
            "group_id": group_id
        })
        
        # Update progress
        if self.progress_tracker:
            self.progress_tracker.update(1, "Project Overview")
        
        # Create entity-focused episodes
        for entity in sorted(all_entities):
            entity_pages = entity_to_pages[entity]
            entity_content = f"""
            Entity: {entity}
            Project: {project_name}
            
            This entity appears in {len(entity_pages)} pages:
            {chr(10).join(f"- {page['title']} ({page['url']})" for page in entity_pages)}
            
            Entity Type: Technical Entity
            Related Topics: {', '.join(set(topic for page in entity_pages for topic in page.get('topics', [])))}
            """
            
            episodes.append({
                "name": f"{project_name} - Entity: {entity}",
                "episode_body": entity_content.strip(),
                "source": "text",
                "source_description": f"Entity information for {entity}",
                "group_id": group_id
            })
        
        # Create topic-focused episodes
        for topic in sorted(all_topics):
            topic_pages = topic_to_pages[topic]
            topic_content = f"""
            Topic: {topic}
            Project: {project_name}
            
            This topic is covered in {len(topic_pages)} pages:
            {chr(10).join(f"- {page['title']} ({page['url']})" for page in topic_pages)}
            
            Topic Category: Documentation Topic
            Related Entities: {', '.join(set(entity for page in topic_pages for entity in page.get('entities', [])))}
            """
            
            episodes.append({
                "name": f"{project_name} - Topic: {topic}",
                "episode_body": topic_content.strip(),
                "source": "text",
                "source_description": f"Topic information for {topic}",
                "group_id": group_id
            })
        
        # Create individual page episodes with entity focus
        for page in crawl_data["pages"]:
            page_content = f"""
            Page: {page['title']}
            URL: {page['url']}
            Project: {project_name}
            
            Content Type: {page.get('content_type', 'unknown')}
            Description: {page.get('description', 'No description available')}
            
            Summary: {page.get('summary', 'No summary available')}
            
            Key Entities: {', '.join(page.get('entities', []))}
            Main Topics: {', '.join(page.get('topics', []))}
            Key Points: {', '.join(page.get('key_points', []))}
            
            This page contains information about {', '.join(page.get('topics', ['general topics']))} 
            and covers the following entities: {', '.join(page.get('entities', ['various entities']))}.
            """
            
            episodes.append({
                "name": f"{project_name} - {page['title'][:50]}",
                "episode_body": page_content.strip(),
                "source": "text",
                "source_description": f"Page content from {page['url']}",
                "group_id": group_id
            })
            
            # Update progress
            if self.progress_tracker:
                self.progress_tracker.update(1, page['title'][:50])
        
        # Complete progress tracking
        if self.progress_tracker:
            self.progress_tracker.complete()
            
        return episodes


class GitRepositoryCrawler:
    """Git repository crawler that analyzes code repositories for Graphiti."""
    
    def __init__(self, config: CrawlConfig = None):
        self.config = config or CrawlConfig()
        self.client = AsyncOpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.repo = None
        self.processed_files = set()
        self.file_hashes = set()
        
        # Initialize caching and progress tracking
        if self.config.enable_caching:
            self.cache = SmartCache(
                max_size=self.config.cache_max_size,
                ttl_seconds=self.config.cache_ttl_seconds
            )
        else:
            self.cache = None
        
        self.progress_tracker: Optional[ProgressTracker] = None
        
        # Initialize analysis tools
        self.quality_analyzer = QualityAnalyzer() if self.config.enable_quality_analysis else None
        self.compressor = ContentCompressor() if self.config.enable_compression else None
        self.cross_ref_analyzer = CrossReferenceAnalyzer() if self.config.enable_cross_reference_analysis else None
        
        # Initialize advanced features
        self.incremental_manager = IncrementalUpdateManager(self.config.state_storage_path) if self.config.enable_incremental_updates else None
        self.deduplicator = ContentDeduplicator(self.config.similarity_threshold) if self.config.enable_deduplication else None
        self.performance_monitor = PerformanceMonitor() if self.config.enable_performance_monitoring else None
        
        # Initialize Phase 4 features
        self.advanced_code_analyzer = AdvancedCodeAnalyzer() if self.config.enable_advanced_code_analysis else None
        self.content_validator = ContentValidator() if self.config.enable_content_validation else None
        self.rate_limiter = RateLimiter(self.config.max_requests_per_minute, self.config.max_retries) if self.config.enable_rate_limiting else None
        self.export_manager = ExportImportManager() if self.config.enable_export_import else None
        self.plugin_manager = PluginManager() if self.config.enable_plugin_system else None
        
        # Initialize Phase 5 features
        self.ml_classifier = MLContentClassifier() if self.config.enable_ml_classification else None
        self.security_manager = SecurityManager(self.config.security_secret_key) if self.config.enable_security_features else None
        self.real_time_monitor = RealTimeMonitor(self.config.monitoring_port) if self.config.enable_real_time_monitoring else None
        self.distributed_processor = DistributedProcessor() if self.config.enable_distributed_processing else None
        self.advanced_analytics = AdvancedAnalytics() if self.config.enable_advanced_analytics else None
        
        # Configure security settings
        if self.security_manager:
            if self.config.allowed_domains:
                for domain in self.config.allowed_domains:
                    self.security_manager.add_allowed_domain(domain)
            if self.config.blocked_domains:
                for domain in self.config.blocked_domains:
                    self.security_manager.add_blocked_domain(domain)
        
    async def __aenter__(self):
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.repo:
            self.repo.close()
    
    def _should_process_file(self, file_path: str, file_size: int) -> bool:
        """Check if a file should be processed based on configuration."""
        # Check file size
        if file_size > self.config.git_max_file_size:
            return False
            
        # Check file extension
        file_ext = Path(file_path).suffix.lower()
        if file_ext in self.config.git_excluded_extensions:
            return False
            
        # Check if file is in excluded directory
        for excluded_dir in self.config.git_excluded_directories:
            if excluded_dir in file_path:
                return False
                
        return True
    
    def _get_file_language(self, file_path: str, content: str) -> str:
        """Detect the programming language of a file."""
        if not PYGMENTS_AVAILABLE:
            return "unknown"
            
        try:
            # Try to guess based on filename first
            lexer = guess_lexer_for_filename(file_path, content[:1000])
            return lexer.name.lower()
        except:
            # Fallback to file extension
            ext = Path(file_path).suffix.lower()
            ext_to_lang = {
                '.py': 'python',
                '.js': 'javascript',
                '.ts': 'typescript',
                '.java': 'java',
                '.cpp': 'cpp',
                '.c': 'c',
                '.rs': 'rust',
                '.go': 'go',
                '.php': 'php',
                '.rb': 'ruby',
                '.swift': 'swift',
                '.kt': 'kotlin',
                '.scala': 'scala',
                '.sh': 'bash',
                '.sql': 'sql',
                '.html': 'html',
                '.css': 'css',
                '.xml': 'xml',
                '.json': 'json',
                '.yaml': 'yaml',
                '.yml': 'yaml',
                '.md': 'markdown',
                '.txt': 'text'
            }
            return ext_to_lang.get(ext, 'unknown')
    
    def _extract_code_structure(self, content: str, language: str) -> Dict:
        """Extract code structure and metadata."""
        structure = {
            "functions": [],
            "classes": [],
            "imports": [],
            "comments": [],
            "complexity_score": 0
        }
        
        if language == "python":
            structure.update(self._analyze_python_code(content))
        elif language in ["javascript", "typescript"]:
            structure.update(self._analyze_js_code(content))
        elif language == "java":
            structure.update(self._analyze_java_code(content))
        else:
            # Generic analysis for other languages
            structure.update(self._analyze_generic_code(content))
            
        return structure
    
    def _analyze_python_code(self, content: str) -> Dict:
        """Analyze Python code structure."""
        import ast
        import re
        
        structure = {
            "functions": [],
            "classes": [],
            "imports": [],
            "comments": [],
            "complexity_score": 0
        }
        
        try:
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    structure["functions"].append({
                        "name": node.name,
                        "line": node.lineno,
                        "args": [arg.arg for arg in node.args.args],
                        "docstring": ast.get_docstring(node)
                    })
                elif isinstance(node, ast.ClassDef):
                    structure["classes"].append({
                        "name": node.name,
                        "line": node.lineno,
                        "methods": [n.name for n in node.body if isinstance(n, ast.FunctionDef)],
                        "docstring": ast.get_docstring(node)
                    })
                elif isinstance(node, (ast.Import, ast.ImportFrom)):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            structure["imports"].append(alias.name)
                    else:
                        structure["imports"].append(f"from {node.module} import {', '.join([alias.name for alias in node.names])}")
            
            # Extract comments
            comment_pattern = r'#\s*(.+)'
            structure["comments"] = re.findall(comment_pattern, content, re.MULTILINE)
            
            # Simple complexity score (function count + class count + nesting)
            structure["complexity_score"] = len(structure["functions"]) + len(structure["classes"]) * 2
            
        except SyntaxError:
            # If parsing fails, do basic analysis
            structure["functions"] = re.findall(r'def\s+(\w+)\s*\(', content)
            structure["classes"] = re.findall(r'class\s+(\w+)', content)
            structure["imports"] = re.findall(r'import\s+(\w+)', content)
            
        return structure
    
    def _analyze_js_code(self, content: str) -> Dict:
        """Analyze JavaScript/TypeScript code structure."""
        import re
        
        structure = {
            "functions": [],
            "classes": [],
            "imports": [],
            "comments": [],
            "complexity_score": 0
        }
        
        # Extract functions
        function_patterns = [
            r'function\s+(\w+)\s*\(',  # function declarations
            r'(\w+)\s*:\s*function\s*\(',  # object methods
            r'(\w+)\s*=\s*\([^)]*\)\s*=>',  # arrow functions
            r'(\w+)\s*=\s*function\s*\(',  # function expressions
        ]
        
        for pattern in function_patterns:
            structure["functions"].extend(re.findall(pattern, content))
        
        # Extract classes
        structure["classes"] = re.findall(r'class\s+(\w+)', content)
        
        # Extract imports
        import_patterns = [
            r'import\s+.*?\s+from\s+[\'"]([^\'"]+)[\'"]',  # ES6 imports
            r'require\s*\(\s*[\'"]([^\'"]+)[\'"]\s*\)',  # CommonJS requires
        ]
        
        for pattern in import_patterns:
            structure["imports"].extend(re.findall(pattern, content))
        
        # Extract comments
        comment_patterns = [
            r'//\s*(.+)',  # Single line comments
            r'/\*\s*(.*?)\s*\*/',  # Multi-line comments
        ]
        
        for pattern in comment_patterns:
            structure["comments"].extend(re.findall(pattern, content, re.MULTILINE | re.DOTALL))
        
        structure["complexity_score"] = len(structure["functions"]) + len(structure["classes"]) * 2
        
        return structure
    
    def _analyze_java_code(self, content: str) -> Dict:
        """Analyze Java code structure."""
        import re
        
        structure = {
            "functions": [],
            "classes": [],
            "imports": [],
            "comments": [],
            "complexity_score": 0
        }
        
        # Extract methods
        structure["functions"] = re.findall(r'(?:public|private|protected)?\s*(?:static)?\s*\w+\s+(\w+)\s*\(', content)
        
        # Extract classes
        structure["classes"] = re.findall(r'(?:public|private|protected)?\s*(?:abstract|final)?\s*class\s+(\w+)', content)
        
        # Extract imports
        structure["imports"] = re.findall(r'import\s+([^;]+);', content)
        
        # Extract comments
        comment_patterns = [
            r'//\s*(.+)',  # Single line comments
            r'/\*\s*(.*?)\s*\*/',  # Multi-line comments
        ]
        
        for pattern in comment_patterns:
            structure["comments"].extend(re.findall(pattern, content, re.MULTILINE | re.DOTALL))
        
        structure["complexity_score"] = len(structure["functions"]) + len(structure["classes"]) * 2
        
        return structure
    
    def _analyze_generic_code(self, content: str) -> Dict:
        """Generic code analysis for unsupported languages."""
        import re
        
        structure = {
            "functions": [],
            "classes": [],
            "imports": [],
            "comments": [],
            "complexity_score": 0
        }
        
        # Try to find function-like patterns
        function_patterns = [
            r'def\s+(\w+)',  # Python
            r'function\s+(\w+)',  # JavaScript
            r'(\w+)\s*\([^)]*\)\s*{',  # C-style functions
            r'(\w+)\s*=\s*\([^)]*\)\s*=>',  # Arrow functions
        ]
        
        for pattern in function_patterns:
            structure["functions"].extend(re.findall(pattern, content))
        
        # Try to find class-like patterns
        class_patterns = [
            r'class\s+(\w+)',  # Most OOP languages
            r'struct\s+(\w+)',  # C/C++
            r'interface\s+(\w+)',  # Java/C#
        ]
        
        for pattern in class_patterns:
            structure["classes"].extend(re.findall(pattern, content))
        
        # Extract comments
        comment_patterns = [
            r'//\s*(.+)',  # Single line comments
            r'#\s*(.+)',  # Python/bash comments
            r'/\*\s*(.*?)\s*\*/',  # Multi-line comments
        ]
        
        for pattern in comment_patterns:
            structure["comments"].extend(re.findall(pattern, content, re.MULTILINE | re.DOTALL))
        
        structure["complexity_score"] = len(structure["functions"]) + len(structure["classes"]) * 2
        
        return structure
    
    async def analyze_file(self, file_path: str, content: str) -> Optional[Dict]:
        """Analyze a single file and extract metadata."""
        try:
            # Get file info
            file_size = len(content.encode('utf-8'))
            
            if not self._should_process_file(file_path, file_size):
                return None
            
            # Detect language
            language = self._get_file_language(file_path, content)
            
            # Extract code structure
            structure = self._extract_code_structure(content, language)
            
            # Generate summary using LLM with token management
            context = f"File: {file_path}\nLanguage: {language}\nSize: {file_size} bytes"
            # Use token-aware content chunking for Git files
            content_chunks = self._chunk_content_for_llm(content, max_tokens=1200)
            content_to_analyze = content_chunks[0] if content_chunks else content[:2000]
            summary_data = await self.summarize_with_llm(content_to_analyze, context)
            
            # Create file metadata
            file_data = {
                "file_path": file_path,
                "file_name": Path(file_path).name,
                "file_extension": Path(file_path).suffix,
                "language": language,
                "file_size": file_size,
                "line_count": len(content.splitlines()),
                "summary": summary_data.get("gist", ""),
                "entities": summary_data.get("entities", []),
                "topics": summary_data.get("topics", []),
                "key_points": summary_data.get("key_points", []),
                "content_type": "code",
                "structure": structure,
                "analyzed_at": datetime.now(timezone.utc).isoformat()
            }
            
            # Add quality analysis if enabled
            if self.quality_analyzer:
                quality_metrics = self.quality_analyzer.analyze_content_quality(
                    content, 
                    "code"
                )
                file_data["quality_metrics"] = quality_metrics
            
            # Add compression if enabled
            if self.compressor and self.config.enable_compression:
                compressed_content = self.compressor.compress_text(
                    content, 
                    self.config.compression_method
                )
                file_data["compressed_content"] = compressed_content
                file_data["compression_ratio"] = self.compressor.get_compression_ratio(
                    content, compressed_content
                )
            
            return file_data
            
        except Exception as e:
            logger.error(f"Error analyzing file {file_path}: {e}")
            return None
    
    async def crawl_repository(self, repo_path: str) -> Dict:
        """Crawl a Git repository and analyze its contents."""
        if not GIT_AVAILABLE:
            raise ImportError("GitPython is required for repository crawling")
        
        try:
            self.repo = Repo(repo_path)
        except InvalidGitRepositoryError:
            raise ValueError(f"Not a valid Git repository: {repo_path}")
        
        # Initialize crawl data
        crawl_data = {
            "repo_path": repo_path,
            "repo_url": self.repo.remotes.origin.url if self.repo.remotes else None,
            "branch": self.repo.active_branch.name if self.repo.active_branch else "unknown",
            "commit_hash": self.repo.head.commit.hexsha,
            "crawl_started": datetime.now(timezone.utc).isoformat(),
            "files": [],
            "commits": [],
            "total_files": 0,
            "errors": []
        }
        
        # Get repository info
        try:
            crawl_data["repo_name"] = self.repo.remotes.origin.url.split('/')[-1].replace('.git', '') if self.repo.remotes else Path(repo_path).name
        except:
            crawl_data["repo_name"] = Path(repo_path).name
        
        # Start performance monitoring
        if self.performance_monitor:
            self.performance_monitor.start_monitoring()
        
        # Initialize progress tracking
        if self.config.enable_progress_tracking:
            self.progress_tracker = ProgressTracker(
                total=self.config.git_max_files,
                description="Analyzing files"
            )
        
        # Analyze files
        file_count = 0
        for root, dirs, files in os.walk(repo_path):
            # Skip excluded directories
            dirs[:] = [d for d in dirs if d not in self.config.git_excluded_directories]
            
            for file in files:
                if file_count >= self.config.git_max_files:
                    break
                    
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, repo_path)
                
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    file_data = await self.analyze_file(rel_path, content)
                    if file_data:
                        crawl_data["files"].append(file_data)
                        file_count += 1
                        
                        # Update progress
                        if self.progress_tracker:
                            self.progress_tracker.update(1, rel_path)
                        
                except Exception as e:
                    logger.warning(f"Error reading file {file_path}: {e}")
                    crawl_data["errors"].append(f"{file_path}: {str(e)}")
        
        # Analyze commits if enabled
        if self.config.git_analyze_commits:
            try:
                commits = list(self.repo.iter_commits(max_count=self.config.git_max_commits))
                for commit in commits:
                    commit_data = {
                        "hash": commit.hexsha,
                        "message": commit.message.strip(),
                        "author": commit.author.name,
                        "email": commit.author.email,
                        "date": commit.committed_datetime.isoformat(),
                        "files_changed": len(commit.stats.files) if commit.stats else 0
                    }
                    crawl_data["commits"].append(commit_data)
            except Exception as e:
                logger.warning(f"Error analyzing commits: {e}")
                crawl_data["errors"].append(f"Commits: {str(e)}")
        
        crawl_data["crawl_completed"] = datetime.now(timezone.utc).isoformat()
        crawl_data["total_files"] = len(crawl_data["files"])
        
        # Complete progress tracking
        if self.progress_tracker:
            self.progress_tracker.complete()
        
        # Stop performance monitoring
        if self.performance_monitor:
            self.performance_monitor.stop_monitoring()
            performance_summary = self.performance_monitor.get_performance_summary()
            crawl_data["performance_metrics"] = performance_summary
            logger.info(f"Git performance summary: {performance_summary}")
        
        # Log cache statistics
        if self.cache:
            stats = self.cache.get_stats()
            logger.info(f"Git cache statistics: {stats}")
        
        # Add cross-reference analysis if enabled
        if self.cross_ref_analyzer and crawl_data["files"]:
            logger.info("Analyzing Git repository relationships...")
            relationships = self.cross_ref_analyzer.analyze_relationships(crawl_data["files"])
            crawl_data["relationships"] = relationships
            
            # Log relationship statistics
            entity_count = len(relationships.get("entity_relationships", {}))
            function_count = len(relationships.get("function_dependencies", {}))
            complexity_metrics = relationships.get("complexity_metrics", {})
            
            logger.info(f"Git relationship analysis complete:")
            logger.info(f"  Entities: {entity_count}")
            logger.info(f"  Functions: {function_count}")
            logger.info(f"  Coupling score: {complexity_metrics.get('coupling_score', 0):.2f}")
            logger.info(f"  Cohesion score: {complexity_metrics.get('cohesion_score', 0):.2f}")
        
        # Add deduplication if enabled
        if self.deduplicator and crawl_data["files"]:
            logger.info("Deduplicating Git content...")
            original_count = len(crawl_data["files"])
            crawl_data["files"] = self.deduplicator.deduplicate_content(crawl_data["files"])
            deduplicated_count = len(crawl_data["files"])
            removed_count = original_count - deduplicated_count
            logger.info(f"Git deduplication complete: {removed_count} duplicates removed")
        
        return crawl_data
    
    async def summarize_with_llm(self, text: str, context: str = "") -> Dict:
        """Summarize text using OpenAI API (reuse from main crawler)."""
        # Check cache first
        content_hash = hashlib.md5((text + context).encode()).hexdigest()
        
        if self.cache:
            cached_result = self.cache.get(f"llm_{content_hash}")
            if cached_result:
                logger.debug(f"Cache hit for LLM analysis: {content_hash[:8]}")
                return cached_result
        
        try:
            # Use smaller model for code analysis with conservative token limits
            model = "gpt-4o-mini"
            max_tokens = 300  # Reduced to prevent token overflow
            
            system_prompt = """You are a code analyzer. You MUST respond with valid JSON only. 
            Analyze the code and return a JSON object with these exact fields:
            {
                "gist": "A concise summary of what this code does",
                "entities": ["list", "of", "important", "entities", "functions", "classes"],
                "topics": ["list", "of", "main", "topics", "concepts"],
                "key_points": ["key", "point", "1", "key", "point", "2"],
                "content_type": "code|configuration|documentation|test|other"
            }
            
            IMPORTANT: Return ONLY the JSON object, no markdown, no explanations, no code blocks."""
            
            user_prompt = f"Context: {context}\n\nCode to analyze:\n{text[:4000]}"
            
            try:
                response = await asyncio.wait_for(
                    self.client.chat.completions.create(
                        model=model,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        temperature=0.1,
                        max_tokens=max_tokens
                    ),
                    timeout=self.config.llm_timeout
                )
            except asyncio.TimeoutError:
                logger.warning("LLM API call timed out, using fallback")
                result = {
                    "gist": text[:200] + "..." if len(text) > 200 else text,
                    "entities": [],
                    "topics": [],
                    "key_points": [],
                    "content_type": "code"
                }
                if not hasattr(self, '_llm_cache'):
                    self._llm_cache = {}
                self._llm_cache[content_hash] = result
                return result
            
            response_text = response.choices[0].message.content.strip()
            
            # Try to extract JSON from the response
            result = self._extract_json_from_response(response_text)
            
            if result is None:
                logger.warning(f"Failed to extract JSON from LLM response: {response_text[:100]}...")
                result = {
                    "gist": text[:200] + "..." if len(text) > 200 else text,
                    "entities": [],
                    "topics": [],
                    "key_points": [],
                    "content_type": "code"
                }
            else:
                # Validate that we have the required fields
                required_fields = ["gist", "entities", "topics", "key_points", "content_type"]
                for field in required_fields:
                    if field not in result:
                        result[field] = "" if field == "gist" else []
            
            # Cache result
            if self.cache:
                self.cache.set(f"llm_{content_hash}", result)
            
            return result
            
        except Exception as e:
            logger.error(f"LLM summarization failed: {e}")
            result = {
                "gist": text[:200] + "..." if len(text) > 200 else text,
                "entities": [],
                "topics": [],
                "key_points": [],
                "content_type": "code"
            }
            
            # Cache fallback result
            if self.cache:
                self.cache.set(f"llm_{content_hash}", result)
            
            return result
    
    def _extract_json_from_response(self, response_text: str) -> Dict:
        """Extract JSON from LLM response (reuse from main crawler)."""
        import re
        
        # Clean up the response text
        response_text = response_text.strip()
        
        # Try to find JSON in the response using multiple patterns
        json_patterns = [
            r'```json\s*(\{.*?\})\s*```',  # JSON in code blocks
            r'```\s*(\{.*?\})\s*```',     # JSON in generic code blocks
            r'(\{[^{}]*"gist"[^{}]*\})',  # JSON with gist field
            r'(\{.*?\})',                  # Any JSON object
        ]
        
        for pattern in json_patterns:
            matches = re.findall(pattern, response_text, re.DOTALL)
            for match in matches:
                try:
                    # Clean up the match
                    cleaned_match = match.strip()
                    # Remove any trailing commas before closing braces
                    cleaned_match = re.sub(r',\s*}', '}', cleaned_match)
                    cleaned_match = re.sub(r',\s*]', ']', cleaned_match)
                    
                    result = json.loads(cleaned_match)
                    # Validate that it has the expected structure
                    if isinstance(result, dict) and 'gist' in result:
                        return result
                except json.JSONDecodeError as e:
                    logger.debug(f"JSON decode error for pattern {pattern}: {e}")
                    continue
        
        # If no JSON found, try to parse the entire response
        try:
            result = json.loads(response_text)
            if isinstance(result, dict) and 'gist' in result:
                return result
        except json.JSONDecodeError:
            pass
        
        # Try to fix common JSON issues
        try:
            # Remove any text before the first {
            start_idx = response_text.find('{')
            if start_idx != -1:
                json_part = response_text[start_idx:]
                # Remove any text after the last }
                end_idx = json_part.rfind('}')
                if end_idx != -1:
                    json_part = json_part[:end_idx + 1]
                    result = json.loads(json_part)
                    if isinstance(result, dict) and 'gist' in result:
                        return result
        except json.JSONDecodeError:
            pass
        
        # If still no JSON, return None to trigger fallback
        return None
    
    def create_entity_focused_episodes(self, crawl_data: Dict, project_name: str = None) -> List[Dict]:
        """Create episodes focused on entities and relationships for Git repositories."""
        if not project_name:
            project_name = crawl_data.get("repo_name", "git_repo")
            
        group_id = f"git_{project_name}_{int(time.time())}"
        episodes = []
        
        # Initialize progress tracking for episode creation
        if self.config.enable_progress_tracking:
            total_episodes = len(crawl_data["files"]) + 1  # +1 for repo overview
            self.progress_tracker = ProgressTracker(
                total=total_episodes,
                description="Creating Git episodes"
            )
        
        # Extract all unique entities and topics from files
        all_entities = set()
        all_topics = set()
        entity_to_files = {}
        topic_to_files = {}
        language_stats = {}
        
        for file_data in crawl_data["files"]:
            file_entities = file_data.get("entities", [])
            file_topics = file_data.get("topics", [])
            language = file_data.get("language", "unknown")
            
            # Track language statistics
            language_stats[language] = language_stats.get(language, 0) + 1
            
            for entity in file_entities:
                all_entities.add(entity)
                if entity not in entity_to_files:
                    entity_to_files[entity] = []
                entity_to_files[entity].append({
                    "file_path": file_data["file_path"],
                    "file_name": file_data["file_name"],
                    "language": language
                })
            
            for topic in file_topics:
                all_topics.add(topic)
                if topic not in topic_to_files:
                    topic_to_files[topic] = []
                topic_to_files[topic].append({
                    "file_path": file_data["file_path"],
                    "file_name": file_data["file_name"],
                    "language": language
                })
        
        # Create repository overview episode
        repo_overview = f"""
        Repository: {project_name}
        Path: {crawl_data["repo_path"]}
        URL: {crawl_data.get("repo_url", "Local repository")}
        Branch: {crawl_data["branch"]}
        Commit: {crawl_data["commit_hash"][:8]}
        Total Files: {crawl_data["total_files"]}
        
        This repository contains code with the following characteristics:
        
        Languages Used: {', '.join(f"{lang} ({count} files)" for lang, count in sorted(language_stats.items(), key=lambda x: x[1], reverse=True))}
        
        Key Entities: {', '.join(sorted(all_entities))}
        Main Topics: {', '.join(sorted(all_topics))}
        
        Recent Commits: {len(crawl_data["commits"])} commits analyzed
        """
        
        episodes.append({
            "name": f"{project_name} - Repository Overview",
            "episode_body": repo_overview.strip(),
            "source": "text",
            "source_description": f"Repository overview for {project_name}",
            "group_id": group_id
        })
        
        # Update progress
        if self.progress_tracker:
            self.progress_tracker.update(1, "Repository Overview")
        
        # Create entity-focused episodes
        for entity in sorted(all_entities):
            entity_files = entity_to_files[entity]
            entity_content = f"""
            Entity: {entity}
            Repository: {project_name}
            
            This entity appears in {len(entity_files)} files:
            {chr(10).join(f"- {file['file_name']} ({file['file_path']}) - {file['language']}" for file in entity_files)}
            
            Entity Type: Code Entity
            Related Topics: {', '.join(set(topic for file in entity_files for topic in file.get('topics', [])))}
            """
            
            episodes.append({
                "name": f"{project_name} - Entity: {entity}",
                "episode_body": entity_content.strip(),
                "source": "text",
                "source_description": f"Entity information for {entity}",
                "group_id": group_id
            })
        
        # Create topic-focused episodes
        for topic in sorted(all_topics):
            topic_files = topic_to_files[topic]
            topic_content = f"""
            Topic: {topic}
            Repository: {project_name}
            
            This topic is covered in {len(topic_files)} files:
            {chr(10).join(f"- {file['file_name']} ({file['file_path']}) - {file['language']}" for file in topic_files)}
            
            Topic Category: Code Topic
            Related Entities: {', '.join(set(entity for file in topic_files for entity in file.get('entities', [])))}
            """
            
            episodes.append({
                "name": f"{project_name} - Topic: {topic}",
                "episode_body": topic_content.strip(),
                "source": "text",
                "source_description": f"Topic information for {topic}",
                "group_id": group_id
            })
        
        # Create file-focused episodes
        for file_data in crawl_data["files"]:
            file_content = f"""
            File: {file_data['file_name']}
            Path: {file_data['file_path']}
            Repository: {project_name}
            
            Language: {file_data.get('language', 'unknown')}
            Size: {file_data.get('file_size', 0)} bytes
            Lines: {file_data.get('line_count', 0)}
            
            Summary: {file_data.get('summary', 'No summary available')}
            
            Key Entities: {', '.join(file_data.get('entities', []))}
            Main Topics: {', '.join(file_data.get('topics', []))}
            Key Points: {', '.join(file_data.get('key_points', []))}
            
            Code Structure:
            - Functions: {len(file_data.get('structure', {}).get('functions', []))}
            - Classes: {len(file_data.get('structure', {}).get('classes', []))}
            - Complexity Score: {file_data.get('structure', {}).get('complexity_score', 0)}
            
            This file contains {file_data.get('language', 'unknown')} code with {len(file_data.get('structure', {}).get('functions', []))} functions and {len(file_data.get('structure', {}).get('classes', []))} classes.
            """
            
            episodes.append({
                "name": f"{project_name} - File: {file_data['file_name']}",
                "episode_body": file_content.strip(),
                "source": "text",
                "source_description": f"File content from {file_data['file_path']}",
                "group_id": group_id
            })
            
            # Update progress
            if self.progress_tracker:
                self.progress_tracker.update(1, file_data['file_name'])
        
        # Create commit-focused episodes
        if crawl_data["commits"]:
            recent_commits = crawl_data["commits"][:10]  # Last 10 commits
            commit_content = f"""
            Recent Commits: {project_name}
            
            The repository has {len(crawl_data['commits'])} recent commits:
            {chr(10).join(f"- {commit['hash'][:8]}: {commit['message'][:100]} by {commit['author']} ({commit['date'][:10]})" for commit in recent_commits)}
            
            This shows the recent development activity and changes in the repository.
            """
            
            episodes.append({
                "name": f"{project_name} - Recent Commits",
                "episode_body": commit_content.strip(),
                "source": "text",
                "source_description": f"Recent commits for {project_name}",
                "group_id": group_id
            })
        
        # Complete progress tracking
        if self.progress_tracker:
            self.progress_tracker.complete()
            
        return episodes


async def crawl_and_prepare_for_graphiti(
    url: str, 
    project_name: str = None,
    config: CrawlConfig = None,
    episode_format: str = "entity_focused"
) -> Tuple[Dict, List[Dict]]:
    """Main function to crawl a website and prepare data for Graphiti.
    
    Args:
        url: URL to crawl
        project_name: Name for the project
        config: Crawl configuration
        episode_format: Format for episodes ("entity_focused", "structured", "natural")
    """
    config = config or CrawlConfig()
    
    async with GraphitiCrawler(config) as crawler:
        logger.info(f"Starting crawl of {url}")
        crawl_data = await crawler.crawl_website(url)
        
        if not project_name:
            project_name = urlparse(url).netloc.replace('www.', '')
            
        # Choose format based on configuration
        if episode_format == "entity_focused":
            episodes = crawler.create_entity_focused_episodes(crawl_data, project_name)
            logger.info("Using entity-focused format optimized for Graphiti search")
        elif episode_format == "structured":
            episodes = crawler.create_structured_episodes(crawl_data, project_name)
            logger.info("Using structured format optimized for Graphiti entity extraction")
        else:  # natural
            episodes = crawler.prepare_for_graphiti(crawl_data, project_name)
            logger.info("Using natural language format")
        
        # Log final statistics
        logger.info(f"Crawl completed: {crawl_data['pages_crawled']} pages, {len(episodes)} episodes")
        if crawler.cache:
            stats = crawler.cache.get_stats()
            logger.info(f"Final cache statistics: {stats}")
        
        return crawl_data, episodes


async def crawl_git_repository(
    repo_path: str,
    project_name: str = None,
    config: CrawlConfig = None,
    episode_format: str = "entity_focused"
) -> Tuple[Dict, List[Dict]]:
    """Main function to crawl a Git repository and prepare data for Graphiti.
    
    Args:
        repo_path: Path to the Git repository
        project_name: Name for the project
        config: Crawl configuration
        episode_format: Format for episodes ("entity_focused", "structured", "natural")
    """
    config = config or CrawlConfig()
    
    if not config.enable_git_crawling:
        raise ValueError("Git crawling is disabled in configuration")
    
    async with GitRepositoryCrawler(config) as crawler:
        logger.info(f"Starting Git repository crawl of {repo_path}")
        crawl_data = await crawler.crawl_repository(repo_path)
        
        if not project_name:
            project_name = crawl_data.get("repo_name", "git_repo")
            
        # Choose format based on configuration
        if episode_format == "entity_focused":
            episodes = crawler.create_entity_focused_episodes(crawl_data, project_name)
            logger.info("Using entity-focused format optimized for Graphiti search")
        else:
            # For Git repos, we only support entity_focused format for now
            episodes = crawler.create_entity_focused_episodes(crawl_data, project_name)
            logger.info("Using entity-focused format for Git repository")
        
        # Log final statistics
        logger.info(f"Git crawl completed: {crawl_data['total_files']} files, {len(episodes)} episodes")
        if crawler.cache:
            stats = crawler.cache.get_stats()
            logger.info(f"Final Git cache statistics: {stats}")
        
        return crawl_data, episodes


async def crawl_any_source(
    source: str,
    project_name: str = None,
    config: CrawlConfig = None,
    episode_format: str = "entity_focused"
) -> Tuple[Dict, List[Dict]]:
    """Unified function to crawl any source (website or Git repository).
    
    Args:
        source: URL for website or path for Git repository
        project_name: Name for the project
        config: Crawl configuration
        episode_format: Format for episodes ("entity_focused", "structured", "natural")
    """
    # Check if source is a Git repository
    if os.path.exists(source) and os.path.isdir(source):
        # Check if it's a Git repository
        git_path = os.path.join(source, '.git')
        if os.path.exists(git_path):
            logger.info(f"Detected Git repository: {source}")
            return await crawl_git_repository(source, project_name, config, episode_format)
        else:
            raise ValueError(f"Directory {source} is not a Git repository")
    else:
        # Assume it's a URL for web crawling
        logger.info(f"Detected URL for web crawling: {source}")
        return await crawl_and_prepare_for_graphiti(source, project_name, config, episode_format)


def save_crawl_results(crawl_data: Dict, episodes: List[Dict], output_dir: str = "crawl_results"):
    """Save crawl results to files."""
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save raw crawl data
    with open(output_path / f"crawl_data_{timestamp}.json", "w") as f:
        json.dump(crawl_data, f, indent=2, ensure_ascii=False)
    
    # Save Graphiti episodes
    with open(output_path / f"graphiti_episodes_{timestamp}.json", "w") as f:
        json.dump(episodes, f, indent=2, ensure_ascii=False)
    
    logger.info(f"Results saved to {output_path}")


async def process_episodes_in_batches(episodes: List[Dict], batch_size: int = 5) -> List[Dict]:
    """Process episodes in batches for better performance."""
    processed_episodes = []
    
    for i in range(0, len(episodes), batch_size):
        batch = episodes[i:i + batch_size]
        
        # Process batch concurrently
        batch_tasks = []
        for episode in batch:
            # Simulate processing (could be compression, validation, etc.)
            task = asyncio.create_task(process_single_episode(episode))
            batch_tasks.append(task)
        
        # Wait for batch to complete
        batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)
        
        # Add successful results
        for result in batch_results:
            if not isinstance(result, Exception):
                processed_episodes.append(result)
            else:
                logger.warning(f"Episode processing failed: {result}")
    
    return processed_episodes


async def process_single_episode(episode: Dict) -> Dict:
    """Process a single episode (placeholder for future enhancements)."""
    # This could include:
    # - Content compression
    # - Validation
    # - Enhancement
    # - Quality checks
    
    # For now, just return the episode as-is
    return episode


# CLI interface
async def main():
    """Command line interface for the crawler."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Graphiti Universal Crawler (Web & Git)")
    parser.add_argument("source", help="URL to crawl or path to Git repository")
    parser.add_argument("--project-name", help="Project name for organization")
    parser.add_argument("--max-depth", type=int, default=2, help="Maximum crawl depth (web only)")
    parser.add_argument("--max-pages", type=int, default=20, help="Maximum pages to crawl (web only)")
    parser.add_argument("--max-files", type=int, default=100, help="Maximum files to analyze (Git only)")
    parser.add_argument("--max-file-size", type=int, default=100000, help="Maximum file size in bytes (Git only)")
    parser.add_argument("--analyze-commits", action="store_true", help="Analyze commit history (Git only)")
    parser.add_argument("--max-commits", type=int, default=50, help="Maximum commits to analyze (Git only)")
    parser.add_argument("--episode-format", choices=["entity_focused", "structured", "natural"], 
                       default="entity_focused", help="Episode format for Graphiti")
    parser.add_argument("--enable-caching", action="store_true", help="Enable intelligent caching")
    parser.add_argument("--cache-size", type=int, default=1000, help="Maximum cache entries")
    parser.add_argument("--cache-ttl", type=int, default=3600, help="Cache time-to-live in seconds")
    parser.add_argument("--batch-size", type=int, default=5, help="Batch size for parallel processing")
    parser.add_argument("--enable-progress", action="store_true", help="Enable progress tracking")
    parser.add_argument("--enable-quality-analysis", action="store_true", help="Enable content quality analysis")
    parser.add_argument("--enable-cross-reference", action="store_true", help="Enable cross-reference analysis")
    parser.add_argument("--compression-method", choices=["gzip", "zlib", "none"], default="gzip", help="Compression method")
    parser.add_argument("--quality-threshold", type=float, default=0.5, help="Minimum quality score for content")
    parser.add_argument("--enable-incremental", action="store_true", help="Enable incremental updates")
    parser.add_argument("--enable-deduplication", action="store_true", help="Enable content deduplication")
    parser.add_argument("--similarity-threshold", type=float, default=0.8, help="Similarity threshold for deduplication")
    parser.add_argument("--enable-performance-monitoring", action="store_true", help="Enable performance monitoring")
    parser.add_argument("--state-storage-path", default="crawl_state", help="Path for storing crawl state")
    parser.add_argument("--enable-advanced-code-analysis", action="store_true", help="Enable advanced code analysis")
    parser.add_argument("--enable-content-validation", action="store_true", help="Enable content validation")
    parser.add_argument("--enable-rate-limiting", action="store_true", help="Enable rate limiting for API calls")
    parser.add_argument("--max-requests-per-minute", type=int, default=60, help="Maximum requests per minute")
    parser.add_argument("--max-retries", type=int, default=3, help="Maximum retry attempts")
    parser.add_argument("--enable-export-import", action="store_true", help="Enable export/import functionality")
    parser.add_argument("--export-formats", nargs="+", default=["json", "csv"], help="Export formats (json, csv, xml, yaml, sqlite)")
    parser.add_argument("--enable-plugin-system", action="store_true", help="Enable plugin system")
    parser.add_argument("--enable-ml-classification", action="store_true", help="Enable ML content classification")
    parser.add_argument("--enable-security-features", action="store_true", help="Enable security features")
    parser.add_argument("--enable-real-time-monitoring", action="store_true", help="Enable real-time monitoring dashboard")
    parser.add_argument("--monitoring-port", type=int, default=5000, help="Port for monitoring dashboard")
    parser.add_argument("--enable-distributed-processing", action="store_true", help="Enable distributed processing")
    parser.add_argument("--enable-advanced-analytics", action="store_true", help="Enable advanced analytics")
    parser.add_argument("--security-secret-key", help="Secret key for security features")
    parser.add_argument("--allowed-domains", nargs="+", help="Allowed domains for crawling")
    parser.add_argument("--blocked-domains", nargs="+", help="Blocked domains for crawling")
    parser.add_argument("--output-dir", default="crawl_results", help="Output directory")
    parser.add_argument("--save-files", action="store_true", help="Save results to files")
    
    args = parser.parse_args()
    
    # Create configuration based on source type
    if os.path.exists(args.source) and os.path.isdir(args.source):
        # Git repository configuration
        config = CrawlConfig(
            enable_git_crawling=True,
            git_max_files=args.max_files,
            git_max_file_size=args.max_file_size,
            git_analyze_commits=args.analyze_commits,
            git_max_commits=args.max_commits,
            enable_caching=args.enable_caching,
            cache_max_size=args.cache_size,
            cache_ttl_seconds=args.cache_ttl,
            batch_size=args.batch_size,
            enable_progress_tracking=args.enable_progress,
            enable_quality_analysis=args.enable_quality_analysis,
            enable_cross_reference_analysis=args.enable_cross_reference,
            compression_method=args.compression_method,
            quality_threshold=args.quality_threshold,
            enable_incremental_updates=args.enable_incremental,
            enable_deduplication=args.enable_deduplication,
            similarity_threshold=args.similarity_threshold,
            enable_performance_monitoring=args.enable_performance_monitoring,
            state_storage_path=args.state_storage_path,
            enable_advanced_code_analysis=args.enable_advanced_code_analysis,
            enable_content_validation=args.enable_content_validation,
            enable_rate_limiting=args.enable_rate_limiting,
            max_requests_per_minute=args.max_requests_per_minute,
            max_retries=args.max_retries,
            enable_export_import=args.enable_export_import,
            export_formats=args.export_formats,
            enable_plugin_system=args.enable_plugin_system,
            enable_ml_classification=args.enable_ml_classification,
            enable_security_features=args.enable_security_features,
            enable_real_time_monitoring=args.enable_real_time_monitoring,
            monitoring_port=args.monitoring_port,
            enable_distributed_processing=args.enable_distributed_processing,
            enable_advanced_analytics=args.enable_advanced_analytics,
            security_secret_key=args.security_secret_key,
            allowed_domains=args.allowed_domains,
            blocked_domains=args.blocked_domains
        )
    else:
        # Web crawling configuration
        config = CrawlConfig(
            max_depth=args.max_depth,
            max_pages=args.max_pages,
            enable_git_crawling=False,
            enable_caching=args.enable_caching,
            cache_max_size=args.cache_size,
            cache_ttl_seconds=args.cache_ttl,
            batch_size=args.batch_size,
            enable_progress_tracking=args.enable_progress,
            enable_quality_analysis=args.enable_quality_analysis,
            enable_cross_reference_analysis=args.enable_cross_reference,
            compression_method=args.compression_method,
            quality_threshold=args.quality_threshold,
            enable_incremental_updates=args.enable_incremental,
            enable_deduplication=args.enable_deduplication,
            similarity_threshold=args.similarity_threshold,
            enable_performance_monitoring=args.enable_performance_monitoring,
            state_storage_path=args.state_storage_path,
            enable_advanced_code_analysis=args.enable_advanced_code_analysis,
            enable_content_validation=args.enable_content_validation,
            enable_rate_limiting=args.enable_rate_limiting,
            max_requests_per_minute=args.max_requests_per_minute,
            max_retries=args.max_retries,
            enable_export_import=args.enable_export_import,
            export_formats=args.export_formats,
            enable_plugin_system=args.enable_plugin_system,
            enable_ml_classification=args.enable_ml_classification,
            enable_security_features=args.enable_security_features,
            enable_real_time_monitoring=args.enable_real_time_monitoring,
            monitoring_port=args.monitoring_port,
            enable_distributed_processing=args.enable_distributed_processing,
            enable_advanced_analytics=args.enable_advanced_analytics,
            security_secret_key=args.security_secret_key,
            allowed_domains=args.allowed_domains,
            blocked_domains=args.blocked_domains
        )
    
    try:
        crawl_data, episodes = await crawl_any_source(
            args.source, 
            args.project_name, 
            config,
            args.episode_format
        )
        
        if args.save_files:
            save_crawl_results(crawl_data, episodes, args.output_dir)
        
        print(f"\nCrawl Summary:")
        if 'pages_crawled' in crawl_data:
            print(f"  Pages crawled: {crawl_data['pages_crawled']}")
        if 'total_files' in crawl_data:
            print(f"  Files analyzed: {crawl_data['total_files']}")
        if 'commits' in crawl_data:
            print(f"  Commits analyzed: {len(crawl_data['commits'])}")
        print(f"  Episodes created: {len(episodes)}")
        print(f"  Group ID: {episodes[0]['group_id'] if episodes else 'N/A'}")
        
        return crawl_data, episodes
        
    except Exception as e:
        logger.error(f"Crawl failed: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())