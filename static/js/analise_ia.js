const formularioIa = document.querySelector("#form-analise-ia");
const campoImagem = document.querySelector("#imagem-publicacao");
const resultadoIa = document.querySelector("#resultado-ia");
const carregandoIa = document.querySelector("#carregando-ia");
const mensagemIa = document.querySelector("#mensagem-ia");
const botaoIa = document.querySelector("#botao-analisar-ia");

const dimensoes = {
  clareza_informacional: "Clareza informacional",
  adequacao_publico: "Adequação ao público",
  comunicacao_visual: "Comunicação visual",
  estrategia_comunicacional: "Estratégia comunicacional",
  acessibilidade: "Acessibilidade",
};

function criarLista(titulo, itens) {
  const secao = document.createElement("section");
  const cabecalho = document.createElement("h4");
  cabecalho.textContent = titulo;
  secao.appendChild(cabecalho);
  const lista = document.createElement("ul");
  (itens || []).forEach((item) => {
    const linha = document.createElement("li");
    linha.textContent = item;
    lista.appendChild(linha);
  });
  secao.appendChild(lista);
  return secao;
}

function criarTexto(titulo, texto) {
  const secao = document.createElement("section");
  const cabecalho = document.createElement("h4");
  const paragrafo = document.createElement("p");
  cabecalho.textContent = titulo;
  paragrafo.textContent = texto || "Não informado pela análise.";
  secao.append(cabecalho, paragrafo);
  return secao;
}

function mostrarResultado(analise) {
  const recipiente = document.querySelector("#cards-dimensoes");
  recipiente.replaceChildren();
  Object.entries(dimensoes).forEach(([chave, titulo]) => {
    const dados = analise[chave];
    const card = document.createElement("article");
    card.className = "card-dimensao";
    const topo = document.createElement("div");
    topo.className = "card-dimensao-topo";
    const nome = document.createElement("h3");
    nome.textContent = titulo;
    const confianca = document.createElement("span");
    confianca.textContent = `Confiança ${dados.confianca}`;
    confianca.className = `confianca confianca-${dados.confianca}`;
    topo.append(nome, confianca);
    card.append(
      topo,
      criarLista("Evidências encontradas", dados.evidencias),
      criarTexto("Interpretação da IA", dados.interpretacao),
      criarLista("Pontos positivos", dados.pontos_positivos),
      criarLista("O que pode melhorar", dados.pontos_melhoria),
      criarTexto("Recomendação", dados.recomendacao),
    );
    recipiente.appendChild(card);
  });

  const sintese = analise.sintese;
  const cardSintese = document.querySelector("#card-sintese");
  cardSintese.replaceChildren();
  const titulo = document.createElement("h2");
  titulo.textContent = "Síntese da análise";
  cardSintese.append(
    titulo,
    criarLista("Principais pontos positivos", sintese.pontos_positivos),
    criarLista("Principais pontos de atenção", sintese.pontos_atencao),
    criarLista("Três recomendações prioritárias", sintese.recomendacoes_prioritarias),
    criarLista("Limitações da análise", sintese.limitacoes),
  );
  resultadoIa.hidden = false;
  resultadoIa.scrollIntoView({ behavior: "smooth", block: "start" });
}

campoImagem.addEventListener("change", () => {
  const arquivo = campoImagem.files[0];
  if (!arquivo) return;
  document.querySelector("#nome-arquivo").textContent = arquivo.name;
  const preview = document.querySelector("#preview-imagem");
  document.querySelector("#imagem-selecionada").src = URL.createObjectURL(arquivo);
  preview.hidden = false;
});

formularioIa.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  mensagemIa.hidden = true;
  resultadoIa.hidden = true;
  carregandoIa.hidden = false;
  botaoIa.disabled = true;
  try {
    const resposta = await fetch("/api/analisar-publicacao", {
      method: "POST",
      body: new FormData(formularioIa),
    });
    const dados = await resposta.json();
    if (!resposta.ok) throw new Error(dados.erro || "Não foi possível concluir a análise.");
    mostrarResultado(dados);
  } catch (erro) {
    mensagemIa.textContent = erro.message;
    mensagemIa.hidden = false;
    mensagemIa.scrollIntoView({ behavior: "smooth" });
  } finally {
    carregandoIa.hidden = true;
    botaoIa.disabled = false;
  }
});

document.querySelectorAll("[data-feedback]").forEach((botao) => {
  botao.addEventListener("click", () => {
    const discordou = botao.dataset.feedback === "discordo";
    document.querySelector("#detalhe-feedback").hidden = !discordou;
    const confirmacao = document.querySelector("#feedback-confirmacao");
    if (!discordou) {
      confirmacao.textContent = "Reflexão registrada nesta sessão. O armazenamento poderá ser conectado futuramente.";
      confirmacao.hidden = false;
    }
  });
});

document.querySelector("#salvar-feedback").addEventListener("click", () => {
  const texto = document.querySelector("#texto-feedback").value.trim();
  const confirmacao = document.querySelector("#feedback-confirmacao");
  confirmacao.textContent = texto
    ? "Sua reflexão foi registrada nesta sessão para futura comparação com a IA."
    : "Explique brevemente sua leitura antes de registrar.";
  confirmacao.hidden = false;
});
