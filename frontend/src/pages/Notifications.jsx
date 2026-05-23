import { useEffect, useState } from 'react';
import api from '../services/api';
import './Notifications.css';

export default function Notifications() {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  async function fetchNotifications() {
    try {
      setLoading(true);
      const response = await api.get('/notifications/');
      setNotifications(response.data);
    } catch {
      setError('Não foi possível carregar as notificações.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchNotifications();
  }, []);

  async function markAllRead() {
    try {
      await api.put('/notifications/read-all');
      setNotifications((items) => items.map((item) => ({ ...item, is_read: true })));
    } catch {
      setError('Erro ao marcar notificações como lidas.');
    }
  }

  async function deleteNotification(notificationId) {
    try {
      await api.delete(`/notifications/${notificationId}`);
      setNotifications((items) => items.filter((item) => item.id !== notificationId));
    } catch {
      setError('Erro ao remover notificação.');
    }
  }

  function priorityBadge(priority) {
    if (priority === 'URGENTE') return <span className="badge urgent">Urgente</span>;
    if (priority === 'ALTA') return <span className="badge critical">Alta</span>;
    return <span className="badge normal">{priority}</span>;
  }

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <h1>Notificações</h1>
          <p>Alertas automáticos de estoque baixo e vencimento de armários.</p>
        </div>
        {notifications.some((item) => !item.is_read) && (
          <button className="btn-primary" type="button" onClick={markAllRead}>
            Marcar todas como lidas
          </button>
        )}
      </header>

      {error && <div className="form-error page-error">{error}</div>}

      {loading ? (
        <p className="empty-state">Carregando notificações...</p>
      ) : notifications.length === 0 ? (
        <p className="empty-state">Sem alertas no momento.</p>
      ) : (
        <div className="notification-page-list">
          {notifications.map((item) => (
            <article key={item.id} className={`notification-page-item ${item.is_read ? 'read' : 'unread'}`}>
              <div className="notif-main-content">
                <h3>{item.title}</h3>
                <p>{item.message}</p>
                <time>{new Date(item.created_at).toLocaleString('pt-BR')}</time>
              </div>
              <div className="notif-side-badge">
                {priorityBadge(item.priority)}
                {!item.is_read && <span className="new-label">Novo</span>}
                {item.is_read && (
                  <button className="notification-remove" type="button" onClick={() => deleteNotification(item.id)} aria-label="Remover notificação">
                    ×
                  </button>
                )}
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
