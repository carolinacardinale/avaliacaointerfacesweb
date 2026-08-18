# SocialDash AI

Projeto didático em **HTML, CSS, JavaScript, Python/Flask e MySQL**. O usuário informa os dados do Instagram manualmente; o Python calcula as notas objetivas e, se configurada, a OpenAI produz recomendações qualitativas.

## Estrutura

```text
.
├── app.py                 # rotas, cálculos, IA e acesso ao banco
├── requirements.txt       # bibliotecas Python
├── .env.example           # exemplo de configuração segura
├── database/banco.sql     # criação do banco e da tabela
├── templates/             # páginas HTML do Flask
│   ├── index.html
│   ├── avaliacao.html
│   ├── resultado.html
│   └── historico.html
└── static/
    ├── css/style.css
    └── js/script.js
```

## 1. Instalar o Python

Baixe o Python 3.10 ou mais recente em [python.org](https://www.python.org/downloads/). No Windows, marque **Add Python to PATH** durante a instalação. Confirme no terminal:

```bash
python --version
```

Em algumas distribuições Linux, o comando é `python3 --version`.

## 2. Preparar o projeto e instalar dependências

Abra um terminal dentro da pasta do projeto. É recomendado criar um ambiente virtual para separar as bibliotecas:

```bash
python -m venv .venv
```

Ative-o no Windows:

```bash
.venv\Scripts\activate
```

Ou no Linux/macOS:

```bash
source .venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## 3. Instalar e criar o banco MySQL

Instale o MySQL Community Server. Durante a instalação, anote o usuário (normalmente `root`) e a senha. Inicie o serviço do MySQL e, no terminal, importe o arquivo SQL:

```bash
mysql -u root -p < database/banco.sql
```

Digite a senha quando solicitada. Esse comando cria o banco `socialdash` e a tabela `analises`. Também é possível abrir o arquivo `database/banco.sql` no MySQL Workbench e clicar no botão de executar (raio).

## 4. Configurar o arquivo `.env`

Copie o exemplo:

```bash
cp .env.example .env
```

No Windows (Prompt de Comando), use `copy .env.example .env`. Abra `.env` e informe os dados usados na instalação do MySQL:

```dotenv
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=sua_senha_do_mysql
MYSQL_DATABASE=socialdash
```

O `.env` está ignorado pelo Git, pois contém informações particulares. Nunca envie senhas ou chaves ao repositório.

## 5. Configurar a OpenAI (opcional)

Crie uma chave na plataforma da OpenAI e coloque-a **somente no `.env` do backend**:

```dotenv
OPENAI_API_KEY=sua_chave_aqui
OPENAI_MODEL=gpt-4o-mini
```

A chave nunca é enviada ao HTML ou JavaScript. Se ela não for informada, o site continua calculando e exibindo todas as notas e mostra a mensagem de que a análise por IA está indisponível.

## 6. Executar o Flask

Com o ambiente virtual ativado:

```bash
python app.py
```

Quando aparecer `Running on http://127.0.0.1:5000`, abra no navegador:

**http://127.0.0.1:5000**

Para encerrar o servidor, pressione `Ctrl + C` no terminal.

## Como as notas funcionam

As sete categorias somam 100 pontos. Presença de link e destaques, formatos, frequência, engajamento e respostas de identidade/acessibilidade são calculados diretamente em Python. A taxa de engajamento é `(curtidas médias + comentários médios) / seguidores × 100`. A IA não altera as notas: ela avalia bio e legendas e sugere melhorias e conteúdos.

A classificação final é: 90–100 Excelente; 80–89 Muito Bom; 70–79 Bom; 60–69 Regular; abaixo de 60 Necessita Melhorias.

## Solução de problemas

- **Histórico indisponível:** confirme se o MySQL está iniciado, se `banco.sql` foi importado e se usuário/senha no `.env` estão corretos.
- **IA indisponível:** configure `OPENAI_API_KEY`; as notas funcionam sem ela.
- **`python` não encontrado:** tente `python3` ou reinstale o Python marcando a opção de adicionar ao PATH.
- **Porta 5000 em uso:** encerre o outro servidor antes de executar novamente.

## Análise multimodal por Inteligência Artificial

A plataforma mantém o **Modo demonstração**, que usa o formulário de perfil e os cálculos didáticos já existentes. A página **Análise por IA** é um segundo modo: ela envia uma imagem, uma legenda e, opcionalmente, o público-alvo ao backend Flask. Somente o backend conversa com a OpenAI.

### Configurar a chave

Crie o arquivo `.env` na raiz (na mesma pasta de `app.py`):

```bash
cp .env.example .env
```

Edite o arquivo criado:

```dotenv
OPENAI_API_KEY=sua_chave_real_aqui
```

O `.env` já está no `.gitignore`. Não coloque a chave no HTML, JavaScript, commit ou captura de tela. O modelo multimodal padrão é `gpt-4o-mini`; se necessário, a variável opcional `OPENAI_MODEL` pode selecionar outro modelo compatível.

### Usar os dois modos

1. Execute `python app.py` e acesse `http://127.0.0.1:5000`.
2. Para o fluxo anterior, clique em **Modo demonstração**, preencha os dados do perfil e gere as notas calculadas.
3. Para a análise real, clique em **Análise por IA**.
4. Selecione uma imagem JPG, PNG ou WEBP de até 8 MB.
5. Cole a legenda e, se souber, descreva o público-alvo.
6. Clique em **Analisar com IA** e aguarde os cinco cards e a síntese.
7. Compare criticamente o resultado com sua própria leitura usando os botões de concordância.

A análise por IA não atribui nota e não deve ser tratada como diagnóstico definitivo. Ela organiza evidências observáveis nas dimensões clareza informacional, adequação ao público, comunicação visual, estratégia comunicacional e acessibilidade. O feedback humano fica preparado na interface para persistência futura, mas ainda não é salvo no banco.

### Endpoint da análise

`POST /api/analisar-publicacao` recebe `multipart/form-data` com:

- `imagem`: obrigatório, JPG, PNG ou WEBP, máximo de 8 MB;
- `legenda`: obrigatória, até 5.000 caracteres;
- `publico_alvo`: opcional, até 1.000 caracteres.

Em caso de sucesso, a rota devolve JSON estruturado. Em caso de arquivo inválido, chave ausente ou falha da API, devolve uma mensagem amigável no campo `erro`.
