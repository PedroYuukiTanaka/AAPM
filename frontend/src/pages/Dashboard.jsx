import { useEffect, useMemo, useState } from 'react';
import api from '../services/api';
import { getAuthUser } from '../services/authService';
import './Dashboard.css';

const PERIOD_FILTERS = [
  { value: 'daily', label: 'Diário' },
  { value: 'weekly', label: 'Semanal' },
  { value: 'monthly', label: 'Mensal' },
  { value: 'annual', label: 'Anual' },
];

const SOURCE_FILTERS = [
  { value: 'all', label: 'Tudo' },
  { value: 'items', label: 'Itens' },
  { value: 'lockers', label: 'Armários' },
];

export default function Dashboard() {
  const user = getAuthUser();
  const isRestricted = user?.role?.name === 'USER';
  const [metrics, setMetrics] = useState(null);
  const [stockLevels, setStockLevels] = useState({});
  const [earnings, setEarnings] = useState([]);
  const [topProducts, setTopProducts] = useState([]);
  const [earningsSource, setEarningsSource] = useState('all');
  const [earningsPeriod, setEarningsPeriod] = useState('monthly');
  const [isRankingOpen, setIsRankingOpen] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function fetchDashboard() {
      if (isRestricted) {
        setLoading(false);
        return;
      }

      try {
        setError('');
        const [metricsRes, levelsRes, earningsRes, topProductsRes] = await Promise.all([
          api.get('/reports/dashboard-summary'),
          api.get('/reports/products-by-stock-level'),
          api.get(`/reports/earnings-line?source=${earningsSource}&period=${earningsPeriod}`),
          api.get('/reports/top-products?limit=100'),
        ]);
        setMetrics(metricsRes.data);
        setStockLevels(levelsRes.data);
        setEarnings(earningsRes.data.points || []);
        setTopProducts(topProductsRes.data || []);
      } catch {
        setError('Não foi possível carregar as métricas do painel.');
      } finally {
        setLoading(false);
      }
    }

    fetchDashboard();
  }, [isRestricted, earningsSource, earningsPeriod]);

  function formatCurrency(value) {
    return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(Number(value) || 0);
  }

  const chartTotal = useMemo(() => earnings.reduce((sum, item) => sum + (item.total || 0), 0), [earnings]);
  const topFiveProducts = topProducts.slice(0, 5);

  return (
    <div className="page-container dashboard-container">
      <section className="dashboard-summary-band">
        <div>
          <h1>Olá, {user?.full_name || 'usuário'}</h1>
          <p>
            {isRestricted
              ? 'Seu acesso permite visualizar dados básicos e notificações pessoais.'
              : 'Acompanhe estoque, armários, vencimentos e indicadores financeiros da AAPM.'}
          </p>
        </div>
        <time>{new Date().toLocaleDateString('pt-BR', { weekday: 'long', day: '2-digit', month: 'long', year: 'numeric' })}</time>
      </section>

      {error && <div className="form-error page-error">{error}</div>}

      {loading ? (
        <p className="empty-state">Carregando estatísticas...</p>
      ) : isRestricted ? (
        <section className="profile-panel">
          <span className="profile-avatar">{user?.full_name?.[0]?.toUpperCase() || 'U'}</span>
          <div>
            <h2>{user?.full_name}</h2>
            <p>{user?.email}</p>
            <strong>{user?.role?.name}</strong>
          </div>
        </section>
      ) : (
        <>
          <section className="metrics-grid">
            <MetricCard label="Itens no estoque" value={metrics?.total_products || 0} />
            <MetricCard label="Produtos em alerta" value={metrics?.alert_products || 0} tone={metrics?.alert_products > 0 ? 'warning' : ''} />
            <MetricCard label="Armários disponíveis" value={`${metrics?.available_armarios || 0}/${metrics?.total_armarios || 0}`} />
            <MetricCard label="Armários vencendo" value={metrics?.expiring_armarios || 0} tone={metrics?.expiring_armarios > 0 ? 'danger' : ''} />
            <MetricCard label="Vendas de itens" value={formatCurrency(metrics?.total_sales)} />
            <MetricCard label="Aluguel de armários" value={formatCurrency(metrics?.total_locker_rentals)} />
          </section>

          <section className="earnings-panel">
            <div className="panel-title-row">
              <div>
                <h2>Ganhos por período</h2>
                <p>Total filtrado: {formatCurrency(chartTotal)}</p>
              </div>
              <div className="dashboard-filter-stack">
                <div className="segmented-control" role="group" aria-label="Filtro de período dos ganhos">
                  {PERIOD_FILTERS.map((item) => (
                    <button
                      key={item.value}
                      className={earningsPeriod === item.value ? 'active' : ''}
                      type="button"
                      onClick={() => setEarningsPeriod(item.value)}
                    >
                      {item.label}
                    </button>
                  ))}
                </div>
                <div className="segmented-control" role="group" aria-label="Filtro de origem dos ganhos">
                  {SOURCE_FILTERS.map((item) => (
                    <button
                      key={item.value}
                      className={earningsSource === item.value ? 'active' : ''}
                      type="button"
                      onClick={() => setEarningsSource(item.value)}
                    >
                      {item.label}
                    </button>
                  ))}
                </div>
              </div>
            </div>
            <LineChart points={earnings} />
          </section>

          <section className="top-products-panel">
            <div className="panel-title-row">
              <div>
                <h2>Top 5 itens mais vendidos</h2>
                <p>Ranking do maior para o menor volume registrado.</p>
              </div>
              <button className="btn-secondary" type="button" onClick={() => setIsRankingOpen(true)}>
                Ver ranking completo
              </button>
            </div>
            {topFiveProducts.length === 0 ? (
              <p className="empty-state">Nenhum produto registrado para o ranking.</p>
            ) : (
              <div className="top-products-grid">
                {topFiveProducts.map((product, index) => (
                  <article key={product.id} className="top-product-card">
                    <span className="rank-position">{index + 1}</span>
                    <div>
                      <h3>{product.name}</h3>
                      <p>{product.size_summary || '-'}</p>
                    </div>
                    <strong>{product.sold_quantity}</strong>
                    <small>{formatCurrency(product.sales_value)}</small>
                  </article>
                ))}
              </div>
            )}
          </section>

          <section className="dashboard-panels">
            <article className="dashboard-panel">
              <h2>Níveis de estoque</h2>
              <div className="stock-level-bars">
                {[
                  ['NORMAL', 'Normal', 'normal'],
                  ['ATENCAO', 'Atenção', 'warning'],
                  ['CRITICO', 'Crítico', 'critical'],
                  ['URGENTE', 'Urgente', 'urgent'],
                ].map(([key, label, tone]) => (
                  <div key={key} className="stock-level-row">
                    <span>{label}</span>
                    <div className="stock-level-track">
                      <i className={tone} style={{ width: `${Math.min((stockLevels[key] || 0) * 14, 100)}%` }} />
                    </div>
                    <strong>{stockLevels[key] || 0}</strong>
                  </div>
                ))}
              </div>
            </article>

            <article className="dashboard-panel quick-actions">
              <h2>Acesso rápido</h2>
              <a className="btn-primary" href="/estoque">Gerenciar estoque</a>
              <a className="btn-secondary" href="/armarios">Abrir mapa de armários</a>
              <a className="btn-secondary" href="/configuracoes">Ajustar configurações</a>
            </article>
          </section>

          <button
            className={`panel-overlay ${isRankingOpen ? 'open' : ''}`}
            type="button"
            aria-label="Fechar ranking de produtos"
            onClick={() => setIsRankingOpen(false)}
          />
          <aside className={`drawer ranking-drawer ${isRankingOpen ? 'open' : ''}`}>
            <div className="drawer-header">
              <h2>Mais vendidos</h2>
              <button className="icon-close" type="button" onClick={() => setIsRankingOpen(false)} aria-label="Fechar">
                ×
              </button>
            </div>
            <div className="drawer-body ranking-list">
              {topProducts.length === 0 ? (
                <p className="empty-state">Nenhum produto encontrado.</p>
              ) : (
                topProducts.map((product, index) => (
                  <article key={product.id} className="ranking-row">
                    <span>{index + 1}</span>
                    <div>
                      <strong>{product.name}</strong>
                      <small>{product.size_summary || '-'}</small>
                    </div>
                    <div className="ranking-row-values">
                      <b>{product.sold_quantity}</b>
                      <small>{formatCurrency(product.sales_value)}</small>
                    </div>
                  </article>
                ))
              )}
            </div>
          </aside>
        </>
      )}
    </div>
  );
}

function MetricCard({ label, value, tone = '' }) {
  return (
    <article className={`metric-card ${tone}`}>
      <span>{label}</span>
      <strong>{value}</strong>
    </article>
  );
}

function LineChart({ points }) {
  const width = 720;
  const height = 220;
  const padding = 28;
  const safePoints = points.length > 0 ? points : [{ label: '-', total: 0 }];
  const maxValue = Math.max(...safePoints.map((item) => item.total || 0), 1);
  const coordinates = safePoints.map((item, index) => {
    const x = safePoints.length === 1 ? width / 2 : padding + (index * (width - padding * 2)) / (safePoints.length - 1);
    const y = height - padding - ((item.total || 0) / maxValue) * (height - padding * 2);
    return { ...item, x, y };
  });
  const path = coordinates.map((point, index) => `${index === 0 ? 'M' : 'L'} ${point.x} ${point.y}`).join(' ');

  return (
    <div className="line-chart-wrap">
      <svg className="line-chart" viewBox={`0 0 ${width} ${height}`} role="img" aria-label="Gráfico de ganhos">
        <line x1={padding} y1={height - padding} x2={width - padding} y2={height - padding} className="chart-axis" />
        <path d={path} className="chart-line" />
        {coordinates.map((point, index) => (
          <g key={`${point.label}-${index}`}>
            <circle cx={point.x} cy={point.y} r="5" className="chart-dot" />
            <text x={point.x} y={height - 6} textAnchor="middle" className="chart-label">{point.label}</text>
          </g>
        ))}
      </svg>
    </div>
  );
}
