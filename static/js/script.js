const formulario = document.querySelector("#form-avaliacao");

if (formulario) {
  formulario.addEventListener("submit", (evento) => {
    const totalAnalisado = Number(document.querySelector("#posts_analisados").value);
    const totalFormatos = [...document.querySelectorAll(".formato")]
      .reduce((soma, campo) => soma + Number(campo.value || 0), 0);
    const mensagem = document.querySelector("#erro-formatos");

    if (totalFormatos > totalAnalisado) {
      evento.preventDefault();
      mensagem.textContent = "A soma dos formatos não pode superar os posts analisados.";
      mensagem.scrollIntoView({ behavior: "smooth", block: "center" });
      return;
    }

    mensagem.textContent = "";
    const botao = document.querySelector("#botao-enviar");
    botao.disabled = true;
    botao.textContent = "Analisando...";
  });
}
