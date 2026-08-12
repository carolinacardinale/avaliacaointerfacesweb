# SocialDash

Sistema de demonstração com frontend em Next.js e backend em FastAPI. Inclui login, dashboard e tela para informar o @ do Instagram.

## Como executar

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="sua_chave_aqui"
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
npm install
npm run dev
```

Acesse `http://localhost:3000` e use o login de demonstração:

- E-mail: `admin@socialdash.com`
- Senha: `admin123`

Por padrão, o frontend chama a API por `/api`, e o Next.js encaminha essas requisições para `http://localhost:8000`. Se o backend estiver em outra URL, inicie o frontend com `BACKEND_URL`, por exemplo:

```bash
BACKEND_URL="http://127.0.0.1:8000" npm run dev
```

Se aparecer `Failed to fetch`, confirme se o FastAPI está rodando e se a porta configurada em `BACKEND_URL` está correta.

## Módulo de avaliação

Depois do login, acesse `/avaliacao` para informar:

- @ do Instagram
- Bio atual
- Quantidade de posts por semana
- CTA principal
- Uso de logo/foto de marca
- Uso de cores da marca
- Nota de consistência visual do feed

O backend calcula notas de 0 a 100 para Bio, Frequência, CTA e Identidade Visual, além de uma nota geral média. A rota `/instagram/report` usa a API da OpenAI para transformar essas notas em um relatório em linguagem natural.

Opcionalmente, defina `OPENAI_MODEL` para trocar o modelo usado na geração do relatório.
