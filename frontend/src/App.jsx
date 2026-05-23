import { useEffect, useMemo, useState } from 'react';
import { BrowserRouter, Link, Navigate, Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import api from './services/api';
import { getAuthUser, logout } from './services/authService';

import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Products from './pages/Products';
import Armarios from './pages/Armarios';
import Sizes from './pages/Sizes';
import Audit from './pages/Audit';
import NotificationsPage from './pages/Notifications';
import Users from './pages/Users';

import './App.css';

function MainLayout({ children, user, onLogout }) {
  const location = useLocation();
  const navigate = useNavigate();
  const [notifications, setNotifications] = useState([]);
  const [isNotifOpen, setIsNotifOpen] = useState(false);

  const isAdminArea = user?.role?.name === 'ADMIN' || user?.role?.name === 'MANAGER';

  const navItems = useMemo(() => {
    const baseItems = [
      { to: '/dashboard', label: 'Dashboard' },
      { to: '/estoque', label: 'Estoque' },
      { to: '/armarios', label: 'Armários' },
      { to: '/notificacoes', label: 'Notificações' },
    ];

    if (!isAdminArea) return baseItems;

    return [
      { to: '/estoque', label: 'Estoque' },
      { to: '/armarios', label: 'Armários' },
      { to: '/usuarios', label: 'Usuários' },
      { to: '/dashboard', label: 'Dashboard' },
      { to: '/configuracoes', label: 'Configurações' },
      { to: '/logs', label: 'Logs' },
    ];
  }, [isAdminArea]);

  async function fetchNotifications() {
    if (!user) return;
    try {
      const res = await api.get('/notifications/');
      setNotifications(res.data);
    } catch {
      setNotifications([]);
    }
  }

  useEffect(() => {
    fetchNotifications();
    const interval = setInterval(fetchNotifications, 15000);
    return () => clearInterval(interval);
  }, [user?.id]);

  const unreadCount = notifications.filter((item) => !item.is_read).length;

  async function handleMarkAllRead() {
    await api.put('/notifications/read-all');
    setNotifications((items) => items.map((item) => ({ ...item, is_read: true })));
  }

  async function handleDeleteNotification(notificationId) {
    await api.delete(`/notifications/${notificationId}`);
    setNotifications((items) => items.filter((item) => item.id !== notificationId));
  }

  function handleLogoutClick() {
    onLogout();
    navigate('/login');
  }

  return (
    <div className="app-shell">
      <header className="app-topbar">
        <Link className="brand-mark" to="/dashboard">
          <span className="brand-symbol">A</span>
          <span>
            <strong>AAPM</strong>
            <small>SENAI Francisco Matarazzo</small>
          </span>
        </Link>

        <nav className="top-nav">
          {navItems.map((item) => (
            <Link
              key={item.to}
              to={item.to}
              className={location.pathname === item.to || (location.pathname === '/' && item.to === '/dashboard') ? 'active' : ''}
            >
              {item.label}
            </Link>
          ))}
        </nav>

        <div className="topbar-actions">
          <button className="icon-button notification-button" type="button" onClick={() => setIsNotifOpen(true)} title="Notificações">
            <svg className="notification-symbol" viewBox="0 0 24 24" aria-hidden="true">
              <path d="M12 2.5c-3 0-5.2 2.2-5.2 5.4v2.8c0 .8-.3 1.6-.8 2.2l-1.1 1.4c-.9 1.1-.1 2.8 1.3 2.8h11.6c1.4 0 2.2-1.7 1.3-2.8L18 12.9c-.5-.6-.8-1.4-.8-2.2V7.9c0-3.2-2.2-5.4-5.2-5.4Z" />
              <path d="M9.7 18.2a2.5 2.5 0 0 0 4.6 0" />
            </svg>
            {unreadCount > 0 && <span className="notification-badge">{unreadCount}</span>}
          </button>
          <div className="user-chip">
            <span>{user?.full_name || 'Usuário'}</span>
            <small>{user?.role?.name || 'USER'}</small>
          </div>
          <button className="plain-button" type="button" onClick={handleLogoutClick}>
            Sair
          </button>
        </div>
      </header>

      <main className="app-main">{children}</main>

      <button
        className={`panel-overlay ${isNotifOpen ? 'open' : ''}`}
        type="button"
        aria-label="Fechar notificações"
        onClick={() => setIsNotifOpen(false)}
      />
      <aside className={`notifications-panel ${isNotifOpen ? 'open' : ''}`}>
        <div className="panel-header">
          <h3>Notificações</h3>
          <div className="panel-actions">
            <button className="btn-secondary compact" type="button" onClick={handleMarkAllRead}>
              Ler todas
            </button>
            <button className="icon-close" type="button" onClick={() => setIsNotifOpen(false)} aria-label="Fechar">
              ×
            </button>
          </div>
        </div>

        <div className="panel-content">
          {notifications.length === 0 ? (
            <p className="empty-state">Nenhuma notificação encontrada.</p>
          ) : (
            notifications.map((notif) => (
              <article key={notif.id} className={`panel-notification-item ${!notif.is_read ? 'unread' : ''}`}>
                <div className="panel-notification-header">
                  <span className="panel-notification-title">{notif.title}</span>
                  <div className="notification-actions">
                    <span className={`badge ${notif.priority === 'URGENTE' ? 'urgent' : notif.priority === 'ALTA' ? 'critical' : 'normal'}`}>
                      {notif.priority}
                    </span>
                    {notif.is_read && (
                      <button
                        className="notification-remove"
                        type="button"
                        title="Remover notificação lida"
                        onClick={() => handleDeleteNotification(notif.id)}
                      >
                        ×
                      </button>
                    )}
                  </div>
                </div>
                <p className="panel-notification-msg">{notif.message}</p>
                <time className="panel-notification-time">
                  {new Date(notif.created_at).toLocaleString('pt-BR')}
                </time>
              </article>
            ))
          )}
        </div>
      </aside>
    </div>
  );
}

function PrivateRoute({ children }) {
  const user = getAuthUser();
  return user ? children : <Navigate to="/login" replace />;
}

export default function App() {
  const [user, setUser] = useState(getAuthUser());

  useEffect(() => {
    const savedTheme = localStorage.getItem('aapm_theme') || 'dark';
    document.documentElement.dataset.theme = savedTheme;
  }, []);

  function handleLogin() {
    setUser(getAuthUser());
  }

  function handleLogout() {
    logout();
    setUser(null);
  }

  const protectedPage = (page) => (
    <PrivateRoute>
      <MainLayout user={user} onLogout={handleLogout}>
        {page}
      </MainLayout>
    </PrivateRoute>
  );

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login onLogin={handleLogin} />} />
        <Route path="/" element={protectedPage(<Dashboard />)} />
        <Route path="/dashboard" element={protectedPage(<Dashboard />)} />
        <Route path="/estoque" element={protectedPage(<Products />)} />
        <Route path="/armarios" element={protectedPage(<Armarios />)} />
        <Route path="/usuarios" element={protectedPage(<Users />)} />
        <Route path="/configuracoes" element={protectedPage(<Sizes />)} />
        <Route path="/logs" element={protectedPage(<Audit />)} />
        <Route path="/notificacoes" element={protectedPage(<NotificationsPage />)} />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
