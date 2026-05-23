import { Fragment, useEffect, useState } from 'react';
import api from '../services/api';
import './Audit.css';

export default function Audit() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [entityFilter, setEntityFilter] = useState('');
  const [actionFilter, setActionFilter] = useState('');
  const [expandedLogId, setExpandedLogId] = useState(null);

  async function fetchLogs() {
    try {
      setLoading(true);
      let url = '/audit/logs?limit=100';
      if (entityFilter) url += `&entity_type=${entityFilter}`;
      if (actionFilter) url += `&action=${actionFilter}`;
      const response = await api.get(url);
      setLogs(response.data);
    } catch {
      setError('Não foi possível carregar o histórico de auditoria.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchLogs();
  }, [entityFilter, actionFilter]);

  function actionBadge(action) {
    const map = {
      CREATE: ['create', 'Criação'],
      UPDATE: ['update', 'Edição'],
      DELETE: ['delete', 'Exclusão'],
      RENT: ['update', 'Locação'],
      RELEASE: ['update', 'Liberação'],
      DEACTIVATE: ['delete', 'Desativação'],
      PASSWORD_UPDATE: ['update', 'Senha'],
      COUNT_INCREASE: ['update', 'Ampliação'],
      COUNT_DECREASE: ['update', 'Redução'],
      COUNT_KEEP: ['update', 'Sem alteração'],
    };
    const [className, label] = map[action] || ['', action];
    return <span className={`action-badge ${className}`}>{label}</span>;
  }

  function entityLabel(type) {
    const map = {
      PRODUCT: 'Produto',
      ARMARIO: 'Armário',
      SIZE: 'Tamanho',
      USER: 'Usuário',
    };
    return map[type] || type;
  }

  function renderDiff(log) {
    const oldValues = log.old_values || {};
    const newValues = log.new_values || {};
    const keys = Array.from(new Set([...Object.keys(oldValues), ...Object.keys(newValues)]));

    if (keys.length === 0) return <p className="empty-state">Nenhum detalhe registrado.</p>;

    return (
      <div className="diff-values-container">
        <div className="diff-box">
          <div className="diff-column old">
            <span className="diff-title">Antes</span>
            {keys.map((key) => (
              oldValues[key] !== undefined && (
                <div key={key} className="diff-item">
                  <span className="diff-item-key">{key}</span>
                  <span className="diff-item-val old">{JSON.stringify(oldValues[key])}</span>
                </div>
              )
            ))}
          </div>
          <div className="diff-column">
            <span className="diff-title">Depois</span>
            {keys.map((key) => (
              newValues[key] !== undefined && (
                <div key={key} className="diff-item">
                  <span className="diff-item-key">{key}</span>
                  <span className="diff-item-val new">{JSON.stringify(newValues[key])}</span>
                </div>
              )
            ))}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <h1>Auditoria do Sistema</h1>
          <p>Registro de quem editou, o que mudou e quando a alteração aconteceu.</p>
        </div>
      </header>

      {error && <div className="form-error page-error">{error}</div>}

      <div className="product-filters">
        <select className="form-control audit-filter" value={entityFilter} onChange={(event) => setEntityFilter(event.target.value)}>
          <option value="">Todas as entidades</option>
          <option value="PRODUCT">Produtos</option>
          <option value="ARMARIO">Armários</option>
          <option value="SIZE">Tamanhos</option>
          <option value="USER">Usuários</option>
        </select>
        <select className="form-control audit-filter" value={actionFilter} onChange={(event) => setActionFilter(event.target.value)}>
          <option value="">Todas as ações</option>
          <option value="CREATE">Criações</option>
          <option value="UPDATE">Edições</option>
          <option value="DELETE">Exclusões</option>
          <option value="RENT">Locações</option>
          <option value="RELEASE">Liberações</option>
        </select>
      </div>

      {loading ? (
        <p className="empty-state">Buscando logs de auditoria...</p>
      ) : logs.length === 0 ? (
        <p className="empty-state">Nenhum log encontrado.</p>
      ) : (
        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th />
                <th>Entidade</th>
                <th>Ação</th>
                <th>ID</th>
                <th>Data e hora</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <Fragment key={log.id}>
                  <tr className="clickable-row" onClick={() => setExpandedLogId(expandedLogId === log.id ? null : log.id)}>
                    <td>{expandedLogId === log.id ? '−' : '+'}</td>
                    <td className="strong-cell">{entityLabel(log.entity_type)}</td>
                    <td>{actionBadge(log.action)}</td>
                    <td className="mono-cell">{log.entity_id}</td>
                    <td>{new Date(log.created_at).toLocaleString('pt-BR')}</td>
                  </tr>
                  {expandedLogId === log.id && (
                    <tr>
                      <td colSpan="5">{renderDiff(log)}</td>
                    </tr>
                  )}
                </Fragment>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
