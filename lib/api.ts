export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';

export type LoginResponse = {
  access_token: string;
  token_type: string;
  user: {
    name: string;
    email: string;
  };
};

export type InstagramProfile = {
  handle: string;
  submitted_at: string;
  status: string;
};

export type ProfileEvaluationPayload = {
  handle: string;
  bio: string;
  posts_per_week: number;
  cta_text: string;
  has_logo: boolean;
  uses_brand_colors: boolean;
  feed_consistency: number;
};

export type ScoreDetail = {
  score: number;
  feedback: string;
};

export type ProfileEvaluation = {
  handle: string;
  overall_score: number;
  bio: ScoreDetail;
  frequency: ScoreDetail;
  cta: ScoreDetail;
  visual_identity: ScoreDetail;
};

export type ProfileReport = {
  evaluation: ProfileEvaluation;
  report: string;
};

export async function login(email: string, password: string): Promise<LoginResponse> {
  const response = await fetch(`${API_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password })
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Erro ao autenticar.' }));
    throw new Error(error.detail ?? 'Erro ao autenticar.');
  }

  return response.json();
}

export async function saveInstagramHandle(handle: string, token: string): Promise<InstagramProfile> {
  const response = await fetch(`${API_URL}/instagram/handle`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`
    },
    body: JSON.stringify({ handle })
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Não foi possível salvar o @.' }));
    throw new Error(error.detail ?? 'Não foi possível salvar o @.');
  }

  return response.json();
}

export async function evaluateInstagramProfile(
  payload: ProfileEvaluationPayload,
  token: string
): Promise<ProfileEvaluation> {
  const response = await fetch(`${API_URL}/instagram/evaluate`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`
    },
    body: JSON.stringify(payload)
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Não foi possível calcular a nota.' }));
    throw new Error(error.detail ?? 'Não foi possível calcular a nota.');
  }

  return response.json();
}

export async function generateInstagramReport(
  payload: ProfileEvaluationPayload,
  token: string
): Promise<ProfileReport> {
  const response = await fetch(`${API_URL}/instagram/report`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`
    },
    body: JSON.stringify(payload)
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Não foi possível gerar o relatório.' }));
    throw new Error(error.detail ?? 'Não foi possível gerar o relatório.');
  }

  return response.json();
}
