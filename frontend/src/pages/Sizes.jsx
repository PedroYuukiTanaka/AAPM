import { useEffect, useState } from 'react';
import api from '../services/api';
import { getAuthUser } from '../services/authService';
import './Sizes.css';

export default function Sizes() {
  const user = getAuthUser();
  const canManage = user?.role?.name === 'ADMIN' || user?.role?.name === 'MANAGER';

  const [sizes, setSizes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [name, setName] = useState('');
  const [sizeType, setSizeType] = useState('ROUPAS');
  const [editingSize, setEditingSize] = useState(null);
  const [theme, setTheme] = useState(() => localStorage.getItem('aapm_theme') || 'dark');
  const [armarioConfig, setArmarioConfig] = useState({ total: 0, available: 0, occupied: 0 });
  const [armarioTarget, setArmarioTarget] = useState(0);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem('aapm_theme', theme);
  }, [theme]);

  async function fetchSettings() {
    try {
      setLoading(true);
      const [sizesResponse, armariosResponse] = await Promise.all([
        api.get('/sizes/'),
        api.get('/armarios/config/count'),
      ]);
      setSizes(sizesResponse.data);
      setArmarioConfig(armariosResponse.data);
      setArmarioTarget(armariosResponse.data.total);
    } catch {
      setError('Não foi possível carregar as configurações.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchSettings();
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');

    if (!canManage) {
      setError('Apenas administradores e managers podem gerenciar tamanhos.');
      return;
    }

    const payload = { name, size_type: sizeType };

    try {
      if (editingSize) {
        await api.put(`/sizes/${editingSize.id}`, payload);
      } else {
        await api.post('/sizes/', payload);
      }
      setName('');
      setSizeType('ROUPAS');
      setEditingSize(null);
      fetchSettings();
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao salvar tamanho.');
    }
  }

  function handleEdit(item) {
    setEditingSize(item);
    setName(item.name);
    setSizeType(item.size_type);
  }

  async function handleDelete(id) {
    if (!window.confirm('Deseja excluir este tamanho?')) return;
    try {
      await api.delete(`/sizes/${id}`);
      if (editingSize?.id === id) {
        setEditingSize(null);
        setName('');
      }
      fetchSettings();
    } catch {
      setError('Erro ao excluir tamanho.');
    }
  }

  async function handleArmarioCountSubmit(event) {
    event.preventDefault();
    setError('');
    try {
      const response = await api.put('/armarios/config/count', { total: Number(armarioTarget) || 1 });
      setArmarioConfig(response.data);
      setArmarioTarget(response.data.total);
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao atualizar quantidade de armários.');
    }
  }

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <h1>Configurações</h1>
          <p>Gerencie aparência, tamanhos dinâmicos e a quantidade física de armários.</p>
        </div>
      </header>

      {error && <div className="form-error page-error">{error}</div>}

      <div className="sizes-dashboard-grid">
        <div className="settings-left-column">
          <section className="sizes-form-container">
            <h2>Aparência</h2>
            <label className="settings-toggle-row">
              <input
                type="checkbox"
                checked={theme === 'dark'}
                onChange={(event) => setTheme(event.target.checked ? 'dark' : 'light')}
              />
              <span>
                <strong>Modo escuro</strong>
                <small>{theme === 'dark' ? 'Ativado' : 'Desativado'}</small>
              </span>
            </label>
          </section>

          <section className="sizes-form-container">
            <h2>Quantidade de armários</h2>
            <form onSubmit={handleArmarioCountSubmit}>
              <div className="locker-count-summary">
                <span>Total: <strong>{armarioConfig.total}</strong></span>
                <span>Livres: <strong>{armarioConfig.available}</strong></span>
                <span>Em uso: <strong>{armarioConfig.occupied}</strong></span>
              </div>
              <div className="form-group">
                <label>Quantidade física</label>
                <input
                  className="form-control"
                  type="number"
                  min="1"
                  max="500"
                  value={armarioTarget}
                  onChange={(event) => setArmarioTarget(event.target.value)}
                  required
                />
              </div>
              <button className="btn-primary full-width" type="submit">
                Salvar quantidade
              </button>
            </form>
          </section>

          <section className="sizes-form-container">
            <h2>{editingSize ? 'Editar tamanho' : 'Cadastrar tamanho'}</h2>
            {canManage ? (
              <form onSubmit={handleSubmit}>
                <div className="form-group">
                  <label>Nome do tamanho</label>
                  <input
                    className="form-control"
                    value={name}
                    onChange={(event) => setName(event.target.value)}
                    placeholder="Ex.: PP, M, Médio, Personalizado"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Categoria</label>
                  <select className="form-control" value={sizeType} onChange={(event) => setSizeType(event.target.value)}>
                    <option value="ROUPAS">Roupas</option>
                    <option value="APIS">APIs</option>
                  </select>
                </div>

                <div className="size-form-actions">
                  {editingSize && (
                    <button
                      className="btn-secondary"
                      type="button"
                      onClick={() => {
                        setEditingSize(null);
                        setName('');
                        setSizeType('ROUPAS');
                      }}
                    >
                      Cancelar
                    </button>
                  )}
                  <button className="btn-primary" type="submit">
                    {editingSize ? 'Atualizar' : 'Cadastrar'}
                  </button>
                </div>
              </form>
            ) : (
              <p className="helper-text">Apenas administradores e managers podem modificar os tamanhos.</p>
            )}
          </section>
        </div>

        <section>
          {loading ? (
            <p className="empty-state">Buscando tamanhos...</p>
          ) : sizes.length === 0 ? (
            <p className="empty-state">Nenhum tamanho cadastrado.</p>
          ) : (
            <div className="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>Nome</th>
                    <th>Categoria</th>
                    {canManage && <th className="align-right">Ações</th>}
                  </tr>
                </thead>
                <tbody>
                  {sizes.map((item) => (
                    <tr key={item.id}>
                      <td className="strong-cell">{item.name}</td>
                      <td>
                        <span className={`badge ${item.size_type === 'ROUPAS' ? 'normal' : 'warning'}`}>
                          {item.size_type === 'ROUPAS' ? 'Roupas' : 'APIs'}
                        </span>
                      </td>
                      {canManage && (
                        <td className="align-right">
                          <div className="table-actions">
                            <button className="icon-action-btn edit" type="button" onClick={() => handleEdit(item)}>
                              Editar
                            </button>
                            <button className="icon-action-btn delete" type="button" onClick={() => handleDelete(item.id)}>
                              Excluir
                            </button>
                          </div>
                        </td>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
