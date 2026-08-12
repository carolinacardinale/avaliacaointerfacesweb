export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? '/api';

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

async function parseApiError(response: Response, fallbackMessage: string): Promise<Error> {
  const error = await response.json().catch(() => ({ detail: fallbackMessage }));
  return new Error(error.detail ?? fallbackMessage);
}

function asNetworkError(error: unknown): Error {
  if (error instanceof TypeError && error.message === 'Failed to fetch') {
    return new Error(
      'Não foi possível conectar ao backend. Verifique se a API FastAPI está rodando na porta 8000.'
    );
  }

  return error instanceof Error ? error : new Error('Erro inesperado de comunicação com a API.');
}

export async function login(email: string, password: string): Promise<LoginResponse> {
  try {
    const response = await fetch(`${API_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });

    if (!response.ok) {
      throw await parseApiError(response, 'Erro ao autenticar.');
    }

    return response.json();
  } catch (error) {
    throw asNetworkError(error);
  }
}

export async function saveInstagramHandle(handle: string, token: string): Promise<InstagramProfile> {
  try {
    const response = await fetch(`${API_URL}/instagram/handle`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify({ handle })
    });

    if (!response.ok) {
      throw await parseApiError(response, 'Não foi possível salvar o @.');
    }

    return response.json();
  } catch (error) {
    throw asNetworkError(error);
  }
}

export async function evaluateInstagramProfile(
  payload: ProfileEvaluationPayload,
  token: string
): Promise<ProfileEvaluation> {
  try {
    const response = await fetch(`${API_URL}/instagram/evaluate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify(payload)
    });

    if (!response.ok) {
      throw await parseApiError(response, 'Não foi possível calcular a nota.');
    }

    return response.json();
  } catch (error) {
    throw asNetworkError(error);
  }
}

export async function generateInstagramReport(
  payload: ProfileEvaluationPayload,
  token: string
): Promise<ProfileReport> {
  try {
    const response = await fetch(`${API_URL}/instagram/report`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify(payload)
    });

    if (!response.ok) {
      throw await parseApiError(response, 'Não foi possível gerar o relatório.');
    }

    return response.json();
  } catch (error) {
    throw asNetworkError(error);
  }
}
