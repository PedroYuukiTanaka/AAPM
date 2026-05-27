import { useEffect, useMemo, useState } from 'react';
import api from '../services/api';
import { getAuthUser } from '../services/authService';
import './Sizes.css';

export default function Sizes() {
  const user = getAuthUser();
  const canManage = user?.role?.name === 'ADMIN' || user?.role?.name === 'MANAGER';

  const [sizes, setSizes] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [name, setName] = useState('');
  const [sizeType, setSizeType] = useState('ROUPAS');
  const [editingSize, setEditingSize] = useState(null);
  const [categoryName, setCategoryName] = useState('');
  const [categoryUsesSizes, setCategoryUsesSizes] = useState(false);
  const [editingCategory, setEditingCategory] = useState(null);
  const [theme, setTheme] = useState(() => localStorage.getItem('aapm_theme') || 'dark');
  const [armarioConfig, setArmarioConfig] = useState({ total: 0, available: 0, occupied: 0 });
  const [armarioTarget, setArmarioTarget] = useState(0);

  const sizeCategories = useMemo(() => categories.filter((category) => category.uses_sizes), [categories]);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem('aapm_theme', theme);
  }, [theme]);

  useEffect(() => {
    if (sizeCategories.length === 0) return;
    if (!sizeCategories.some((category) => category.code === sizeType)) {
      setSizeType(sizeCategories[0].code);
    }
  }, [sizeCategories, sizeType]);

  async function fetchSettings() {
    try {
      setLoading(true);
      const [sizesResponse, armariosResponse, categoriesResponse] = await Promise.all([
        api.get('/sizes/'),
        api.get('/armarios/config/count'),
        api.get('/product-categories/'),
      ]);
      setSizes(sizesResponse.data);
      setArmarioConfig(armariosResponse.data);
      setArmarioTarget(armariosResponse.data.total);
      setCategories(categoriesResponse.data);
    } catch {
      setError('Não foi possível carregar as configurações.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchSettings();
  }, []);

  async function handleSizeSubmit(event) {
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
      setSizeType(sizeCategories[0]?.code || 'ROUPAS');
      setEditingSize(null);
      fetchSettings();
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao salvar tamanho.');
    }
  }

  async function handleCategorySubmit(event) {
    event.preventDefault();
    setError('');

    if (!canManage) {
      setError('Apenas administradores e managers podem gerenciar categorias.');
      return;
    }

    const payload = { name: categoryName, uses_sizes: categoryUsesSizes };

    try {
      if (editingCategory) {
        await api.put(`/product-categories/${editingCategory.id}`, payload);
      } else {
        await api.post('/product-categories/', payload);
      }
      resetCategoryForm();
      fetchSettings();
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao salvar categoria.');
    }
  }

  function handleEditSize(item) {
    setEditingSize(item);
    setName(item.name);
    setSizeType(item.size_type);
  }

  function handleEditCategory(item) {
    setEditingCategory(item);
    setCategoryName(item.name);
    setCategoryUsesSizes(Boolean(item.uses_sizes));
  }

  function resetCategoryForm() {
    setEditingCategory(null);
    setCategoryName('');
    setCategoryUsesSizes(false);
  }

  async function handleDeleteSize(id) {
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

  async function handleDeleteCategory(category) {
    if (!window.confirm(`Deseja excluir a categoria ${category.name}?`)) return;
    try {
      await api.delete(`/product-categories/${category.id}`);
      if (editingCategory?.id === category.id) {
        resetCategoryForm();
      }
      fetchSettings();
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao excluir categoria.');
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

  function categoryLabel(code) {
    return categories.find((category) => category.code === code)?.name || code;
  }

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <h1>Configurações</h1>
          <p>Gerencie aparência, categorias de produto, tamanhos dinâmicos e a quantidade física de armários.</p>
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
            <h2>{editingCategory ? 'Editar categoria' : 'Cadastrar categoria'}</h2>
            {canManage ? (
              <form onSubmit={handleCategorySubmit}>
                <div className="form-group">
                  <label>Nome da categoria</label>
                  <input
                    className="form-control"
                    value={categoryName}
                    onChange={(event) => setCategoryName(event.target.value)}
                    placeholder="Ex.: Papelaria, Uniformes, EPIs"
                    required
                  />
                </div>

                <label className="settings-toggle-row category-toggle-row">
                  <input
                    type="checkbox"
                    checked={categoryUsesSizes}
                    onChange={(event) => setCategoryUsesSizes(event.target.checked)}
                  />
                  <span>
                    <strong>Usa tamanhos</strong>
                    <small>Ative para categorias que precisam de grade por tamanho.</small>
                  </span>
                </label>

                <div className="size-form-actions">
                  {editingCategory && (
                    <button className="btn-secondary" type="button" onClick={resetCategoryForm}>
                      Cancelar
                    </button>
                  )}
                  <button className="btn-primary" type="submit">
                    {editingCategory ? 'Atualizar' : 'Cadastrar'}
                  </button>
                </div>
              </form>
            ) : (
              <p className="helper-text">Apenas administradores e managers podem modificar categorias.</p>
            )}
          </section>

          <section className="sizes-form-container">
            <h2>{editingSize ? 'Editar tamanho' : 'Cadastrar tamanho'}</h2>
            {canManage ? (
              <form onSubmit={handleSizeSubmit}>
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
                  <select
                    className="form-control"
                    value={sizeType}
                    onChange={(event) => setSizeType(event.target.value)}
                    disabled={sizeCategories.length === 0}
                  >
                    {sizeCategories.map((category) => (
                      <option key={category.id} value={category.code}>
                        {category.name}
                      </option>
                    ))}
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
                        setSizeType(sizeCategories[0]?.code || 'ROUPAS');
                      }}
                    >
                      Cancelar
                    </button>
                  )}
                  <button className="btn-primary" type="submit" disabled={sizeCategories.length === 0}>
                    {editingSize ? 'Atualizar' : 'Cadastrar'}
                  </button>
                </div>
              </form>
            ) : (
              <p className="helper-text">Apenas administradores e managers podem modificar os tamanhos.</p>
            )}
          </section>
        </div>

        <div className="settings-section-stack">
          <section>
            <div className="panel-title-row">
              <div>
                <h2>Categorias de produtos</h2>
                <p>Controlam os filtros e o campo Tipo no estoque.</p>
              </div>
            </div>
            {loading ? (
              <p className="empty-state">Buscando categorias...</p>
            ) : categories.length === 0 ? (
              <p className="empty-state">Nenhuma categoria cadastrada.</p>
            ) : (
              <div className="table-wrapper">
                <table>
                  <thead>
                    <tr>
                      <th>Nome</th>
                      <th>Código</th>
                      <th>Tamanhos</th>
                      {canManage && <th className="align-right">Ações</th>}
                    </tr>
                  </thead>
                  <tbody>
                    {categories.map((item) => (
                      <tr key={item.id}>
                        <td className="strong-cell">{item.name}</td>
                        <td>{item.code}</td>
                        <td>
                          <span className={`badge ${item.uses_sizes ? 'normal' : 'warning'}`}>
                            {item.uses_sizes ? 'Usa tamanhos' : 'Sem tamanhos'}
                          </span>
                        </td>
                        {canManage && (
                          <td className="align-right">
                            <div className="table-actions">
                              <button className="icon-action-btn edit" type="button" onClick={() => handleEditCategory(item)}>
                                Editar
                              </button>
                              <button
                                className="icon-action-btn delete"
                                type="button"
                                onClick={() => handleDeleteCategory(item)}
                                disabled={item.is_default}
                                title={item.is_default ? 'Categorias padrão não podem ser removidas' : 'Excluir categoria'}
                              >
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

          <section>
            <div className="panel-title-row">
              <div>
                <h2>Tamanhos</h2>
                <p>Disponíveis para categorias marcadas como “usa tamanhos”.</p>
              </div>
            </div>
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
                          <span className="badge normal">
                            {categoryLabel(item.size_type)}
                          </span>
                        </td>
                        {canManage && (
                          <td className="align-right">
                            <div className="table-actions">
                              <button className="icon-action-btn edit" type="button" onClick={() => handleEditSize(item)}>
                                Editar
                              </button>
                              <button className="icon-action-btn delete" type="button" onClick={() => handleDeleteSize(item.id)}>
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
    </div>
  );
}
