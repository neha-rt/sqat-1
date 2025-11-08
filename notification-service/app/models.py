"""Database models for Notification Service"""
import sqlite3
from datetime import datetime
from typing import List, Optional, Dict, Any
from app.config import config


class NotificationLog:
    """Notification log model"""
    
    def __init__(
        self,
        notification_id: str,
        customer_id: str,
        reference_id: str,
        reference_type: str,
        notification_type: str,
        channel: str,
        recipient: str,
        subject: Optional[str] = None,
        content: Optional[str] = None,
        status: str = 'PENDING',
        error_message: Optional[str] = None,
        sent_at: Optional[datetime] = None,
        created_at: Optional[datetime] = None
    ):
        self.notification_id = notification_id
        self.customer_id = customer_id
        self.reference_id = reference_id
        self.reference_type = reference_type
        self.notification_type = notification_type
        self.channel = channel
        self.recipient = recipient
        self.subject = subject
        self.content = content
        self.status = status
        self.error_message = error_message
        self.sent_at = sent_at
        self.created_at = created_at or datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'notification_id': self.notification_id,
            'customer_id': self.customer_id,
            'reference_id': self.reference_id,
            'reference_type': self.reference_type,
            'notification_type': self.notification_type,
            'channel': self.channel,
            'recipient': self.recipient,
            'subject': self.subject,
            'content': self.content,
            'status': self.status,
            'error_message': self.error_message,
            'sent_at': self.sent_at.isoformat() if self.sent_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Database:
    """Database manager using SQLite"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or config.DATABASE_PATH
        self._init_db()
    
    def _init_db(self):
        """Initialize database and create tables"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Create notifications_log table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications_log (
                notification_id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                reference_id TEXT NOT NULL,
                reference_type TEXT NOT NULL,
                notification_type TEXT NOT NULL,
                channel TEXT NOT NULL,
                recipient TEXT NOT NULL,
                subject TEXT,
                content TEXT,
                status TEXT NOT NULL,
                error_message TEXT,
                sent_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create indexes
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_customer_id 
            ON notifications_log(customer_id)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_reference 
            ON notifications_log(reference_id, reference_type)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_created_at 
            ON notifications_log(created_at DESC)
        ''')
        
        conn.commit()
        conn.close()
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def save_notification(self, notification: NotificationLog) -> NotificationLog:
        """Save notification to database"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO notifications_log (
                notification_id, customer_id, reference_id, reference_type,
                notification_type, channel, recipient, subject, content,
                status, error_message, sent_at, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            notification.notification_id,
            notification.customer_id,
            notification.reference_id,
            notification.reference_type,
            notification.notification_type,
            notification.channel,
            notification.recipient,
            notification.subject,
            notification.content,
            notification.status,
            notification.error_message,
            notification.sent_at,
            notification.created_at
        ))
        
        conn.commit()
        conn.close()
        
        return notification
    
    def update_notification_status(
        self,
        notification_id: str,
        status: str,
        error_message: Optional[str] = None,
        sent_at: Optional[datetime] = None
    ):
        """Update notification status"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE notifications_log
            SET status = ?, error_message = ?, sent_at = ?
            WHERE notification_id = ?
        ''', (status, error_message, sent_at, notification_id))
        
        conn.commit()
        conn.close()
    
    def get_notification(self, notification_id: str) -> Optional[NotificationLog]:
        """Get notification by ID"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM notifications_log WHERE notification_id = ?
        ''', (notification_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return self._row_to_notification(row)
    
    def get_notifications(
        self,
        customer_id: Optional[str] = None,
        reference_id: Optional[str] = None,
        notification_type: Optional[str] = None,
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[List[NotificationLog], int]:
        """Get notifications with filters and pagination"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Build query
        where_clauses = []
        params = []
        
        if customer_id:
            where_clauses.append('customer_id = ?')
            params.append(customer_id)
        
        if reference_id:
            where_clauses.append('reference_id = ?')
            params.append(reference_id)
        
        if notification_type:
            where_clauses.append('notification_type = ?')
            params.append(notification_type)
        
        if status:
            where_clauses.append('status = ?')
            params.append(status)
        
        where_sql = ' AND '.join(where_clauses) if where_clauses else '1=1'
        
        # Get total count
        cursor.execute(f'SELECT COUNT(*) FROM notifications_log WHERE {where_sql}', params)
        total = cursor.fetchone()[0]
        
        # Get paginated results
        offset = (page - 1) * page_size
        params.extend([page_size, offset])
        
        cursor.execute(f'''
            SELECT * FROM notifications_log
            WHERE {where_sql}
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
        ''', params)
        
        rows = cursor.fetchall()
        conn.close()
        
        notifications = [self._row_to_notification(row) for row in rows]
        
        return notifications, total
    
    def _row_to_notification(self, row: sqlite3.Row) -> NotificationLog:
        """Convert database row to NotificationLog"""
        return NotificationLog(
            notification_id=row['notification_id'],
            customer_id=row['customer_id'],
            reference_id=row['reference_id'],
            reference_type=row['reference_type'],
            notification_type=row['notification_type'],
            channel=row['channel'],
            recipient=row['recipient'],
            subject=row['subject'],
            content=row['content'],
            status=row['status'],
            error_message=row['error_message'],
            sent_at=datetime.fromisoformat(row['sent_at']) if row['sent_at'] else None,
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None
        )
    
    def get_stats(self) -> Dict[str, Any]:
        """Get notification statistics"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Total notifications
        cursor.execute('SELECT COUNT(*) FROM notifications_log')
        total = cursor.fetchone()[0]
        
        # By status
        cursor.execute('''
            SELECT status, COUNT(*) as count
            FROM notifications_log
            GROUP BY status
        ''')
        by_status = {row['status']: row['count'] for row in cursor.fetchall()}
        
        # By type
        cursor.execute('''
            SELECT notification_type, COUNT(*) as count
            FROM notifications_log
            GROUP BY notification_type
        ''')
        by_type = {row['notification_type']: row['count'] for row in cursor.fetchall()}
        
        # By channel
        cursor.execute('''
            SELECT channel, COUNT(*) as count
            FROM notifications_log
            GROUP BY channel
        ''')
        by_channel = {row['channel']: row['count'] for row in cursor.fetchall()}
        
        conn.close()
        
        return {
            'total': total,
            'by_status': by_status,
            'by_type': by_type,
            'by_channel': by_channel
        }


# Global database instance
db = Database()
