"use strict";
// Fictional training cards, with an explicit ground truth and rationale.
const lessons = [
  [
    1,
    "Banco Sol pede sua senha por SMS para cancelar um Pix.",
    "Sol Bank requests your password by SMS to stop a Pix.",
    "Uma senha dá acesso à conta.",
    "A password grants account access.",
  ],
  [
    0,
    "Você abriu o app oficial e encontrou o recibo da compra que acabou de fazer.",
    "You opened the official app and found the receipt for your purchase.",
    "Você iniciou a consulta em canal conhecido.",
    "You initiated the check in a known channel.",
  ],
  [
    1,
    "Pague a taxa da encomenda em entrega.conta.test agora ou perca o pacote.",
    "Pay the parcel fee at delivery.account.test now or lose it.",
    "Pressão e cobrança fora do canal da transportadora.",
    "Pressure and a charge outside the carrier channel.",
  ],
  [
    1,
    "Um novo número diz ser sua filha e pede dinheiro em segredo.",
    "An unfamiliar number claims to be your daughter and asks for money in secret.",
    "Ligue para o número anterior.",
    "Call the previously known number.",
  ],
  [
    0,
    "O aviso do cartão pede apenas que você confira o extrato no aplicativo.",
    "A card notice only asks you to review the statement in the app.",
    "Sem links ou pedidos de dados. Abra o app por conta própria.",
    "No links or data requests. Open the app yourself.",
  ],
  [
    0,
    "O boleto veio do portal escolar que você abriu. Valor e beneficiário conferem no banco.",
    "You got the bill from the school portal. The bank shows the expected amount and recipient.",
    "A conferência independente é o ponto importante.",
    "Independent verification matters.",
  ],
  [
    1,
    "Uma loja quer acesso remoto ao celular para emitir um reembolso.",
    "A store wants remote phone access to issue a refund.",
    "Controle remoto pode expor contas bancárias.",
    "Remote control can expose banking apps.",
  ],
  [
    0,
    "Um colega compartilhou a pauta no espaço de trabalho habitual, sem pedir novo login.",
    "A colleague posted the agenda in your usual workspace without requesting another sign-in.",
    "Documento esperado no canal correto.",
    "Expected document in the usual channel.",
  ],
  [
    1,
    "Você ganhou um sorteio que não disputou. Pague o frete via Pix.",
    "You won a draw you never entered. Pay shipping via Pix.",
    "Prêmio inesperado exige pagamento antecipado.",
    "An unexpected prize requires advance payment.",
  ],
  [
    0,
    "Ao pedir um código no site conhecido, você recebe o SMS e não o compartilha.",
    "You requested a code on the familiar site and kept it private.",
    "A ação foi iniciada por você.",
    "You initiated the action.",
  ],
  [
    1,
    "O suporte pede o código de seis dígitos que chegou agora.",
    "Support requests the six-digit code you just received.",
    "O código pode aprovar um acesso indevido.",
    "The code could approve an unauthorized login.",
  ],
  [
    1,
    "O QR colado sobre o original da loja mostra um desconhecido no banco.",
    "A QR sticker covers the shop code. Your banking app shows a stranger.",
    "O recebedor diverge, mesmo com QR válido.",
    "The recipient differs despite a valid QR.",
  ],
  [
    0,
    "Você confirmou o nome do prestador e o Pix presencialmente antes de pagar.",
    "You confirmed the provider and Pix recipient in person before paying.",
    "A identidade foi conferida por outro meio.",
    "Identity was checked separately.",
  ],
  [
    1,
    "Uma vaga exige depósito para reservar a entrevista.",
    "A vacancy requires a deposit to schedule the interview.",
    "Cobrança antecipada para liberar uma oportunidade.",
    "An upfront fee unlocks an opportunity.",
  ],
  [
    0,
    "Sua operadora confirma uma alteração que você solicitou pelo canal oficial.",
    "Your carrier confirms a change you requested through its official channel.",
    "O aviso corresponde ao pedido anterior.",
    "The notice matches the earlier request.",
  ],
  [
    1,
    "Um investimento promete triplicar o saldo amanhã, sem risco.",
    "An investment promises triple returns by tomorrow without risk.",
    "Promessa de ganho garantido em prazo irreal.",
    "Guaranteed returns on an implausible schedule.",
  ],
  [
    0,
    "O aviso da biblioteca informa a data de devolução que consta no seu recibo.",
    "A library reminder matches the return date on your receipt.",
    "Informação esperada e verificável.",
    "Expected, verifiable information.",
  ],
  [
    1,
    "O falso gerente pede transferência para uma conta de proteção.",
    "A purported manager asks for a transfer to a protection account.",
    "Interrompa a ligação e fale com seu banco.",
    "Hang up and contact your bank.",
  ],
  [
    0,
    "A escola lembra a reunião já anotada na agenda, sem anexos nem links.",
    "The school reminds you of an existing appointment, with no links or attachments.",
    "O lembrete coincide com o registro anterior.",
    "The reminder matches your existing calendar.",
  ],
  [
    0,
    "Na agência você retira o comprovante do atendimento que acabou de solicitar.",
    "At the branch you receive a receipt for the service you just requested.",
    "Atendimento esperado e confirmado no local.",
    "The expected service was confirmed on site.",
  ],
];
const game = $("#game");
let index, points, choice;
function play() {
  const tr = (pt, en) => (lang === "pt" ? pt : en);
  const action = (id, text, fn) => {
    const b = node("button", text, "pick");
    b.id = id;
    b.onclick = fn;
    return b;
  };
  const quit = action("quit", tr("← Sair", "← Exit"), () => {
    if (demoOnly && root.dataset.tool === "quiz") {
      location.assign(new URL(lang === "en" ? "en/" : "./", home));
      return;
    }
    game.hidden = true;
    game.replaceChildren();
    $("#start").hidden = false;
    $("#train").focus();
  });
  const title = node("h1", $("#train").textContent);
  title.tabIndex = -1;
  game.replaceChildren(quit, title);
  if (index === lessons.length) {
    const result = node("textarea");
    result.readOnly = true;
    result.id = "points";
    result.value =
      points +
      "/20 · https://danielhsec.github.io/VerificarSite/" +
      (lang === "en" ? "en/" : "") +
      "treino/";
    result.onfocus = () => result.select();
    const label = node(
      "label",
      tr("Copie sua pontuação para compartilhar", "Copy your score to share"),
    );
    label.htmlFor = "points";
    game.append(label, result);
    title.focus();
    return;
  }
  const [answer, pt, en, why, whyEn] = lessons[index];
  game.append(
    node(
      "p",
      tr("Caso fictício", "Fictional case") + " · " + (index + 1) + "/20",
      "kicker",
    ),
    node("p", tr(pt, en), "advice"),
  );
  for (const v of [1, 0]) {
    const b = action(
      v ? "suspect" : "legit",
      v ? tr("Golpe", "Scam") : tr("Legítimo", "Legitimate"),
      () => {
        if (choice !== null) return;
        choice = v;
        if (v === answer) points++;
        play();
      },
    );
    b.disabled = choice !== null;
    game.append(b);
  }
  if (choice !== null) {
    const detail = node(
      "p",
      (choice === answer
        ? tr("Acertou. ", "Correct. ")
        : tr("Resposta incorreta. ", "Incorrect. ")) +
        (answer
          ? tr("Golpe. ", "Scam. ")
          : tr("Legítimo neste cenário. ", "Legitimate in this scenario. ")) +
        tr(why, whyEn),
    );
    detail.id = "why";
    detail.tabIndex = -1;
    game.append(
      detail,
      action("next", tr("Continuar →", "Continue →"), () => {
        choice = null;
        index++;
        play();
      }),
    );
    detail.focus();
  } else title.focus();
}
$("#train").onclick = () => {
  if (demoOnly && root.dataset.tool !== "quiz") {
    location.assign(new URL((lang === "en" ? "en/" : "") + "treino/", home));
    return;
  }
  index = points = 0;
  choice = null;
  $("#start").hidden = true;
  game.hidden = false;
  play();
};
$("#lang").addEventListener("click", () => {
  $("#train").textContent =
    lang === "pt" ? "Golpe ou legítimo?" : "Scam or legitimate?";
  if (!game.hidden) play();
});

if (root.dataset.tool === "quiz") $("#train").click();
