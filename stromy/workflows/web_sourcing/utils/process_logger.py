"""
Process logging utilities for web sourcing workflow transparency.

Creates detailed logs of the web sourcing process for audit and debugging purposes.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


class WebSourcingProcessLogger:
    """Handles process logging for web sourcing workflow execution."""
    
    def __init__(self, project_path: str, session_id: str = None):
        """
        Initialize process logger.
        
        Args:
            project_path: Path to the project directory
            session_id: Unique session identifier (generated if not provided)
        """
        self.project_path = Path(project_path)
        self.session_id = session_id or datetime.now().strftime("%Y%m%d_%H%M%S")
        self.process_logs_dir = self.project_path / "web_sources" / "process_logs"
        
        # Ensure process logs directory exists
        self.process_logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize log files
        self.session_log_file = self.process_logs_dir / f"session_{self.session_id}.txt"
        self.queries_log_file = self.process_logs_dir / f"queries_{self.session_id}.json"
        self.results_log_file = self.process_logs_dir / f"search_results_{self.session_id}.json"
        
        # Start session log
        self._write_session_log("=== Web Sourcing Session Started ===")
        self._write_session_log(f"Session ID: {self.session_id}")
        self._write_session_log(f"Started at: {datetime.now().isoformat()}")
        self._write_session_log(f"Project: {self.project_path.name}")
    
    def _write_session_log(self, message: str):
        """Write message to session log file."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.session_log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] {message}\n")
    
    def log_user_query(self, user_query: str, config: Dict[str, Any]):
        """Log the initial user query and configuration."""
        self._write_session_log(f"User Query: {user_query}")
        self._write_session_log(f"Number of queries to generate: {config.get('num_search_queries', 'unknown')}")
        self._write_session_log(f"Max results per query: {config.get('max_results_per_query', 'unknown')}")
        self._write_session_log(f"Search country: {config.get('search_country', 'global')}")
        self._write_session_log(f"Languages: {config.get('query_languages', ['english'])}")
    
    def log_generated_queries(self, queries: List[str]):
        """Log the generated search queries."""
        self._write_session_log(f"Generated {len(queries)} search queries")
        
        # Save queries to JSON file
        queries_data = {
            "session_id": self.session_id,
            "timestamp": datetime.now().isoformat(),
            "user_query_processed": True,
            "generated_queries": queries,
            "query_count": len(queries)
        }
        
        with open(self.queries_log_file, 'w', encoding='utf-8') as f:
            json.dump(queries_data, f, indent=2, ensure_ascii=False)
        
        # Log queries to session log
        for i, query in enumerate(queries, 1):
            self._write_session_log(f"  Query {i}: {query}")
    
    def log_search_results(self, search_results: Dict[str, List[Dict[str, Any]]]):
        """Log the search results from Tavily."""
        total_results = sum(len(results) for results in search_results.values())
        self._write_session_log(f"Search completed: {len(search_results)} successful queries, {total_results} total results")
        
        # Save detailed results to JSON file
        results_data = {
            "session_id": self.session_id,
            "timestamp": datetime.now().isoformat(),
            "search_summary": {
                "successful_queries": len(search_results),
                "total_results": total_results,
                "queries_with_results": {query: len(results) for query, results in search_results.items()}
            },
            "detailed_results": search_results
        }
        
        with open(self.results_log_file, 'w', encoding='utf-8') as f:
            json.dump(results_data, f, indent=2, ensure_ascii=False)
        
        # Log summary to session log
        for query, results in search_results.items():
            self._write_session_log(f"  '{query}': {len(results)} results")
    
    def log_url_selection(self, selected_urls: List[Dict[str, Any]], strategy: str):
        """Log URL selection process."""
        self._write_session_log(f"URL Selection (strategy: {strategy})")
        self._write_session_log(f"Selected {len(selected_urls)} URLs for processing:")
        
        for i, url_info in enumerate(selected_urls, 1):
            url = url_info.get('url', 'unknown')
            title = url_info.get('title', 'No title')[:50] + ('...' if len(url_info.get('title', '')) > 50 else '')
            self._write_session_log(f"  {i}. {url} - {title}")
    
    def log_url_conversion_results(self, conversion_results: Dict[str, Any]):
        """Log URL to markdown conversion results."""
        successful = conversion_results.get('successful_conversions', 0)
        total = conversion_results.get('total_attempts', 0)
        errors = conversion_results.get('errors', [])
        
        self._write_session_log(f"URL Conversion: {successful}/{total} successful")
        
        if errors:
            self._write_session_log("Conversion errors:")
            for error in errors:
                self._write_session_log(f"  - {error}")
        
        # Log created files
        created_files = conversion_results.get('created_files', [])
        if created_files:
            self._write_session_log(f"Created {len(created_files)} markdown documents:")
            for file_path in created_files:
                self._write_session_log(f"  - {Path(file_path).name}")
    
    def log_session_completion(self, final_results: Dict[str, Any]):
        """Log session completion with final summary."""
        self._write_session_log("=== Session Completed ===")
        self._write_session_log(f"Completed at: {datetime.now().isoformat()}")
        
        # Extract summary information
        if 'compiled_results' in final_results:
            compiled = final_results['compiled_results']
            self._write_session_log(f"Final summary:")
            self._write_session_log(f"  - Search queries executed: {compiled.get('total_queries', 'unknown')}")
            self._write_session_log(f"  - Total search results: {compiled.get('total_results', 'unknown')}")
            self._write_session_log(f"  - URLs processed: {compiled.get('urls_processed', 'unknown')}")
            self._write_session_log(f"  - Documents created: {compiled.get('documents_created', 'unknown')}")
        
        # Log errors if any
        errors = final_results.get('errors', [])
        if errors:
            self._write_session_log(f"Session completed with {len(errors)} errors:")
            for error_type, error_msg in errors:
                self._write_session_log(f"  - {error_type}: {error_msg}")
        else:
            self._write_session_log("Session completed successfully with no errors")
    
    def get_session_info(self) -> Dict[str, Any]:
        """Get session information for external use."""
        return {
            "session_id": self.session_id,
            "project_path": str(self.project_path),
            "process_logs_dir": str(self.process_logs_dir),
            "log_files": {
                "session_log": str(self.session_log_file),
                "queries_log": str(self.queries_log_file),
                "results_log": str(self.results_log_file)
            }
        }