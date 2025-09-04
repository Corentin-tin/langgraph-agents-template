"""
Session management utility for Chainlit application.

This module handles session data, agent state management,
and persistent storage for the Chainlit interface.
"""

import logging
import threading
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta

# Initialize logger
logger = logging.getLogger(__name__)


class SessionManager:
    """Manages session data and state for Chainlit agents."""
    
    def __init__(self):
        """Initialize the session manager."""
        self._sessions: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.RLock()
        self._cleanup_interval = timedelta(hours=24)  # Cleanup sessions older than 24 hours
        self._last_cleanup = datetime.now()
    
    def create_session(self, session_id: str) -> Dict[str, Any]:
        """
        Create a new session or return existing one.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            Session data dictionary
        """
        with self._lock:
            if session_id not in self._sessions:
                self._sessions[session_id] = {
                    'created_at': datetime.now(),
                    'last_activity': datetime.now(),
                    'current_agent': None,
                    'agent_wrapper': None,
                    'messages': [],
                    'settings': {},
                    'agent_specific_data': {},
                    'uploaded_files': [],
                    'session_metadata': {}
                }
                logger.info(f"Created new session: {session_id}")
            else:
                # Update last activity
                self._sessions[session_id]['last_activity'] = datetime.now()
                logger.info(f"Accessed existing session: {session_id}")
            
            # Trigger cleanup if needed
            self._maybe_cleanup_sessions()
            
            return self._sessions[session_id]
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session data for the given session ID.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            Session data dictionary or None if not found
        """
        with self._lock:
            if session_id in self._sessions:
                # Update last activity
                self._sessions[session_id]['last_activity'] = datetime.now()
                return self._sessions[session_id]
            return None
    
    def update_session(self, session_id: str, data: Dict[str, Any]) -> bool:
        """
        Update session data.
        
        Args:
            session_id: Unique session identifier
            data: Data to update in the session
            
        Returns:
            True if update was successful, False if session not found
        """
        with self._lock:
            if session_id in self._sessions:
                self._sessions[session_id].update(data)
                self._sessions[session_id]['last_activity'] = datetime.now()
                logger.debug(f"Updated session {session_id} with keys: {list(data.keys())}")
                return True
            return False
    
    def set_current_agent(self, session_id: str, agent_name: str, agent_wrapper) -> bool:
        """
        Set the current agent for a session.
        
        Args:
            session_id: Unique session identifier
            agent_name: Name of the agent to set as current
            agent_wrapper: The agent wrapper instance
            
        Returns:
            True if successful, False if session not found
        """
        with self._lock:
            if session_id in self._sessions:
                self._sessions[session_id]['current_agent'] = agent_name
                self._sessions[session_id]['agent_wrapper'] = agent_wrapper
                self._sessions[session_id]['last_activity'] = datetime.now()
                
                # Initialize agent-specific data if not exists
                if agent_name not in self._sessions[session_id]['agent_specific_data']:
                    self._sessions[session_id]['agent_specific_data'][agent_name] = {}
                
                logger.info(f"Set current agent for session {session_id}: {agent_name}")
                return True
            return False
    
    def get_current_agent(self, session_id: str) -> Optional[str]:
        """
        Get the current agent for a session.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            Current agent name or None
        """
        with self._lock:
            session_data = self.get_session(session_id)
            return session_data.get('current_agent') if session_data else None
    
    def get_agent_wrapper(self, session_id: str):
        """
        Get the current agent wrapper for a session.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            Current agent wrapper or None
        """
        with self._lock:
            session_data = self.get_session(session_id)
            return session_data.get('agent_wrapper') if session_data else None
    
    def update_session_settings(self, session_id: str, settings: Dict[str, Any]) -> bool:
        """
        Update session settings.
        
        Args:
            session_id: Unique session identifier
            settings: Settings to update
            
        Returns:
            True if successful, False if session not found
        """
        with self._lock:
            if session_id in self._sessions:
                self._sessions[session_id]['settings'].update(settings)
                self._sessions[session_id]['last_activity'] = datetime.now()
                logger.info(f"Updated settings for session {session_id}")
                return True
            return False
    
    def get_session_settings(self, session_id: str) -> Dict[str, Any]:
        """
        Get session settings.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            Session settings dictionary
        """
        with self._lock:
            session_data = self.get_session(session_id)
            return session_data.get('settings', {}) if session_data else {}
    
    def add_uploaded_file(self, session_id: str, file_info: Dict[str, Any]) -> bool:
        """
        Add uploaded file information to session.
        
        Args:
            session_id: Unique session identifier
            file_info: Information about the uploaded file
            
        Returns:
            True if successful, False if session not found
        """
        with self._lock:
            if session_id in self._sessions:
                self._sessions[session_id]['uploaded_files'].append(file_info)
                self._sessions[session_id]['last_activity'] = datetime.now()
                logger.info(f"Added uploaded file to session {session_id}: {file_info.get('name', 'Unknown')}")
                return True
            return False
    
    def get_uploaded_files(self, session_id: str) -> List[Dict[str, Any]]:
        """
        Get list of uploaded files for a session.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            List of uploaded file information
        """
        with self._lock:
            session_data = self.get_session(session_id)
            return session_data.get('uploaded_files', []) if session_data else []
    
    def store_agent_data(self, session_id: str, agent_name: str, data: Dict[str, Any]) -> bool:
        """
        Store agent-specific data.
        
        Args:
            session_id: Unique session identifier
            agent_name: Name of the agent
            data: Data to store for the agent
            
        Returns:
            True if successful, False if session not found
        """
        with self._lock:
            if session_id in self._sessions:
                if 'agent_specific_data' not in self._sessions[session_id]:
                    self._sessions[session_id]['agent_specific_data'] = {}
                
                if agent_name not in self._sessions[session_id]['agent_specific_data']:
                    self._sessions[session_id]['agent_specific_data'][agent_name] = {}
                
                self._sessions[session_id]['agent_specific_data'][agent_name].update(data)
                self._sessions[session_id]['last_activity'] = datetime.now()
                
                logger.debug(f"Stored data for agent {agent_name} in session {session_id}")
                return True
            return False
    
    def get_agent_data(self, session_id: str, agent_name: str) -> Dict[str, Any]:
        """
        Get agent-specific data.
        
        Args:
            session_id: Unique session identifier
            agent_name: Name of the agent
            
        Returns:
            Agent-specific data dictionary
        """
        with self._lock:
            session_data = self.get_session(session_id)
            if session_data:
                agent_data = session_data.get('agent_specific_data', {})
                return agent_data.get(agent_name, {})
            return {}
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            True if session was deleted, False if not found
        """
        with self._lock:
            if session_id in self._sessions:
                del self._sessions[session_id]
                logger.info(f"Deleted session: {session_id}")
                return True
            return False
    
    def get_session_stats(self) -> Dict[str, Any]:
        """
        Get statistics about current sessions.
        
        Returns:
            Dictionary with session statistics
        """
        with self._lock:
            now = datetime.now()
            active_sessions = 0
            agent_usage = {}
            
            for session_data in self._sessions.values():
                # Consider active if activity within last hour
                if (now - session_data['last_activity']).total_seconds() < 3600:
                    active_sessions += 1
                
                # Count agent usage
                current_agent = session_data.get('current_agent')
                if current_agent:
                    agent_usage[current_agent] = agent_usage.get(current_agent, 0) + 1
            
            return {
                'total_sessions': len(self._sessions),
                'active_sessions': active_sessions,
                'agent_usage': agent_usage,
                'last_cleanup': self._last_cleanup.isoformat()
            }
    
    def _maybe_cleanup_sessions(self) -> None:
        """Clean up old sessions if needed."""
        now = datetime.now()
        
        # Only cleanup every hour to avoid overhead
        if (now - self._last_cleanup).total_seconds() < 3600:
            return
        
        sessions_to_delete = []
        cutoff_time = now - self._cleanup_interval
        
        for session_id, session_data in self._sessions.items():
            if session_data['last_activity'] < cutoff_time:
                sessions_to_delete.append(session_id)
        
        # Delete old sessions
        for session_id in sessions_to_delete:
            del self._sessions[session_id]
            logger.info(f"Cleaned up old session: {session_id}")
        
        self._last_cleanup = now
        
        if sessions_to_delete:
            logger.info(f"Cleaned up {len(sessions_to_delete)} old sessions")
    
    def clear_all_sessions(self) -> int:
        """
        Clear all sessions (mainly for testing/debugging).
        
        Returns:
            Number of sessions that were cleared
        """
        with self._lock:
            count = len(self._sessions)
            self._sessions.clear()
            logger.warning(f"Cleared all {count} sessions")
            return count