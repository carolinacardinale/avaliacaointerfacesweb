'use client';

import Link from 'next/link';
import { FormEvent, useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { saveInstagramHandle } from '@/lib/api';

export default function InstagramPage() {
  const router = useRouter();
  const [token, setToken] = useState('');
  const [handle, setHandle] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const storedToken = localStorage.getItem('socialdash:token');
    if (!storedToken) {
      router.push('/');
      return;
    }
    setToken(storedToken);
  }, [router]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');
    setMessage('');
    setLoading(true);

    try {
      const result = await saveInstagramHandle(handle, token);
      setMessage(`@${result.handle} salvo com sucesso em ${new Date(result.submitted_at).toLocaleString('pt-BR')}.`);
      setHandle('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Erro inesperado ao salvar.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <nav className="sidebar">
        <strong>SocialDash</strong>
        <Link href="/dashboard">Dashboard</Link>
        <Link href="/instagram">Instagram</Link>
        <Link href="/avaliacao">Avaliação</Link>
      </nav>

      <section className="content-panel narrow">
        <p className="eyebrow">Instagram</p>
        <h1>Informe o @ do Instagram</h1>
        <p>Digite o nome de usuário sem espaços. O símbolo @ é opcional.</p>

        <form className="instagram-form" onSubmit={handleSubmit}>
          <label>
            @ do Instagram
            <input value={handle} onChange={(event) => setHandle(event.target.value)} placeholder="exemplo: openai" required />
          </label>
          {message && <p className="success-message">{message}</p>}
          {error && <p className="error-message">{error}</p>}
          <button type="submit" disabled={loading || !token}>{loading ? 'Salvando...' : 'Salvar perfil'}</button>
        </form>
        <Link className="secondary-link" href="/avaliacao">Ir para avaliação do perfil</Link>
      </section>
    </main>
  );
}
