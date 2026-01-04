"""
Database Module
Handles data persistence using SQLite
"""

import sqlite3
import json
import logging
from typing import Optional, Dict, List
from datetime import datetime

logger = logging.getLogger(__name__)


class Database:
    """
    SQLite database handler for storing processing results
    """
    
    def __init__(self, db_path: str = "lecture_notes.db"):
        """
        Initialize database connection
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        logger.info(f"Database initialized: {db_path}")
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def create_tables(self):
        """
        Create database tables if they don't exist
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Main results table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS results (
                session_id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                transcript TEXT,
                raw_transcript TEXT,
                summary TEXT,
                keywords TEXT,
                structured_notes TEXT,
                flashcards TEXT,
                quiz TEXT,
                difficulty TEXT,
                timestamp TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
        
        logger.info("Database tables created successfully")
    
    def save_result(self, session_id: str, result: Dict):
        """
        Save processing result to database
        
        Args:
            session_id: Unique session identifier
            result: Result dictionary containing all processed data
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO results 
                (session_id, filename, transcript, raw_transcript, summary, 
                 keywords, structured_notes, flashcards, quiz, difficulty, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id,
                result.get('filename'),
                result.get('transcript'),
                result.get('raw_transcript'),
                result.get('summary'),
                json.dumps(result.get('keywords', [])),
                result.get('structured_notes'),
                json.dumps(result.get('flashcards', [])),
                json.dumps(result.get('quiz', {})),
                json.dumps(result.get('difficulty', {})),
                result.get('timestamp')
            ))
            
            conn.commit()
            logger.info(f"Result saved for session: {session_id}")
            
        except Exception as e:
            logger.error(f"Error saving result: {str(e)}")
            conn.rollback()
            raise
        
        finally:
            conn.close()
    
    def get_result(self, session_id: str) -> Optional[Dict]:
        """
        Retrieve result by session ID
        
        Args:
            session_id: Session identifier
            
        Returns:
            Result dictionary or None if not found
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM results WHERE session_id = ?
        """, (session_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        # Parse JSON fields
        result = {
            'session_id': row[0],
            'filename': row[1],
            'transcript': row[2],
            'raw_transcript': row[3],
            'summary': row[4],
            'keywords': json.loads(row[5]),
            'structured_notes': row[6],
            'flashcards': json.loads(row[7]),
            'quiz': json.loads(row[8]),
            'difficulty': json.loads(row[9]),
            'timestamp': row[10]
        }
        
        return result
    
    def list_sessions(self, limit: int = 50) -> List[Dict]:
        """
        List all processing sessions
        
        Args:
            limit: Maximum number of sessions to return
            
        Returns:
            List of session summaries
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT session_id, filename, timestamp, created_at
            FROM results
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        sessions = [
            {
                'session_id': row[0],
                'filename': row[1],
                'timestamp': row[2],
                'created_at': row[3]
            }
            for row in rows
        ]
        
        return sessions
    
    def delete_result(self, session_id: str) -> bool:
        """
        Delete a result by session ID
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if deleted, False if not found
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            DELETE FROM results WHERE session_id = ?
        """, (session_id,))
        
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return deleted