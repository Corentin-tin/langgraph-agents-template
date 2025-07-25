"""
Process transparency logging for Web Sourcing agent.

This module provides comprehensive logging capabilities for web sourcing operations,
ensuring full transparency and reproducibility of research processes.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


class WebSourcingProcessLogger:
    """
    Handles comprehensive logging of web sourcing processes for transparency.
    
    Creates three types of log files:
    1. Main session log - overall process summary
    2. Search queries log - detailed query generation information
    3. Tavily results log - complete search results and selection details
    """
    
    def __init__(self, project_path: str, user_query: str):
        """
        Initialize the process logger.
        
        Args:
            project_path (str): Path to the project directory
            user_query (str): The original user query
        """
        self.project_path = Path(project_path)
        self.user_query = user_query
        self.session_id = self._generate_session_id()
        self.timestamp = datetime.now()
        
        # Initialize process data
        self.session_data = {
            "session_id": self.session_id,
            "timestamp": self.timestamp.isoformat(),
            "user_query": user_query,
            "parameters": {},
            "project_info": {},
            "execution_summary": {}
        }
        
        self.queries_data = {
            "session_id": self.session_id,
            "user_query": user_query,
            "language_config": {},
            "generated_queries": []
        }
        
        self.results_data = {
            "session_id": self.session_id,
            "search_results": {},
            "selection_summary": {}
        }
        
        # Ensure log directory exists
        self.log_dir = self.project_path / "web_sources" / "process_logs"
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Initialized process logger for session: {self.session_id}")
    
    def _generate_session_id(self) -> str:
        """Generate a unique session ID."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"ws_{timestamp}"
    
    def log_parameters(self, parameters: Dict[str, Any]) -> None:
        """Log the parameters used for web sourcing."""
        self.session_data["parameters"] = parameters.copy()
        logger.debug(f"Logged parameters: {len(parameters)} items")
    
    def log_project_info(self, project_name: str, project_path: str, created_new: bool = False) -> None:
        """Log project information."""
        self.session_data["project_info"] = {
            "project_name": project_name,
            "project_path": project_path,
            "created_new_project": created_new
        }
        logger.debug(f"Logged project info: {project_name}")
    
    def log_query_generation(
        self, 
        language_config: Dict[str, Any], 
        generated_queries: List[str]
    ) -> None:
        """
        Log the query generation process.
        
        Args:
            language_config: Configuration for language and multilingual settings
            generated_queries: List of generated search queries
        """
        self.queries_data["language_config"] = language_config
        
        # Process queries and detect language/operators
        processed_queries = []
        for i, query in enumerate(generated_queries, 1):
            query_info = {
                "query_id": i,
                "query_text": query,
                "language": self._detect_query_language(query, language_config),
                "search_operators": self._extract_search_operators(query)
            }
            processed_queries.append(query_info)
        
        self.queries_data["generated_queries"] = processed_queries
        logger.info(f"Logged {len(generated_queries)} generated queries")
    
    def _detect_query_language(self, query: str, language_config: Dict[str, Any]) -> str:
        """Simple heuristic to detect query language."""
        query_lower = query.lower()
        
        # Dutch language indicators
        dutch_words = [
            "nederland", "nederlande", "hollandse", "dutch", "nl", "duurzaam", 
            "beleid", "politiek", "regering", "wetgeving", "maatschappij",
            "economie", "bedrijven", "samenleving", "ontwikkeling"
        ]
        
        # German language indicators  
        german_words = [
            "deutschland", "deutsch", "deutsche", "german", "de", "politik",
            "wirtschaft", "gesellschaft", "regierung", "unternehmen"
        ]
        
        # French language indicators
        french_words = [
            "france", "français", "française", "french", "fr", "politique",
            "économie", "société", "gouvernement", "entreprises"
        ]
        
        if any(word in query_lower for word in dutch_words):
            return "dutch"
        elif any(word in query_lower for word in german_words):
            return "german"  
        elif any(word in query_lower for word in french_words):
            return "french"
        else:
            return "english"
    
    def _extract_search_operators(self, query: str) -> List[str]:
        """Extract search operators from query."""
        operators = []
        
        operator_patterns = [
            ("site:", "site:"),
            ("intitle:", "intitle:"),
            ("filetype:", "filetype:"),
            ("inurl:", "inurl:"),
            ("OR", "OR"),
            ('"', "quotes")
        ]
        
        for pattern, op_name in operator_patterns:
            if pattern in query:
                operators.append(op_name)
        
        return operators
    
    def log_search_results(
        self, 
        search_results: Dict[str, List[Dict[str, Any]]], 
        selected_urls: List[Dict[str, Any]],
        selection_strategy: str
    ) -> None:
        """
        Log search results and URL selection process.
        
        Args:
            search_results: Results from Tavily searches
            selected_urls: URLs selected for processing
            selection_strategy: Strategy used for URL selection
        """
        # Process search results with selection status
        processed_results = {}
        selected_url_set = {url_data.get("url") for url_data in selected_urls}
        
        for query, results in search_results.items():
            processed_query_results = []
            
            for i, result in enumerate(results, 1):
                url = result.get("url", "")
                is_selected = url in selected_url_set
                
                # Find corresponding markdown file if selected
                file_path = None
                if is_selected:
                    # Find the file path from selected_urls
                    for url_data in selected_urls:
                        if url_data.get("url") == url:
                            # Generate expected file path (this is a simplified version)
                            domain = urlparse(url).netloc if url else "unknown"
                            file_path = f"web_sources/documents/{i:03d}_{domain}.md"
                            break
                
                processed_result = {
                    "result_id": f"r_{i:03d}",
                    "title": result.get("title", ""),
                    "url": url,
                    "score": result.get("score", 0),
                    "content_preview": result.get("content", "")[:200] + "..." if result.get("content") else "",
                    "selected_for_processing": is_selected,
                    "conversion_status": "pending" if is_selected else "not_selected",
                    "file_path": file_path if is_selected else None
                }
                processed_query_results.append(processed_result)
            
            processed_results[query] = processed_query_results
        
        self.results_data["search_results"] = processed_results
        
        # Create selection summary
        total_results = sum(len(results) for results in search_results.values())
        domain_count = {}
        
        for url_data in selected_urls:
            url = url_data.get("url", "")
            if url:
                domain = urlparse(url).netloc
                tld = domain.split('.')[-1] if '.' in domain else 'unknown'
                domain_count[tld] = domain_count.get(tld, 0) + 1
        
        self.results_data["selection_summary"] = {
            "total_results": total_results,
            "urls_selected": len(selected_urls),
            "selection_strategy": selection_strategy,
            "domain_distribution": domain_count
        }
        
        logger.info(f"Logged search results: {total_results} total, {len(selected_urls)} selected")
    
    def update_conversion_status(self, url: str, status: str, file_path: Optional[str] = None) -> None:
        """
        Update the conversion status of a specific URL.
        
        Args:
            url: The URL that was processed
            status: "success" or "failed"
            file_path: Path to the created file (if successful)
        """
        # Find and update the URL in results_data
        for query_results in self.results_data["search_results"].values():
            for result in query_results:
                if result["url"] == url:
                    result["conversion_status"] = status
                    if file_path and status == "success":
                        result["file_path"] = file_path
                    break
    
    def log_execution_summary(
        self,
        total_queries: int,
        successful_searches: int,
        total_results: int,
        urls_selected: int,
        documents_created: int,
        execution_time: float
    ) -> None:
        """Log the final execution summary."""
        self.session_data["execution_summary"] = {
            "total_queries_generated": total_queries,
            "successful_searches": successful_searches,
            "total_search_results": total_results,
            "urls_selected": urls_selected,
            "documents_created": documents_created,
            "execution_time_seconds": round(execution_time, 2)
        }
        logger.info(f"Logged execution summary: {documents_created}/{urls_selected} documents created")
    
    def save_logs(self) -> Dict[str, Path]:
        """
        Save all log files and return their paths.
        
        Returns:
            Dictionary mapping log type to file path
        """
        timestamp_str = self.timestamp.strftime("%Y%m%d_%H%M%S")
        
        log_files = {
            "session": self.log_dir / f"websourcing_session_{timestamp_str}.json",
            "queries": self.log_dir / f"search_queries_{timestamp_str}.json",
            "results": self.log_dir / f"tavily_results_{timestamp_str}.json"
        }
        
        try:
            # Save session log
            with open(log_files["session"], 'w', encoding='utf-8') as f:
                json.dump(self.session_data, f, indent=2, ensure_ascii=False)
            
            # Save queries log
            with open(log_files["queries"], 'w', encoding='utf-8') as f:
                json.dump(self.queries_data, f, indent=2, ensure_ascii=False)
            
            # Save results log
            with open(log_files["results"], 'w', encoding='utf-8') as f:
                json.dump(self.results_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved process logs: {len(log_files)} files")
            return log_files
            
        except Exception as e:
            logger.error(f"Failed to save process logs: {str(e)}")
            raise
    
    def get_session_summary(self) -> Dict[str, Any]:
        """Get a summary of the current session for immediate use."""
        return {
            "session_id": self.session_id,
            "user_query": self.user_query,
            "timestamp": self.timestamp.isoformat(),
            "parameters": self.session_data.get("parameters", {}),
            "execution_summary": self.session_data.get("execution_summary", {})
        }