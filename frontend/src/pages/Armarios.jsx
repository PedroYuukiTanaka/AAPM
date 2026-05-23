import { useEffect, useMemo, useState } from 'react';
import api from '../services/api';
import { getAuthUser } from '../services/authService';
import './Armarios.css';

export default function Armarios() {
  const user = getAuthUser();
  const canManage = user?.role?.name === 'ADMIN' || user?.role?.name === 'MANAGER';

  const [armarios, setArmarios] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [studentFilter, setStudentFilter] = useState('');
  const [selectedArmario, setSelectedArmario] = useState(null);
  const [isRentDrawerOpen, setIsRentDrawerOpen] = useState(false);
  const [isDetailsDrawerOpen, setIsDetailsDrawerOpen] = useState(false);
  const [form, setForm] = useState({
    occupant_name: '',
    occupant_email: '',
    phone: '',
    room: '',
    description: '',
    rental_price: 0,
    acquisition_date: new Date().toISOString().split('T')[0],
    expiration_date: '',
  });

  async function fetchArmarios() {
    try {
      setLoading(true);
      const response = await api.get('/armarios/?limit=500');
      setArmarios(response.data);
    } catch {
      setError('Não foi possível carregar os armários.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchArmarios();
  }, []);

  function updateForm(field, value) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  async function handleArmarioClick(armario) {
    setError('');
    if (armario.status === 'DISPONIVEL') {
      if (!canManage) return;
      setSelectedArmario(armario);
      setForm({
        occupant_name: '',
        occupant_email: '',
        phone: '',
        room: '',
        description: '',
        rental_price: 0,
        acquisition_date: new Date().toISOString().split('T')[0],
        expiration_date: '',
      });
      setIsRentDrawerOpen(true);
      return;
    }

    try {
      const response = await api.get(`/armarios/${armario.id}`);
      setSelectedArmario(response.data);
      setIsDetailsDrawerOpen(true);
    } catch {
      setError('Erro ao carregar detalhes do armário.');
    }
  }

  async function handleRentSubmit(event) {
    event.preventDefault();
    setError('');

    const payload = {
      armario_number: selectedArmario.armario_number,
      ...form,
      expiration_date: form.expiration_date || null,
    };

    try {
      await api.post(`/armarios/${selectedArmario.id}/rent`, payload);
      setIsRentDrawerOpen(false);
      fetchArmarios();
    } catch (err) {
      setError(err.response?.data?.detail || 'Erro ao registrar uso do armário.');
    }
  }

  async function handleRelease() {
    if (!window.confirm(`Liberar o armário ${selectedArmario.armario_number}?`)) return;
    try {
      await api.post(`/armarios/${selectedArmario.id}/release`);
      setIsDetailsDrawerOpen(false);
      fetchArmarios();
    } catch {
      setError('Erro ao liberar o armário.');
    }
  }

  const filteredArmarios = useMemo(() => {
    const term = studentFilter.trim().toLowerCase();
    if (!term) return armarios;
    return armarios.filter((armario) => {
      const values = [
        armario.armario_number,
        armario.occupant_name,
        armario.occupant_email,
        armario.phone,
        armario.room,
      ];
      return values.some((value) => String(value || '').toLowerCase().includes(term));
    });
  }, [armarios, studentFilter]);

  const availableCount = armarios.filter((item) => item.status === 'DISPONIVEL').length;
  const occupiedCount = armarios.filter((item) => item.status === 'EM_USO').length;

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <h1>Mapa de Armários</h1>
          <p>Grade visual para locação, consulta de ocupação e controle de vencimentos.</p>
        </div>
      </header>

      {error && <div className="form-error page-error">{error}</div>}

      <div className="locker-toolbar">
        <div className="cinema-legend">
          <span>
            <i className="legend-color available" />
            Disponíveis: {availableCount}
          </span>
          <span>
            <i className="legend-color occupied" />
            Em uso: {occupiedCount}
          </span>
        </div>

        <label className="student-filter">
          <span>Filtrar aluno</span>
          <input
            className="form-control"
            value={studentFilter}
            onChange={(event) => setStudentFilter(event.target.value)}
            placeholder="Nome, e-mail, sala ou armário"
          />
        </label>
      </div>

      {loading ? (
        <p className="empty-state">Construindo mapa de armários...</p>
      ) : armarios.length === 0 ? (
        <p className="empty-state">Nenhum armário cadastrado.</p>
      ) : filteredArmarios.length === 0 ? (
        <p className="empty-state">Nenhum armário encontrado para esse filtro.</p>
      ) : (
        <div className="locker-cinema-grid">
          {filteredArmarios.map((armario) => (
            <button
              key={armario.id}
              type="button"
              className={`cinema-seat-locker ${armario.status === 'EM_USO' ? 'occupied' : 'available'}`}
              onClick={() => handleArmarioClick(armario)}
              title={armario.status === 'EM_USO' ? `Em uso por ${armario.occupant_name || 'não informado'}` : 'Disponível'}
            >
              <span className="seat-number">{armario.armario_number}</span>
              <span className="seat-status-label">{armario.status === 'EM_USO' ? 'Em uso' : 'Disponível'}</span>
            </button>
          ))}
        </div>
      )}

      <button
        className={`panel-overlay ${isRentDrawerOpen ? 'open' : ''}`}
        type="button"
        aria-label="Fechar cadastro de armário"
        onClick={() => setIsRentDrawerOpen(false)}
      />
      <aside className={`drawer ${isRentDrawerOpen ? 'open' : ''}`}>
        <div className="drawer-header">
          <h2>Registrar armário {selectedArmario?.armario_number}</h2>
          <button className="icon-close" type="button" onClick={() => setIsRentDrawerOpen(false)} aria-label="Fechar">
            ×
          </button>
        </div>

        <form className="drawer-form" onSubmit={handleRentSubmit}>
          <div className="drawer-body">
            <div className="form-group">
              <label>Nome do aluno</label>
              <input
                className="form-control"
                value={form.occupant_name}
                onChange={(event) => updateForm('occupant_name', event.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label>E-mail do aluno</label>
              <input
                className="form-control"
                type="email"
                value={form.occupant_email}
                onChange={(event) => updateForm('occupant_email', event.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label>Telefone</label>
              <input
                className="form-control"
                value={form.phone}
                onChange={(event) => updateForm('phone', event.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label>Sala</label>
              <input
                className="form-control"
                value={form.room}
                onChange={(event) => updateForm('room', event.target.value)}
                required
              />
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

            <div className="form-group">
              <label>Valor da locação</label>
              <input
                className="form-control"
                type="number"
                min="0"
                step="0.01"
                value={form.rental_price}
                onChange={(event) => updateForm('rental_price', event.target.value)}
              />
            </div>

            <div className="form-row">
              <div className="form-group">
                <label>Data de aquisição</label>
                <input
                  className="form-control"
                  type="date"
                  value={form.acquisition_date}
                  onChange={(event) => updateForm('acquisition_date', event.target.value)}
                  required
                />
              </div>
              <div className="form-group">
                <label>Data de vencimento</label>
                <input
                  className="form-control"
                  type="date"
                  value={form.expiration_date}
                  onChange={(event) => updateForm('expiration_date', event.target.value)}
                  required
                />
              </div>
            </div>
          </div>

          <div className="drawer-footer">
            <button className="btn-secondary" type="button" onClick={() => setIsRentDrawerOpen(false)}>
              Cancelar
            </button>
            <button className="btn-primary" type="submit">
              Salvar locação
            </button>
          </div>
        </form>
      </aside>

      <button
        className={`panel-overlay ${isDetailsDrawerOpen ? 'open' : ''}`}
        type="button"
        aria-label="Fechar detalhes"
        onClick={() => setIsDetailsDrawerOpen(false)}
      />
      <aside className={`drawer ${isDetailsDrawerOpen ? 'open' : ''}`}>
        <div className="drawer-header">
          <h2>Armário {selectedArmario?.armario_number}</h2>
          <button className="icon-close" type="button" onClick={() => setIsDetailsDrawerOpen(false)} aria-label="Fechar">
            ×
          </button>
        </div>

        <div className="drawer-body">
          <dl className="detail-list">
            <div>
              <dt>Status</dt>
              <dd><span className="badge urgent">Em uso</span></dd>
            </div>
            <div>
              <dt>Nome do aluno</dt>
              <dd>{selectedArmario?.occupant_name || '-'}</dd>
            </div>
            <div>
              <dt>E-mail</dt>
              <dd>{selectedArmario?.occupant_email || '-'}</dd>
            </div>
            <div>
              <dt>Telefone</dt>
              <dd>{selectedArmario?.phone || '-'}</dd>
            </div>
            <div>
              <dt>Sala</dt>
              <dd>{selectedArmario?.room || '-'}</dd>
            </div>
            <div>
              <dt>Descrição</dt>
              <dd>{selectedArmario?.description || '-'}</dd>
            </div>
            <div>
              <dt>Valor da locação</dt>
              <dd>{new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(Number(selectedArmario?.rental_price) || 0)}</dd>
            </div>
            <div>
              <dt>Data de aquisição</dt>
              <dd>{selectedArmario?.acquisition_date ? new Date(selectedArmario.acquisition_date).toLocaleDateString('pt-BR') : '-'}</dd>
            </div>
            <div>
              <dt>Data de vencimento</dt>
              <dd>{selectedArmario?.expiration_date ? new Date(selectedArmario.expiration_date).toLocaleDateString('pt-BR') : '-'}</dd>
            </div>
          </dl>
        </div>

        {canManage && (
          <div className="drawer-footer split-footer">
            <button className="btn-secondary danger-outline" type="button" onClick={handleRelease}>
              Liberar armário
            </button>
            <button className="btn-primary" type="button" onClick={() => setIsDetailsDrawerOpen(false)}>
              Fechar
            </button>
          </div>
        )}
      </aside>
    </div>
  );
}
