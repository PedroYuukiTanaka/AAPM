import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { login, saveAuthData } from '../services/authService';
import './Login.css';

export default function Login({ onLogin }) {
  const navigate = useNavigate();
  const [email, setEmail] = useState('admin@aapm.com');
  const [password, setPassword] = useState('admin123');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setLoading(true);

    try {
      const data = await login(email, password);
      saveAuthData(data.access_token, data.user);
      onLogin?.();
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'E-mail ou senha incorretos.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="login-page">
      <section className="login-brand-panel">
        <div className="login-brand-symbol">A</div>
        <h1>AAPM da Escola SENAI Francisco Matarazzo</h1>
        <p>Sistema administrativo para estoque, armários, alertas e notificações.</p>
      </section>

      <section className="login-card">
        <h2>Acesso ao sistema</h2>
        <p>Entre com um usuário autorizado para continuar.</p>

        <form onSubmit={handleSubmit}>
          <div className="form-group-login">
            <label>E-mail corporativo</label>
            <input
              className="login-input"
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="admin@aapm.com"
              required
            />
          </div>

          <div className="form-group-login">
            <label>Senha de acesso</label>
            <input
              className="login-input"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="Digite sua senha"
              required
            />
          </div>

          {error && <div className="form-error">{error}</div>}

          <button className="login-btn" type="submit" disabled={loading}>
            {loading ? 'Autenticando...' : 'Entrar'}
          </button>
        </form>
      </section>
    </main>
  );
}
