'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';

type User = { name: string; email: string };

export default function DashboardPage() {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    const token = localStorage.getItem('socialdash:token');
    const storedUser = localStorage.getItem('socialdash:user');

    if (!token || !storedUser) {
      router.push('/');
      return;
    }

    setUser(JSON.parse(storedUser));
  }, [router]);

  function logout() {
    localStorage.removeItem('socialdash:token');
    localStorage.removeItem('socialdash:user');
    router.push('/');
  }

  return (
    <main className="app-shell">
      <nav className="sidebar">
        <strong>SocialDash</strong>
        <Link href="/dashboard">Dashboard</Link>
        <Link href="/instagram">Instagram</Link>
        <Link href="/avaliacao">Avaliação</Link>
        <button onClick={logout}>Sair</button>
      </nav>

      <section className="content-panel">
        <p className="eyebrow">Dashboard</p>
        <h1>Olá, {user?.name ?? 'usuário'}!</h1>
        <p>Use este painel para iniciar a avaliação do seu perfil do Instagram.</p>

        <div className="metrics-grid">
          <article><span>Perfis cadastrados</span><strong>1</strong></article>
          <article><span>Status da API</span><strong>Online</strong></article>
          <article><span>Próxima ação</span><strong>Informar @</strong></article>
        </div>

        <Link className="primary-link" href="/instagram">Cadastrar @ do Instagram</Link>
        <Link className="secondary-link" href="/avaliacao">Calcular nota do perfil</Link>
      </section>
    </main>
  );
}
