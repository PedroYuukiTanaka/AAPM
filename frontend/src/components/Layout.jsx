import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import { getAuthUser, logout } from '../services/authService';
import './Layout.css';

export default function Layout() {
  const user = getAuthUser();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="layout-shell">
      <aside className="sidebar">
        <div className="brand">
          <h1>AAPM</h1>
          <small>SENAI Matarazzo</small>
        </div>

        <nav>
          <NavLink to="/" end>
            Dashboard
          </NavLink>
          <NavLink to="/products">Estoque</NavLink>
          <NavLink to="/armarios">Armários</NavLink>
          <NavLink to="/sizes">Configurações</NavLink>
          <NavLink to="/notifications">Notificações</NavLink>
          <NavLink to="/audit">Auditoria</NavLink>
        </nav>

        <div className="sidebar-footer">
          <div>
            <span>{user?.full_name}</span>
            <small>{user?.role?.name}</small>
          </div>
          <button type="button" onClick={handleLogout}>
            Sair
          </button>
        </div>
      </aside>

      <main className="content-area">
        <Outlet />
      </main>
    </div>
  );
}
