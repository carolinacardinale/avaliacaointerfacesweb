'use client';

import Link from 'next/link';
import { FormEvent, useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { ProfileEvaluation, generateInstagramReport } from '@/lib/api';

const scoreLabels = {
  bio: 'Bio',
  frequency: 'Frequência',
  cta: 'CTA',
  visual_identity: 'Identidade Visual'
};

export default function EvaluationPage() {
  const router = useRouter();
  const [token, setToken] = useState('');
  const [result, setResult] = useState<ProfileEvaluation | null>(null);
  const [report, setReport] = useState('');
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
    setResult(null);
    setReport('');
    setLoading(true);

    const form = new FormData(event.currentTarget);

    try {
      const response = await generateInstagramReport(
        {
          handle: String(form.get('handle') ?? ''),
          bio: String(form.get('bio') ?? ''),
          posts_per_week: Number(form.get('posts_per_week') ?? 0),
          cta_text: String(form.get('cta_text') ?? ''),
          has_logo: form.get('has_logo') === 'on',
          uses_brand_colors: form.get('uses_brand_colors') === 'on',
          feed_consistency: Number(form.get('feed_consistency') ?? 0)
        },
        token
      );
      setResult(response.evaluation);
      setReport(response.report);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Erro inesperado ao avaliar o perfil.');
    } finally {
      setLoading(false);
    }
  }

  const scoreItems = result
    ? ([
        ['bio', result.bio],
        ['frequency', result.frequency],
        ['cta', result.cta],
        ['visual_identity', result.visual_identity]
      ] as const)
    : [];

  return (
    <main className="app-shell">
      <nav className="sidebar">
        <strong>SocialDash</strong>
        <Link href="/dashboard">Dashboard</Link>
        <Link href="/instagram">Instagram</Link>
        <Link href="/avaliacao">Avaliação</Link>
      </nav>

      <section className="content-panel evaluation-panel">
        <p className="eyebrow">Módulo de avaliação</p>
        <h1>Calcule a nota do perfil</h1>
        <p>Preencha os dados do perfil para calcular notas de Bio, Frequência, CTA e Identidade Visual e gerar um relatório em linguagem natural com a OpenAI.</p>

        <form className="evaluation-form" onSubmit={handleSubmit}>
          <label>
            @ do Instagram
            <input name="handle" placeholder="exemplo: openai" required />
          </label>

          <label className="full-row">
            Bio do perfil
            <textarea name="bio" maxLength={180} placeholder="Descreva a bio atual do perfil" />
          </label>

          <label>
            Posts por semana
            <input name="posts_per_week" type="number" min="0" max="30" step="0.5" defaultValue="3" required />
          </label>

          <label>
            CTA principal
            <input name="cta_text" placeholder="exemplo: Clique no link e agende agora" />
          </label>

          <label>
            Consistência do feed (0 a 10)
            <input name="feed_consistency" type="number" min="0" max="10" defaultValue="7" required />
          </label>

          <div className="checkbox-group">
            <label><input name="has_logo" type="checkbox" /> Usa logo/foto de marca</label>
            <label><input name="uses_brand_colors" type="checkbox" /> Usa cores da marca</label>
          </div>

          {error && <p className="error-message full-row">{error}</p>}
          <button className="full-row" type="submit" disabled={loading || !token}>{loading ? 'Gerando relatório...' : 'Calcular nota e gerar relatório'}</button>
        </form>

        {result && (
          <section className="score-result">
            <div className="overall-score">
              <span>Nota geral de @{result.handle}</span>
              <strong>{result.overall_score}</strong>
            </div>

            <div className="score-grid">
              {scoreItems.map(([key, detail]) => (
                <article key={key}>
                  <span>{scoreLabels[key]}</span>
                  <strong>{detail.score}</strong>
                  <p>{detail.feedback}</p>
                </article>
              ))}
            </div>

            {report && (
              <article className="natural-report">
                <h2>Relatório gerado pela OpenAI</h2>
                <p>{report}</p>
              </article>
            )}
          </section>
        )}
      </section>
    </main>
  );
}
