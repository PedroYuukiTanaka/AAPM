from sqlalchemy.orm import Session

from app.models import Notification


class NotificationService:
    @staticmethod
    def get_user_notifications(db: Session, user_id: str, unread_only: bool = False):
        query = db.query(Notification).filter(Notification.user_id == user_id)

        if unread_only:
            query = query.filter(Notification.is_read == False)  # noqa: E712

        priority_order = {
            "URGENTE": 0,
            "ALTA": 1,
            "NORMAL": 2,
            "BAIXA": 3,
        }
        notifications = query.order_by(Notification.created_at.desc()).all()
        return sorted(
            notifications,
            key=lambda item: (
                item.is_read,
                priority_order.get(item.priority, 9),
                -item.created_at.timestamp(),
            ),
        )

    @staticmethod
    def mark_as_read(db: Session, notification_id: str) -> Notification | None:
        notification = db.query(Notification).filter(Notification.id == notification_id).first()
        if not notification:
            return None

        notification.is_read = True
        db.commit()
        db.refresh(notification)
        return notification

    @staticmethod
    def mark_all_as_read(db: Session, user_id: str) -> int:
        count = (
            db.query(Notification)
            .filter(
                Notification.user_id == user_id,
                Notification.is_read == False,  # noqa: E712
            )
            .update({"is_read": True})
        )
        db.commit()
        return count

    @staticmethod
    def delete_notification(db: Session, notification_id: str) -> bool:
        notification = db.query(Notification).filter(Notification.id == notification_id).first()
        if not notification:
            return False

        db.delete(notification)
        db.commit()
        return True

    @staticmethod
    def get_unread_count(db: Session, user_id: str) -> int:
        return (
            db.query(Notification)
            .filter(
                Notification.user_id == user_id,
                Notification.is_read == False,  # noqa: E712
            )
            .count()
        )
