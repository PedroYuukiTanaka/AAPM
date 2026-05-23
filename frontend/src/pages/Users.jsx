import { useEffect, useState } from 'react';
import api from '../services/api';
import './Users.css';

export default function Users() {
  const [users, setUsers] = useState([]);
  const [roles, setRoles] = useState([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [editingUser, setEditingUser] = useState(null);
  const [form, setForm] = useState({
    email: '',
    full_name: '',
    phone: '',
    role_id: '',
    password: '',
    is_active: true,
  });

  async function fetchData() {
    try {
      setLoading(true);
      const [usersRes, rolesRes] = await Promise.all([api.get('/users/'), api.get('/users/roles')]);
      setUsers(usersRes.data);
      setRoles(rolesRes.data);
      if (!form.role_id && rolesRes.data.length > 0) {
        setForm((current) => ({ ...current, role_id: rolesRes.data.find((role) => role.name === 'USER')?.id || rolesRes.data[0].id }));
      }
    } catch {
      setError('Não foi possível carregar os usuários.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchData();
  }, []);

  function updateForm(field, value) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  function openCreate() {
    setEditingUser(null);
    setForm({
      email: '',
      full_name: '',
      phone: '',
      role_id: roles.find((role) => role.name === 'USER')?.id || roles[0]?.id || '',
      password: '',
      is_active: true,
    });
    setIsDrawerOpen(true);
  }

  function openEdit(user) {
    setEditingUser(user);
    setForm({
      email: user.email,
      full_name: user.full_name,
      phone: user.phone || '',
      role_id: user.role_id,
      password: '',
      is_active: user.is_active,
    });
    setIsDrawerOpen(true);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');

    try {
      if (editingUser) {
        await api.put(`/users/${editingUser.id}`, {
          email: form.email,
          full_name: form.full_name,
          phone: form.phone,
          role_id: form.role_id,
          is_active: form.is_active,
        });
        if (form.password) {
          await api.put(`/users/${editingUser.id}/password`, { password: form.password });
        }
      } else {
        await api.post('/users/', {
          email: form.email,
          full_name: form.full_name,
          phone: form.phone,
          role_id: form.role_id,
          password: form.password,
        });
      }
      setIsDrawerOpen(false);
      fetchData();
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao salvar usuário.');
    }
  }

  async function deactivateUser(user) {
    if (!window.confirm(`Desativar ${user.full_name}?`)) return;
    try {
      await api.delete(`/users/${user.id}`);
      fetchData();
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao desativar usuário.');
    }
  }

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <h1>Usuários</h1>
          <p>Controle de acesso por roles: ADMIN, MANAGER e USER.</p>
        </div>
        <button className="btn-primary" type="button" onClick={openCreate}>
          Cadastrar usuário
        </button>
      </header>

      {error && <div className="form-error page-error">{error}</div>}

      {loading ? (
        <p className="empty-state">Carregando usuários...</p>
      ) : (
        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Nome</th>
                <th>E-mail</th>
                <th>Telefone</th>
                <th>Role</th>
                <th>Status</th>
                <th className="align-right">Ações</th>
              </tr>
            </thead>
            <tbody>
              {users.map((item) => (
                <tr key={item.id}>
                  <td className="strong-cell">{item.full_name}</td>
                  <td>{item.email}</td>
                  <td>{item.phone || '-'}</td>
                  <td><span className="badge normal">{item.role?.name || '-'}</span></td>
                  <td><span className={`badge ${item.is_active ? 'normal' : 'urgent'}`}>{item.is_active ? 'Ativo' : 'Inativo'}</span></td>
                  <td className="align-right">
                    <div className="table-actions">
                      <button className="icon-action-btn edit" type="button" onClick={() => openEdit(item)}>
                        Editar
                      </button>
                      {item.is_active && (
                        <button className="icon-action-btn delete" type="button" onClick={() => deactivateUser(item)}>
                          Desativar
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <button
        className={`panel-overlay ${isDrawerOpen ? 'open' : ''}`}
        type="button"
        aria-label="Fechar cadastro de usuário"
        onClick={() => setIsDrawerOpen(false)}
      />
      <aside className={`drawer ${isDrawerOpen ? 'open' : ''}`}>
        <div className="drawer-header">
          <h2>{editingUser ? 'Editar usuário' : 'Cadastrar usuário'}</h2>
          <button className="icon-close" type="button" onClick={() => setIsDrawerOpen(false)} aria-label="Fechar">
            ×
          </button>
        </div>

        <form className="drawer-form" onSubmit={handleSubmit}>
          <div className="drawer-body">
            <div className="form-group">
              <label>Nome completo</label>
              <input className="form-control" value={form.full_name} onChange={(event) => updateForm('full_name', event.target.value)} required />
            </div>
            <div className="form-group">
              <label>E-mail</label>
              <input className="form-control" type="email" value={form.email} onChange={(event) => updateForm('email', event.target.value)} required />
            </div>
            <div className="form-group">
              <label>Telefone</label>
              <input className="form-control" value={form.phone} onChange={(event) => updateForm('phone', event.target.value)} />
            </div>
            <div className="form-group">
              <label>Role</label>
              <select className="form-control" value={form.role_id} onChange={(event) => updateForm('role_id', event.target.value)} required>
                {roles.map((role) => (
                  <option key={role.id} value={role.id}>{role.name}</option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label>{editingUser ? 'Nova senha' : 'Senha inicial'}</label>
              <input
                className="form-control"
                type="password"
                value={form.password}
                onChange={(event) => updateForm('password', event.target.value)}
                required={!editingUser}
                minLength="6"
              />
            </div>
            {editingUser && (
              <label className="toggle-row">
                <input type="checkbox" checked={form.is_active} onChange={(event) => updateForm('is_active', event.target.checked)} />
                Usuário ativo
              </label>
            )}
          </div>
          <div className="drawer-footer">
            <button className="btn-secondary" type="button" onClick={() => setIsDrawerOpen(false)}>Cancelar</button>
            <button className="btn-primary" type="submit">Salvar</button>
          </div>
        </form>
      </aside>
    </div>
  );
}
