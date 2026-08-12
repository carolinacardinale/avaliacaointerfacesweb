import os
from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from jose import JWTError, jwt
from openai import OpenAI, OpenAIError
from pydantic import BaseModel, Field, field_validator

SECRET_KEY = "troque-esta-chave-em-producao"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5.6")

DEMO_USER = {
    "email": "admin@socialdash.com",
    "password": "admin123",
    "name": "Administrador",
}

app = FastAPI(title="SocialDash API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

instagram_profiles: list[dict[str, str]] = []

class LoginRequest(BaseModel):
    email: str
    password: str

class InstagramHandleRequest(BaseModel):
    handle: str = Field(min_length=1, max_length=30)

    @field_validator("handle")
    @classmethod
    def validate_handle(cls, value: str) -> str:
        cleaned = value.strip().removeprefix("@")
        if not cleaned.replace("_", "").replace(".", "").isalnum():
            raise ValueError("Informe um @ válido do Instagram.")
        return cleaned.lower()

class ProfileEvaluationRequest(BaseModel):
    handle: str = Field(min_length=1, max_length=30)
    bio: str = Field(default="", max_length=180)
    posts_per_week: float = Field(ge=0, le=30)
    cta_text: str = Field(default="", max_length=120)
    has_logo: bool = False
    uses_brand_colors: bool = False
    feed_consistency: int = Field(ge=0, le=10)

    @field_validator("handle")
    @classmethod
    def validate_handle(cls, value: str) -> str:
        return InstagramHandleRequest(handle=value).handle

class ScoreDetail(BaseModel):
    score: int
    feedback: str

class ProfileEvaluationResponse(BaseModel):
    handle: str
    overall_score: int
    bio: ScoreDetail
    frequency: ScoreDetail
    cta: ScoreDetail
    visual_identity: ScoreDetail

class ProfileReportResponse(BaseModel):
    evaluation: ProfileEvaluationResponse
    report: str

def create_access_token(subject: str) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode({"sub": subject, "exp": expires_at}, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(authorization: Annotated[str | None, Header()] = None) -> dict[str, str]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token ausente.")
    token = authorization.removeprefix("Bearer ")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido.") from exc
    if payload.get("sub") != DEMO_USER["email"]:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuário inválido.")
    return {"name": DEMO_USER["name"], "email": DEMO_USER["email"]}

def clamp_score(value: float) -> int:
    return max(0, min(100, round(value)))

def score_bio(bio: str) -> ScoreDetail:
    cleaned = bio.strip()
    score = 0
    if 35 <= len(cleaned) <= 150:
        score += 35
    elif cleaned:
        score += 20
    if any(keyword in cleaned.lower() for keyword in ["ajudo", "serviço", "produto", "especialista", "consultoria"]):
        score += 25
    if any(char.isdigit() for char in cleaned) or "@" in cleaned or "http" in cleaned.lower():
        score += 15
    if any(keyword in cleaned.lower() for keyword in ["agende", "chame", "clique", "compre", "saiba"]):
        score += 25
    feedback = "Bio clara, com proposta de valor e direcionamento." if score >= 75 else "Inclua proposta de valor, prova/contato e uma chamada para ação."
    return ScoreDetail(score=clamp_score(score), feedback=feedback)

def score_frequency(posts_per_week: float) -> ScoreDetail:
    if posts_per_week >= 5:
        score = 100
    elif posts_per_week >= 3:
        score = 80
    elif posts_per_week >= 1:
        score = 55
    else:
        score = 15
    feedback = "Frequência consistente para manter alcance e relacionamento." if score >= 75 else "Publique pelo menos 3 vezes por semana para melhorar consistência."
    return ScoreDetail(score=score, feedback=feedback)

def score_cta(cta_text: str) -> ScoreDetail:
    cleaned = cta_text.strip().lower()
    action_words = ["clique", "compre", "agende", "baixe", "chame", "envie", "acesse", "saiba"]
    score = 25 if cleaned else 0
    if any(word in cleaned for word in action_words):
        score += 45
    if 8 <= len(cleaned) <= 80:
        score += 20
    if "!" in cleaned or "agora" in cleaned:
        score += 10
    feedback = "CTA objetivo e orientado para conversão." if score >= 75 else "Use um verbo de ação claro e diga o próximo passo esperado."
    return ScoreDetail(score=clamp_score(score), feedback=feedback)

def score_visual_identity(has_logo: bool, uses_brand_colors: bool, feed_consistency: int) -> ScoreDetail:
    score = feed_consistency * 5
    if has_logo:
        score += 25
    if uses_brand_colors:
        score += 25
    feedback = "Identidade visual consistente e reconhecível." if score >= 75 else "Padronize cores, logo e estilo do feed para aumentar reconhecimento."
    return ScoreDetail(score=clamp_score(score), feedback=feedback)

def evaluate_profile(payload: ProfileEvaluationRequest) -> ProfileEvaluationResponse:
    bio = score_bio(payload.bio)
    frequency = score_frequency(payload.posts_per_week)
    cta = score_cta(payload.cta_text)
    visual_identity = score_visual_identity(payload.has_logo, payload.uses_brand_colors, payload.feed_consistency)
    overall_score = clamp_score((bio.score + frequency.score + cta.score + visual_identity.score) / 4)
    return ProfileEvaluationResponse(
        handle=payload.handle,
        overall_score=overall_score,
        bio=bio,
        frequency=frequency,
        cta=cta,
        visual_identity=visual_identity,
    )

def build_report_prompt(payload: ProfileEvaluationRequest, evaluation: ProfileEvaluationResponse) -> str:
    return f"""
Perfil avaliado: @{evaluation.handle}
Bio informada: {payload.bio or "não informada"}
Frequência de posts por semana: {payload.posts_per_week}
CTA informado: {payload.cta_text or "não informado"}
Usa logo/foto de marca: {"sim" if payload.has_logo else "não"}
Usa cores da marca: {"sim" if payload.uses_brand_colors else "não"}
Consistência visual do feed: {payload.feed_consistency}/10

Notas:
- Bio: {evaluation.bio.score}/100 — {evaluation.bio.feedback}
- Frequência: {evaluation.frequency.score}/100 — {evaluation.frequency.feedback}
- CTA: {evaluation.cta.score}/100 — {evaluation.cta.feedback}
- Identidade Visual: {evaluation.visual_identity.score}/100 — {evaluation.visual_identity.feedback}
- Nota geral: {evaluation.overall_score}/100
""".strip()

def generate_profile_report(payload: ProfileEvaluationRequest, evaluation: ProfileEvaluationResponse) -> str:
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Configure OPENAI_API_KEY no ambiente do backend para gerar o relatório.",
        )

    client = OpenAI()
    try:
        response = client.responses.create(
            model=OPENAI_MODEL,
            instructions=(
                "Você é um consultor de marketing para Instagram. "
                "Gere um relatório em português do Brasil, claro e acionável, "
                "com resumo executivo, análise por categoria e 3 recomendações prioritárias. "
                "Não invente dados que não foram enviados."
            ),
            input=build_report_prompt(payload, evaluation),
        )
    except OpenAIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Não foi possível gerar o relatório com a OpenAI neste momento.",
        ) from exc

    return response.output_text

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

@app.post("/auth/login")
def login(payload: LoginRequest) -> dict[str, object]:
    if payload.email != DEMO_USER["email"] or payload.password != DEMO_USER["password"]:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="E-mail ou senha inválidos.")
    return {
        "access_token": create_access_token(payload.email),
        "token_type": "bearer",
        "user": {"name": DEMO_USER["name"], "email": DEMO_USER["email"]},
    }

@app.post("/instagram/handle")
def save_instagram_handle(
    payload: InstagramHandleRequest,
    current_user: Annotated[dict[str, str], Depends(get_current_user)],
) -> dict[str, str]:
    profile = {
        "handle": payload.handle,
        "submitted_at": datetime.now(timezone.utc).isoformat(),
        "status": "received",
        "user_email": current_user["email"],
    }
    instagram_profiles.append(profile)
    return profile

@app.post("/instagram/evaluate")
def evaluate_instagram_profile(
    payload: ProfileEvaluationRequest,
    current_user: Annotated[dict[str, str], Depends(get_current_user)],
) -> ProfileEvaluationResponse:
    return evaluate_profile(payload)

@app.post("/instagram/report")
def generate_instagram_report(
    payload: ProfileEvaluationRequest,
    current_user: Annotated[dict[str, str], Depends(get_current_user)],
) -> ProfileReportResponse:
    evaluation = evaluate_profile(payload)
    report = generate_profile_report(payload, evaluation)
    return ProfileReportResponse(evaluation=evaluation, report=report)
