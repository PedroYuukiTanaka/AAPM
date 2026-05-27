import { useEffect, useMemo, useState } from 'react';
import api from '../services/api';
import { getAuthUser } from '../services/authService';
import './Products.css';

const DEFAULT_PRODUCT_TYPES = [
  { value: 'ROUPAS', label: 'Roupas', uses_sizes: true },
  { value: 'APIS', label: 'APIs', uses_sizes: true },
  { value: 'UTILITARIOS', label: 'Utilitários', uses_sizes: false },
];

const STOCK_STATUS = [
  { value: 'ALL', label: 'Todos' },
  { value: 'NORMAL', label: 'Normal' },
  { value: 'ATENCAO', label: 'Atenção' },
  { value: 'CRITICO', label: 'Crítico' },
  { value: 'URGENTE', label: 'Urgente' },
];

export default function Products() {
  const user = getAuthUser();
  const canManage = user?.role?.name === 'ADMIN' || user?.role?.name === 'MANAGER';

  const [products, setProducts] = useState([]);
  const [sizes, setSizes] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState('ALL');
  const [advancedFilters, setAdvancedFilters] = useState({
    name: '',
    minValue: '',
    maxValue: '',
    status: 'ALL',
    minCurrent: '',
    maxCurrent: '',
    minMinimum: '',
    maxMinimum: '',
    size: '',
  });
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isSellDrawerOpen, setIsSellDrawerOpen] = useState(false);
  const [editingProduct, setEditingProduct] = useState(null);
  const [sellingProduct, setSellingProduct] = useState(null);
  const [saleForm, setSaleForm] = useState({ quantity: '', size_id: '' });
  const [form, setForm] = useState({
    name: '',
    description: '',
    type: 'UTILITARIOS',
    current_quantity: 0,
    minimum_quantity: 0,
    sale_price: 0,
    purchase_price: 0,
  });
  const [selectedSizes, setSelectedSizes] = useState({});

  const productTypes = useMemo(
    () => (categories.length > 0
      ? categories.map((category) => ({
          value: category.code,
          label: category.name,
          uses_sizes: category.uses_sizes,
        }))
      : DEFAULT_PRODUCT_TYPES),
    [categories],
  );

  const getDefaultProductType = () => (
    productTypes.find((item) => item.value === 'UTILITARIOS')?.value
    || productTypes[0]?.value
    || 'UTILITARIOS'
  );

  const categoryUsesSizes = (type) => (
    productTypes.find((item) => item.value === type)?.uses_sizes
    ?? DEFAULT_PRODUCT_TYPES.some((item) => item.value === type && item.uses_sizes)
  );

  const needsSizes = categoryUsesSizes(form.type);
  const sellingNeedsSize = sellingProduct ? categoryUsesSizes(sellingProduct.type) : false;
  const filteredSizes = useMemo(() => sizes.filter((size) => size.size_type === form.type), [sizes, form.type]);
  const availableSaleSizes = useMemo(
    () => (sellingProduct?.product_sizes || []).filter((item) => Number(item.quantity_by_size) > 0),
    [sellingProduct],
  );

  const visibleProducts = useMemo(() => {
    const numberOrNull = (value) => (value === '' || value === null || value === undefined ? null : Number(value));
    const minValue = numberOrNull(advancedFilters.minValue);
    const maxValue = numberOrNull(advancedFilters.maxValue);
    const minCurrent = numberOrNull(advancedFilters.minCurrent);
    const maxCurrent = numberOrNull(advancedFilters.maxCurrent);
    const minMinimum = numberOrNull(advancedFilters.minMinimum);
    const maxMinimum = numberOrNull(advancedFilters.maxMinimum);
    const nameTerm = advancedFilters.name.trim().toLowerCase();
    const sizeTerm = advancedFilters.size.trim().toLowerCase();

    return products.filter((product) => {
      const salePrice = Number(product.sale_price) || 0;
      const currentQuantity = Number(product.current_quantity) || 0;
      const minimumQuantity = Number(product.minimum_quantity) || 0;
      const productName = String(product.name || '').toLowerCase();
      const sizeSummary = String(product.size_summary || '').toLowerCase();

      if (nameTerm && !productName.includes(nameTerm)) return false;
      if (minValue !== null && salePrice < minValue) return false;
      if (maxValue !== null && salePrice > maxValue) return false;
      if (advancedFilters.status !== 'ALL' && product.stock_level !== advancedFilters.status) return false;
      if (minCurrent !== null && currentQuantity < minCurrent) return false;
      if (maxCurrent !== null && currentQuantity > maxCurrent) return false;
      if (minMinimum !== null && minimumQuantity < minMinimum) return false;
      if (maxMinimum !== null && minimumQuantity > maxMinimum) return false;
      if (sizeTerm && !sizeSummary.includes(sizeTerm)) return false;
      return true;
    });
  }, [advancedFilters, products]);

  async function fetchProducts() {
    try {
      setLoading(true);
      const url = filter === 'ALL' ? '/products/?limit=500' : `/products/?limit=500&type_filter=${filter}`;
      const response = await api.get(url);
      setProducts(response.data);
    } catch {
      setError('Não foi possível carregar os produtos.');
    } finally {
      setLoading(false);
    }
  }

  async function fetchSizes() {
    const response = await api.get('/sizes/');
    setSizes(response.data);
  }

  async function fetchCategories() {
    const response = await api.get('/product-categories/');
    setCategories(response.data);
  }

  useEffect(() => {
    fetchProducts();
  }, [filter]);

  useEffect(() => {
    fetchSizes().catch(() => setSizes([]));
    fetchCategories().catch(() => setCategories([]));
  }, []);

  useEffect(() => {
    if (!needsSizes) return;
    const total = Object.values(selectedSizes).reduce((sum, quantity) => sum + (Number(quantity) || 0), 0);
    setForm((current) => ({ ...current, current_quantity: total }));
  }, [needsSizes, selectedSizes]);

  function updateForm(field, value) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  function updateAdvancedFilter(field, value) {
    setAdvancedFilters((current) => ({ ...current, [field]: value }));
  }

  function clearAdvancedFilters() {
    setAdvancedFilters({
      name: '',
      minValue: '',
      maxValue: '',
      status: 'ALL',
      minCurrent: '',
      maxCurrent: '',
      minMinimum: '',
      maxMinimum: '',
      size: '',
    });
  }

  function openCreateDrawer() {
    setIsSellDrawerOpen(false);
    setSellingProduct(null);
    setEditingProduct(null);
    setSelectedSizes({});
    setForm({
      name: '',
      description: '',
      type: getDefaultProductType(),
      current_quantity: 0,
      minimum_quantity: 0,
      sale_price: 0,
      purchase_price: 0,
    });
    setIsDrawerOpen(true);
  }

  async function openEditDrawer(product) {
    try {
      setError('');
      setIsSellDrawerOpen(false);
      setSellingProduct(null);
      const response = await api.get(`/products/${product.id}`);
      const fullProduct = response.data;
      setEditingProduct(fullProduct);
      setForm({
        name: fullProduct.name,
        description: fullProduct.description || '',
        type: fullProduct.type,
        current_quantity: fullProduct.current_quantity,
        minimum_quantity: fullProduct.minimum_quantity,
        sale_price: Number(fullProduct.sale_price),
        purchase_price: Number(fullProduct.purchase_price),
      });

      const mappedSizes = {};
      fullProduct.product_sizes?.forEach((item) => {
        mappedSizes[item.size_id] = item.quantity_by_size;
      });
      setSelectedSizes(mappedSizes);
      setIsDrawerOpen(true);
    } catch {
      setError('Erro ao carregar detalhes do produto.');
    }
  }

  async function openSellDrawer(product) {
    try {
      setError('');
      setIsDrawerOpen(false);
      setEditingProduct(null);
      setSelectedSizes({});
      const response = await api.get(`/products/${product.id}`);
      const fullProduct = response.data;
      const firstAvailableSize = fullProduct.product_sizes?.find((item) => Number(item.quantity_by_size) > 0);
      setSellingProduct(fullProduct);
      setSaleForm({ quantity: '', size_id: firstAvailableSize?.size_id || '' });
      setIsSellDrawerOpen(true);
    } catch {
      setError('Erro ao carregar dados de venda do produto.');
    }
  }

  async function handleDelete(id) {
    if (!window.confirm('Deseja excluir este produto?')) return;
    try {
      await api.delete(`/products/${id}`);
      fetchProducts();
    } catch {
      setError('Erro ao excluir produto.');
    }
  }

  function handleSizeChange(sizeId, value) {
    setSelectedSizes((current) => ({
      ...current,
      [sizeId]: Math.max(0, Number(value) || 0),
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');

    const productSizes = needsSizes
      ? Object.entries(selectedSizes)
          .filter(([, quantity]) => Number(quantity) > 0)
          .map(([sizeId, quantity]) => ({
            size_id: sizeId,
            quantity_by_size: Number(quantity),
          }))
      : null;

    const payload = {
      ...form,
      current_quantity: Number(form.current_quantity) || 0,
      minimum_quantity: Number(form.minimum_quantity) || 0,
      sale_price: Number(form.sale_price) || 0,
      purchase_price: Number(form.purchase_price) || 0,
      product_sizes: productSizes,
    };

    try {
      if (editingProduct) {
        await api.put(`/products/${editingProduct.id}`, payload);
      } else {
        await api.post('/products/', payload);
      }
      setIsDrawerOpen(false);
      setEditingProduct(null);
      fetchProducts();
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao salvar produto.');
    }
  }

  async function handleSellSubmit(event) {
    event.preventDefault();
    setError('');

    const payload = {
      quantity: Number(saleForm.quantity),
      size_id: sellingNeedsSize ? saleForm.size_id : null,
    };

    try {
      await api.post(`/products/${sellingProduct.id}/sell`, payload);
      setIsSellDrawerOpen(false);
      setSellingProduct(null);
      setSaleForm({ quantity: '', size_id: '' });
      fetchProducts();
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao registrar venda.');
    }
  }

  function getStockLevelBadge(level) {
    const labels = {
      NORMAL: ['normal', 'Normal'],
      ATENCAO: ['warning', 'Atenção'],
      CRITICO: ['critical', 'Crítico'],
      URGENTE: ['urgent', 'Urgente'],
    };
    const [className, label] = labels[level] || labels.NORMAL;
    return (
      <span className={`badge ${className}`}>
        <span className="badge-dot" />
        {label}
      </span>
    );
  }

  function rowClass(level) {
    return level === 'NORMAL' ? '' : `highlight-row ${level.toLowerCase()}`;
  }

  function formatCurrency(value) {
    return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(Number(value) || 0);
  }

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <h1>Estoque AAPM</h1>
          <p>Cadastro de itens, níveis de estoque, tamanhos dinâmicos, vendas e alertas automáticos.</p>
        </div>
        {canManage && (
          <button className="btn-primary" type="button" onClick={openCreateDrawer}>
            Cadastrar produto
          </button>
        )}
      </header>

      <div className="product-filters">
        <button className={`filter-btn ${filter === 'ALL' ? 'active' : ''}`} type="button" onClick={() => setFilter('ALL')}>
          Todos
        </button>
        {productTypes.map((item) => (
          <button
            key={item.value}
            className={`filter-btn ${filter === item.value ? 'active' : ''}`}
            type="button"
            onClick={() => setFilter(item.value)}
          >
            {item.label}
          </button>
        ))}
      </div>

      <section className="stock-advanced-filters">
        <div className="form-group">
          <label>Nome do item</label>
          <input
            className="form-control"
            value={advancedFilters.name}
            onChange={(event) => updateAdvancedFilter('name', event.target.value)}
            placeholder="Ex.: Tesoura, Régua"
          />
        </div>
        <div className="form-group">
          <label>Valor mínimo</label>
          <input className="form-control" type="number" min="0" step="0.01" value={advancedFilters.minValue} onChange={(event) => updateAdvancedFilter('minValue', event.target.value)} />
        </div>
        <div className="form-group">
          <label>Valor máximo</label>
          <input className="form-control" type="number" min="0" step="0.01" value={advancedFilters.maxValue} onChange={(event) => updateAdvancedFilter('maxValue', event.target.value)} />
        </div>
        <div className="form-group">
          <label>Status</label>
          <select className="form-control" value={advancedFilters.status} onChange={(event) => updateAdvancedFilter('status', event.target.value)}>
            {STOCK_STATUS.map((item) => (
              <option key={item.value} value={item.value}>{item.label}</option>
            ))}
          </select>
        </div>
        <div className="form-group">
          <label>Qtd. atual mín.</label>
          <input className="form-control" type="number" min="0" value={advancedFilters.minCurrent} onChange={(event) => updateAdvancedFilter('minCurrent', event.target.value)} />
        </div>
        <div className="form-group">
          <label>Qtd. atual máx.</label>
          <input className="form-control" type="number" min="0" value={advancedFilters.maxCurrent} onChange={(event) => updateAdvancedFilter('maxCurrent', event.target.value)} />
        </div>
        <div className="form-group">
          <label>Mínimo de estoque</label>
          <input className="form-control" type="number" min="0" value={advancedFilters.minMinimum} onChange={(event) => updateAdvancedFilter('minMinimum', event.target.value)} />
        </div>
        <div className="form-group">
          <label>Mínimo até</label>
          <input className="form-control" type="number" min="0" value={advancedFilters.maxMinimum} onChange={(event) => updateAdvancedFilter('maxMinimum', event.target.value)} />
        </div>
        <div className="form-group">
          <label>Tamanho</label>
          <input className="form-control" value={advancedFilters.size} onChange={(event) => updateAdvancedFilter('size', event.target.value)} placeholder="Ex.: M, GG, Médio" />
        </div>
        <button className="btn-secondary clear-filters-btn" type="button" onClick={clearAdvancedFilters}>
          Limpar filtros
        </button>
      </section>

      {error && <div className="form-error page-error">{error}</div>}

      {loading ? (
        <p className="empty-state">Buscando produtos...</p>
      ) : visibleProducts.length === 0 ? (
        <p className="empty-state">Nenhum produto encontrado.</p>
      ) : (
        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Nome</th>
                <th>Tipo</th>
                <th>Tamanho</th>
                <th>Qtd. atual</th>
                <th>Mínimo</th>
                <th>Vendidos</th>
                <th>Venda</th>
                <th>Compra</th>
                <th>Última edição</th>
                <th>Status</th>
                {canManage && <th className="align-right">Ações</th>}
              </tr>
            </thead>
            <tbody>
              {visibleProducts.map((product) => (
                <tr key={product.id} className={rowClass(product.stock_level)}>
                  <td className="strong-cell">{product.name}</td>
                  <td>{productTypes.find((item) => item.value === product.type)?.label || product.type}</td>
                  <td>{product.size_summary || '-'}</td>
                  <td>{product.current_quantity}</td>
                  <td>{product.minimum_quantity}</td>
                  <td>{product.sold_quantity || 0}</td>
                  <td>{formatCurrency(product.sale_price)}</td>
                  <td>{formatCurrency(product.purchase_price)}</td>
                  <td>{new Date(product.updated_at).toLocaleDateString('pt-BR')}</td>
                  <td>{getStockLevelBadge(product.stock_level)}</td>
                  {canManage && (
                    <td className="align-right">
                      <div className="table-actions">
                        <button className="icon-action-btn sell" type="button" onClick={() => openSellDrawer(product)} disabled={product.current_quantity <= 0}>
                          Vender
                        </button>
                        <button className="icon-action-btn edit" type="button" onClick={() => openEditDrawer(product)}>
                          Editar
                        </button>
                        <button className="icon-action-btn delete" type="button" onClick={() => handleDelete(product.id)}>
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

      <button
        className={`panel-overlay ${isDrawerOpen ? 'open' : ''}`}
        type="button"
        aria-label="Fechar formulário"
        onClick={() => setIsDrawerOpen(false)}
      />
      <aside className={`drawer ${isDrawerOpen ? 'open' : ''}`}>
        <div className="drawer-header">
          <h2>{editingProduct ? 'Editar produto' : 'Cadastrar produto'}</h2>
          <button className="icon-close" type="button" onClick={() => setIsDrawerOpen(false)} aria-label="Fechar">
            ×
          </button>
        </div>

        <form onSubmit={handleSubmit} className="drawer-form">
          <div className="drawer-body">
            <div className="form-group">
              <label>Nome do item</label>
              <input className="form-control" value={form.name} onChange={(event) => updateForm('name', event.target.value)} required />
            </div>

            <div className="form-group">
              <label>Descrição</label>
              <textarea
                className="form-control"
                rows="3"
                value={form.description}
                onChange={(event) => updateForm('description', event.target.value)}
              />
            </div>

            <div className="form-row">
              <div className="form-group">
                <label>Tipo do item</label>
                <select
                  className="form-control"
                  value={form.type}
                  onChange={(event) => {
                    updateForm('type', event.target.value);
                    setSelectedSizes({});
                  }}
                >
                  {productTypes.map((item) => (
                    <option key={item.value} value={item.value}>
                      {item.label}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label>Estoque mínimo</label>
                <input
                  className="form-control"
                  type="number"
                  min="0"
                  value={form.minimum_quantity}
                  onChange={(event) => updateForm('minimum_quantity', event.target.value)}
                  required
                />
              </div>
            </div>

            <div className="form-row">
              <div className="form-group">
                <label>Valor de venda</label>
                <input
                  className="form-control"
                  type="number"
                  min="0"
                  step="0.01"
                  value={form.sale_price}
                  onChange={(event) => updateForm('sale_price', event.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label>Valor de compra</label>
                <input
                  className="form-control"
                  type="number"
                  min="0"
                  step="0.01"
                  value={form.purchase_price}
                  onChange={(event) => updateForm('purchase_price', event.target.value)}
                  required
                />
              </div>
            </div>

            {needsSizes ? (
              <div className="form-group">
                <label>Quantidades por tamanho</label>
                {filteredSizes.length === 0 ? (
                  <p className="helper-text">Cadastre tamanhos em Configurações para habilitar esta grade.</p>
                ) : (
                  <div className="size-selection-grid">
                    {filteredSizes.map((size) => (
                      <label key={size.id} className={`size-pill-option ${selectedSizes[size.id] > 0 ? 'selected' : ''}`}>
                        <span className="size-pill-name">{size.name}</span>
                        <input
                          className="size-qty-input"
                          type="number"
                          min="0"
                          value={selectedSizes[size.id] || ''}
                          onChange={(event) => handleSizeChange(size.id, event.target.value)}
                        />
                      </label>
                    ))}
                  </div>
                )}
              </div>
            ) : (
              <div className="form-group">
                <label>Quantidade atual</label>
                <input
                  className="form-control"
                  type="number"
                  min="0"
                  value={form.current_quantity}
                  onChange={(event) => updateForm('current_quantity', event.target.value)}
                  required
                />
              </div>
            )}
          </div>

          <div className="drawer-footer">
            <button className="btn-secondary" type="button" onClick={() => setIsDrawerOpen(false)}>
              Cancelar
            </button>
            <button className="btn-primary" type="submit">
              Salvar
            </button>
          </div>
        </form>
      </aside>

      <button
        className={`panel-overlay ${isSellDrawerOpen ? 'open' : ''}`}
        type="button"
        aria-label="Fechar venda"
        onClick={() => setIsSellDrawerOpen(false)}
      />
      <aside className={`drawer ${isSellDrawerOpen ? 'open' : ''}`}>
        <div className="drawer-header">
          <h2>Vender produto</h2>
          <button className="icon-close" type="button" onClick={() => setIsSellDrawerOpen(false)} aria-label="Fechar">
            ×
          </button>
        </div>

        <form className="drawer-form" onSubmit={handleSellSubmit}>
          <div className="drawer-body">
            <section className="sale-product-summary">
              <span>{sellingProduct?.name}</span>
              <strong>Estoque atual: {sellingProduct?.current_quantity || 0}</strong>
              <small>Vendidos: {sellingProduct?.sold_quantity || 0}</small>
            </section>

            {sellingNeedsSize && (
              <div className="form-group">
                <label>Tamanho vendido</label>
                {availableSaleSizes.length === 0 ? (
                  <p className="helper-text">Nenhum tamanho com estoque disponível.</p>
                ) : (
                  <select
                    className="form-control"
                    value={saleForm.size_id}
                    onChange={(event) => setSaleForm((current) => ({ ...current, size_id: event.target.value }))}
                    required
                  >
                    {availableSaleSizes.map((item) => (
                      <option key={item.size_id} value={item.size_id}>
                        {item.size_name} - {item.quantity_by_size} disponível(is)
                      </option>
                    ))}
                  </select>
                )}
              </div>
            )}

            <div className="form-group">
              <label>Quantidade vendida</label>
              <input
                className="form-control"
                type="number"
                min="1"
                max={sellingProduct?.current_quantity || 1}
                value={saleForm.quantity}
                onChange={(event) => setSaleForm((current) => ({ ...current, quantity: event.target.value }))}
                required
              />
            </div>
          </div>

          <div className="drawer-footer">
            <button className="btn-secondary" type="button" onClick={() => setIsSellDrawerOpen(false)}>
              Cancelar
            </button>
            <button className="btn-primary" type="submit" disabled={sellingNeedsSize && availableSaleSizes.length === 0}>
              Confirmar venda
            </button>
          </div>
        </form>
      </aside>
    </div>
  );
}
