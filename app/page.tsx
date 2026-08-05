'use client';

import { FormEvent, useState } from 'react';
import { useRouter } from 'next/navigation';
import { login } from '@/lib/api';

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState('admin@socialdash.com');
  const [password, setPassword] = useState('admin123');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');
    setLoading(true);

    try {
      const session = await login(email, password);
      localStorage.setItem('socialdash:token', session.access_token);
      localStorage.setItem('socialdash:user', JSON.stringify(session.user));
      router.push('/dashboard');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Erro inesperado ao entrar.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="auth-page">
      <section className="hero-card">
        <p className="eyebrow">SocialDash</p>
        <h1>Entre para acompanhar seus perfis sociais.</h1>
        <p>
          Autentique-se para acessar o dashboard e cadastrar o @ do Instagram que será analisado pela API.
        </p>
      </section>

      <form className="login-card" onSubmit={handleSubmit}>
        <h2>Login</h2>
        <label>
          E-mail
          <input value={email} onChange={(event) => setEmail(event.target.value)} type="email" required />
        </label>
        <label>
          Senha
          <input value={password} onChange={(event) => setPassword(event.target.value)} type="password" required />
        </label>
        {error && <p className="error-message">{error}</p>}
        <button type="submit" disabled={loading}>{loading ? 'Entrando...' : 'Entrar'}</button>
        <small>Usuário de demonstração: admin@socialdash.com / admin123</small>
      </form>
    </main>
  );
}
