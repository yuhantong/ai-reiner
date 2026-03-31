"""
AI Reiner Database

SQLite database for persistent storage of captures.
"""

import sqlite3
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from contextlib import contextmanager

import sys
sys.path.insert(0, str(Path(__file__).parent))

from models import CaptureRequest, Context


logger = logging.getLogger(__name__)


class Database:
    """SQLite database for AI Reiner."""

    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize database.

        Args:
            db_path: Path to database file. If None, uses default location.
        """
        if db_path is None:
            # Default to ~/.refiner/captures.db
            data_dir = Path.home() / ".refiner"
            data_dir.mkdir(parents=True, exist_ok=True)
            db_path = data_dir / "captures.db"

        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        logger.info(f"Database: {self.db_path}")

        # Initialize database schema
        self._init_schema()

    @contextmanager
    def _get_connection(self):
        """Get database connection with context manager."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()

    def _init_schema(self):
        """Initialize database schema."""
        with self._get_connection() as conn:
            # First, migrate any existing database before creating indexes
            self._migrate_schema(conn)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS captures (
                    id TEXT PRIMARY KEY,
                    type TEXT NOT NULL,
                    topic TEXT,
                    source TEXT NOT NULL,
                    tags TEXT,
                    timestamp REAL NOT NULL,
                    context_workspace TEXT,
                    context_active_file TEXT,
                    context_git_branch TEXT,
                    context_language TEXT,
                    messages_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    refined BOOLEAN DEFAULT FALSE,
                    refined_at TIMESTAMP,
                    refined_count INTEGER DEFAULT 0,
                    original_path TEXT,
                    refined_path TEXT
                )
            """)

            # Create associations table for tracking relationships
            conn.execute("""
                CREATE TABLE IF NOT EXISTS associations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    capture_id TEXT NOT NULL,
                    related_id TEXT NOT NULL,
                    association_type TEXT NOT NULL DEFAULT 'similar',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (capture_id) REFERENCES captures(id) ON DELETE CASCADE,
                    FOREIGN KEY (related_id) REFERENCES captures(id) ON DELETE CASCADE
                )
            """)

            # Create indexes for common queries
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_type
                ON captures(type)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_timestamp
                ON captures(timestamp DESC)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_source
                ON captures(source)
            """)

            # Only create refined index if column exists
            try:
                conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_refined
                    ON captures(refined)
                """)
            except sqlite3.OperationalError:
                # Column doesn't exist yet, will be added in migration
                pass

            # Create associations indexes
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_associations_capture
                ON associations(capture_id)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_associations_type
                ON associations(association_type)
            """)

            logger.info("Database schema initialized")

    def _migrate_schema(self, conn):
        """Migrate existing database schema."""
        # Check if columns exist, add if not
        existing_columns = conn.execute("PRAGMA table_info(captures)").fetchall()
        existing_names = {row[1] for row in existing_columns}

        new_columns = {
            "refined": "ALTER TABLE captures ADD COLUMN refined BOOLEAN DEFAULT FALSE",
            "refined_at": "ALTER TABLE captures ADD COLUMN refined_at TIMESTAMP",
            "refined_count": "ALTER TABLE captures ADD COLUMN refined_count INTEGER DEFAULT 0",
            "original_path": "ALTER TABLE captures ADD COLUMN original_path TEXT",
            "refined_path": "ALTER TABLE captures ADD COLUMN refined_path TEXT",
        }

        for column, alter_sql in new_columns.items():
            if column not in existing_names:
                try:
                    conn.execute(alter_sql)
                    logger.info(f"Added column: {column}")
                except sqlite3.OperationalError as e:
                    # Column might have been added concurrently
                    logger.debug(f"Could not add column {column}: {e}")

    def save_capture(self, capture: CaptureRequest) -> bool:
        """
        Save a capture to database.

        Args:
            capture: CaptureRequest object

        Returns:
            True if successful
        """
        try:
            with self._get_connection() as conn:
                # Serialize messages
                messages_json = json.dumps([
                    {"role": msg.role, "content": msg.content}
                    for msg in capture.messages
                ])

                # Serialize tags
                tags_json = json.dumps(capture.tags) if capture.tags else None

                # Get context
                ctx = capture.context

                # Convert timestamp to ISO format
                created_iso = datetime.fromtimestamp(capture.timestamp).isoformat()

                conn.execute("""
                    INSERT OR REPLACE INTO captures (
                        id, type, topic, source, tags, timestamp,
                        context_workspace, context_active_file, context_git_branch, context_language,
                        messages_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    capture.id,
                    capture.type.value,
                    capture.topic,
                    capture.source,
                    tags_json,
                    capture.timestamp,
                    ctx.workspace,
                    ctx.active_file,
                    ctx.git_branch,
                    ctx.language,
                    messages_json,
                    created_iso,
                ))

                logger.info(f"Saved capture {capture.id} to database")
                return True

        except Exception as e:
            logger.error(f"Failed to save capture: {e}")
            return False

    def get_capture(self, capture_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a capture by ID.

        Args:
            capture_id: Capture ID

        Returns:
            Capture dict or None
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("""
                    SELECT * FROM captures WHERE id = ?
                """, (capture_id,))

                row = cursor.fetchone()

                if not row:
                    return None

                return self._row_to_dict(row)

        except Exception as e:
            logger.error(f"Failed to get capture: {e}")
            return None

    def list_captures(
        self,
        limit: int = 50,
        offset: int = 0,
        doc_type: Optional[str] = None,
        source: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        List captures with filters.

        Args:
            limit: Max number of results
            offset: Number of results to skip
            doc_type: Filter by document type
            source: Filter by source

        Returns:
            List of capture dicts
        """
        try:
            with self._get_connection() as conn:
                # Build query
                query = "SELECT * FROM captures WHERE 1=1"
                params = []

                if doc_type:
                    query += " AND type = ?"
                    params.append(doc_type)

                if source:
                    query += " AND source = ?"
                    params.append(source)

                query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
                params.extend([limit, offset])

                cursor = conn.execute(query, params)
                rows = cursor.fetchall()

                return [self._row_to_dict(row) for row in rows]

        except Exception as e:
            logger.error(f"Failed to list captures: {e}")
            return []

    def count_captures(
        self,
        doc_type: Optional[str] = None,
        source: Optional[str] = None
    ) -> int:
        """
        Count captures with filters.

        Args:
            doc_type: Filter by document type
            source: Filter by source

        Returns:
            Count of captures
        """
        try:
            with self._get_connection() as conn:
                query = "SELECT COUNT(*) FROM captures WHERE 1=1"
                params = []

                if doc_type:
                    query += " AND type = ?"
                    params.append(doc_type)

                if source:
                    query += " AND source = ?"
                    params.append(source)

                cursor = conn.execute(query, params)
                return cursor.fetchone()[0]

        except Exception as e:
            logger.error(f"Failed to count captures: {e}")
            return 0

    def delete_capture(self, capture_id: str) -> bool:
        """
        Delete a capture by ID.

        Args:
            capture_id: Capture ID

        Returns:
            True if deleted
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("""
                    DELETE FROM captures WHERE id = ?
                """, (capture_id,))

                deleted = cursor.rowcount > 0
                if deleted:
                    logger.info(f"Deleted capture {capture_id}")

                return deleted

        except Exception as e:
            logger.error(f"Failed to delete capture: {e}")
            return False

    def _row_to_dict(self, row: sqlite3.Row) -> Dict[str, Any]:
        """Convert database row to dict."""
        # Parse JSON fields
        messages = json.loads(row["messages_json"])
        tags = json.loads(row["tags"]) if row["tags"] else None

        return {
            "id": row["id"],
            "type": row["type"],
            "topic": row["topic"],
            "source": row["source"],
            "tags": tags,
            "timestamp": row["timestamp"],
            "created_at": row["created_at"],
            "context": {
                "workspace": row["context_workspace"],
                "active_file": row["context_active_file"],
                "git_branch": row["context_git_branch"],
                "language": row["context_language"],
            },
            "messages": messages,
            "message_count": len(messages),
            "refined": row.get("refined", False),
            "refined_at": row.get("refined_at"),
            "refined_count": row.get("refined_count", 0),
            "original_path": row.get("original_path"),
            "refined_path": row.get("refined_path"),
        }

    def migrate_from_dict(self, captures_dict: Dict[str, CaptureRequest]) -> int:
        """
        Migrate captures from in-memory dict to database.

        Args:
            captures_dict: Dictionary of captures

        Returns:
            Number of captures migrated
        """
        migrated = 0

        for capture in captures_dict.values():
            if self.save_capture(capture):
                migrated += 1
            else:
                logger.warning(f"Failed to migrate capture {capture.id}")

        logger.info(f"Migrated {migrated}/{len(captures_dict)} captures")
        return migrated

    def cleanup_old_captures(self, days: int = 30) -> int:
        """
        Delete captures older than specified days.

        Args:
            days: Number of days to keep

        Returns:
            Number of captures deleted
        """
        try:
            with self._get_connection() as conn:
                cutoff_timestamp = datetime.now().timestamp() - (days * 86400)

                cursor = conn.execute("""
                    DELETE FROM captures
                    WHERE timestamp < ?
                """, (cutoff_timestamp,))

                deleted = cursor.rowcount
                logger.info(f"Cleaned up {deleted} captures older than {days} days")
                return deleted

        except Exception as e:
            logger.error(f"Failed to cleanup old captures: {e}")
            return 0

    def update_refine_status(
        self,
        capture_id: str,
        refined_path: str,
        original_path: Optional[str] = None
    ) -> bool:
        """
        Update capture's refine status.

        Args:
            capture_id: Capture ID
            refined_path: Path to the refined markdown file
            original_path: Optional path to the original markdown file

        Returns:
            True if successful
        """
        try:
            with self._get_connection() as conn:
                # Get current refined count
                cursor = conn.execute("""
                    SELECT refined_count FROM captures WHERE id = ?
                """, (capture_id,))
                row = cursor.fetchone()
                if not row:
                    return False
                refined_count = (row[0] or 0) + 1

                # Update refine status
                refined_at = datetime.now().isoformat()
                conn.execute("""
                    UPDATE captures
                    SET refined = TRUE,
                        refined_at = ?,
                        refined_count = ?,
                        refined_path = ?
                """, (refined_at, refined_count, refined_path))

                # Also update original_path if provided
                if original_path:
                    conn.execute("""
                        UPDATE captures
                        SET original_path = ?
                        WHERE id = ?
                    """, (original_path, capture_id))

                logger.info(f"Updated refine status for {capture_id}")
                return True

        except Exception as e:
            logger.error(f"Failed to update refine status: {e}")
            return False

    def set_original_path(self, capture_id: str, original_path: str) -> bool:
        """
        Set the original markdown file path for a capture.

        Args:
            capture_id: Capture ID
            original_path: Path to the original markdown file

        Returns:
            True if successful
        """
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    UPDATE captures
                    SET original_path = ?
                    WHERE id = ?
                """, (original_path, capture_id))

                logger.info(f"Set original_path for {capture_id}")
                return True

        except Exception as e:
            logger.error(f"Failed to set original_path: {e}")
            return False

    def find_similar_captures(
        self,
        topic: str,
        doc_type: Optional[str] = None,
        threshold: float = 0.7,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Find captures with similar topics using simple text similarity.

        Args:
            topic: Topic to compare against
            doc_type: Optional document type filter
            threshold: Similarity threshold (0-1)
            limit: Maximum results

        Returns:
            List of similar captures with similarity scores
        """
        try:
            with self._get_connection() as conn:
                # Get all captures of the same type
                if doc_type:
                    cursor = conn.execute("""
                        SELECT id, type, topic, source, created_at
                        FROM captures
                        WHERE type = ?
                        ORDER BY timestamp DESC
                    """, (doc_type,))
                else:
                    cursor = conn.execute("""
                        SELECT id, type, topic, source, created_at
                        FROM captures
                        ORDER BY timestamp DESC
                    """)

                all_captures = []
                for row in cursor.fetchall():
                    all_captures.append({
                        "id": row[0],
                        "type": row[1],
                        "topic": row[2],
                        "source": row[3],
                        "created_at": row[4]
                    })

                # Calculate similarity
                similar = []
                topic_lower = topic.lower()

                for capture in all_captures[:50]:  # Limit comparison
                    capture_topic = capture.get("topic", "")
                    if not capture_topic:
                        continue

                    # Simple similarity: word overlap and sequence matching
                    similarity = self._calculate_similarity(topic_lower, capture_topic.lower())

                    if similarity >= threshold:
                        similar.append({
                            **capture,
                            "similarity": round(similarity, 2)
                        })

                # Sort by similarity and limit
                similar.sort(key=lambda x: x["similarity"], reverse=True)
                return similar[:limit]

        except Exception as e:
            logger.error(f"Error finding similar captures: {e}")
            return []

    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between two text strings.

        Uses a combination of word overlap and sequence matching.
        """
        import difflib

        # Word overlap (Jaccard-like)
        words1 = set(text1.split())
        words2 = set(text2.split())

        if not words1 or not words2:
            return 0.0

        intersection = words1 & words2
        union = words1 | words2
        word_overlap = len(intersection) / len(union) if union else 0

        # Sequence matching (difflib)
        sequence_ratio = difflib.SequenceMatcher(None, text1, text2).ratio()

        # Weighted average
        return word_overlap * 0.4 + sequence_ratio * 0.6

    def get_related_captures(self, capture_id: str, max_depth: int = 2) -> Dict[str, Any]:
        """
        Get captures related to a given capture.

        Args:
            capture_id: The capture ID
            max_depth: Maximum relationship depth

        Returns:
            Dict with the capture and its related captures
        """
        try:
            capture = self.get_capture(capture_id)
            if not capture:
                return {"capture_id": capture_id, "related": []}

            # Find similar captures
            similar = self.find_similar_captures(
                capture.get("topic", ""),
                capture.get("type"),
                threshold=0.5,
                limit=5
            )

            # Filter out the capture itself
            related = [c for c in similar if c["id"] != capture_id]

            return {
                "capture_id": capture_id,
                "topic": capture.get("topic"),
                "related": related,
                "total_related": len(related)
            }

        except Exception as e:
            logger.error(f"Error getting related captures: {e}")
            return {"capture_id": capture_id, "related": []}

    def create_association(
        self,
        capture_id: str,
        related_id: str,
        association_type: str = "similar"
    ) -> bool:
        """
        Create an association between two captures.

        Args:
            capture_id: Primary capture ID
            related_id: Related capture ID
            association_type: Type of association (similar, duplicate, related)

        Returns:
            True if successful
        """
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    INSERT INTO associations (capture_id, related_id, association_type, created_at)
                    VALUES (?, ?, ?, ?)
                """, (capture_id, related_id, association_type, datetime.now().isoformat()))

                logger.info(f"Created association: {capture_id} -> {related_id} ({association_type})")
                return True

        except Exception as e:
            logger.error(f"Failed to create association: {e}")
            return False

    def get_associations(self, capture_id: str) -> List[Dict[str, Any]]:
        """
        Get all associations for a capture.

        Args:
            capture_id: The capture ID

        Returns:
            List of associations
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("""
                    SELECT related_id, association_type, created_at
                    FROM associations
                    WHERE capture_id = ?
                    ORDER BY created_at DESC
                """, (capture_id,))

                associations = []
                for row in cursor.fetchall():
                    related_capture = self.get_capture(row[0])
                    if related_capture:
                        associations.append({
                            "capture": related_capture,
                            "association_type": row[1],
                            "created_at": row[2]
                        })

                return associations

        except Exception as e:
            logger.error(f"Failed to get associations: {e}")
            return []

    def search_by_tag(self, tag: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Search captures by tag.

        Args:
            tag: Tag to search for
            limit: Maximum results

        Returns:
            List of captures with the tag
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("""
                    SELECT id, type, topic, source, tags, created_at
                    FROM captures
                    WHERE tags LIKE ?
                    ORDER BY timestamp DESC
                    LIMIT ?
                """, (f"%{tag}%", limit))

                results = []
                for row in cursor.fetchall():
                    results.append({
                        "id": row[0],
                        "type": row[1],
                        "topic": row[2],
                        "source": row[3],
                        "tags": row[4],
                        "created_at": row[5]
                    })

                return results

        except Exception as e:
            logger.error(f"Failed to search by tag: {e}")
            return []


# Global database instance
_db: Optional[Database] = None


def get_database() -> Database:
    """Get global database instance."""
    global _db
    if _db is None:
        _db = Database()
    return _db
