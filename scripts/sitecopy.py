"""Distinct entry points and original short guides. Pairs are PT-BR, EN."""

SITE = "https://danielhsec.github.io/VerificarSite/"
PAGES = {
    "": (
        "auto",
        ("Esse link é golpe?", "Is this link a scam?"),
        (
            "Confira o endereço e a mensagem antes de clicar. Consultar idade e DNS é opcional.",
            "Check the address and the message before you click. Age and DNS checks are optional.",
        ),
    ),
    "pix": (
        "pix",
        ("Quem vai receber o Pix?", "Who receives this Pix payment?"),
        (
            "Cole o código ou abra uma imagem de QR. Compare nome, chave e valor com o que aparece no banco.",
            "Paste the payment code or open a QR image. Compare the name, key and amount with your bank’s screen.",
        ),
    ),
    "boleto": (
        "boleto",
        ("Confira o boleto", "Check a Brazilian payment slip"),
        (
            "Cole a linha digitável para conferir os dígitos, valor e datas possíveis. Confirme o beneficiário no banco.",
            "Paste the digit line to check digits, amount and possible dates. Confirm the recipient with your bank.",
        ),
    ),
    "mensagem": (
        "message",
        ("Essa mensagem é golpe?", "Is this message a scam?"),
        (
            "Cole o SMS ou a conversa para reconhecer pedidos de dinheiro, pressão e links suspeitos. O texto fica no aparelho.",
            "Paste a conversation or SMS to check for pressure, payment requests and suspicious links. Text stays on your device.",
        ),
    ),
    "email": (
        "mail",
        ("Quem enviou o e-mail?", "Who sent the email?"),
        (
            "Abra um .eml ou cole os cabeçalhos. Compare remetente, resposta e autenticação. Anexos não são executados.",
            "Open an .eml file or paste headers to compare sender, reply address and authentication. Attachments never run.",
        ),
    ),
    "treino": (
        "quiz",
        ("Golpe ou legítimo?", "Scam or legitimate?"),
        (
            "Decida em 20 casos fictícios. Veja a explicação após cada resposta e compartilhe só a pontuação.",
            "Choose in 20 fictional cases, see immediate explanations and share only your score.",
        ),
    ),
}
CERT = "https://cartilha.cert.br/fasciculos/golpes-evite-fraudes/fasciculo-golpes-evite-fraudes-grafica.pdf"
BANK = "https://portal.febraban.org.br/DetalheAntifraude/2/pt-br"
GUIDES = {
    "parente": (
        ("Número novo na família", "A new number in the family"),
        (
            "O pedido de ajuda vem de um contato que diz ter perdido o telefone. A foto e o nome podem ter sido copiados.",
            "A contact says they lost a phone and need help. Names and profile photos can be copied.",
        ),
        (
            "Ligue para o número que você já usava. Se ninguém atender, procure outro familiar. Espere a confirmação antes de fazer qualquer Pix.",
            "Call the number you already had. If there is no answer, check with another relative. Wait for independent confirmation before paying.",
        ),
        CERT,
    ),
    "central": (
        ("Falsa central do banco", "Fake bank hotline"),
        (
            "Um aviso de compra desconhecida traz um telefone para contestação. A pessoa do outro lado pode pedir códigos ou acesso remoto.",
            "A purchase alert includes a number to dispute a charge. The caller may request codes or remote access.",
        ),
        (
            "Encerre a conversa e confira o extrato. Use outro aparelho para ligar para o número impresso no cartão. Se já revelou uma senha, peça o bloqueio.",
            "End the conversation and check your statement. Use another phone to call the number on your card. If you disclosed a password, ask the bank to block access.",
        ),
        BANK,
    ),
    "encomenda": (
        ("Taxa de encomenda", "Unexpected parcel fee"),
        (
            "Uma entrega real pode coincidir com uma mensagem falsa. Um número de rastreio no texto não identifica quem cobrou.",
            "A real delivery can coincide with a fake message. A tracking number does not identify the sender.",
        ),
        (
            "Abra o pedido na loja e use o aplicativo da transportadora. Confira se existe pendência para o mesmo objeto antes de pagar. Guarde o comprovante se já pagou.",
            "Open the order in the store and use the carrier’s app. Verify that the fee applies to the same parcel before paying. Keep the receipt if you paid.",
        ),
        CERT,
    ),
    "vaga": (
        ("Vaga que exige depósito", "A job that asks for a deposit"),
        (
            "Curtidas pagas e pequenos créditos iniciais podem ser usados para convencer você a depositar um valor maior.",
            "Paid likes or a small first payout can be used to persuade you to deposit a larger amount.",
        ),
        (
            "Procure a vaga na área de carreiras da empresa. Recuse cobranças para desbloquear tarefas ou retirar ganhos. Salve a conversa se houver prejuízo.",
            "Check the company’s own careers page. Refuse fees to unlock tasks or withdraw earnings. Keep the conversation if you lost money.",
        ),
        "https://www.procon.sp.gov.br/procon-sp-alerta-sobre-golpes/",
    ),
    "suporte": (
        ("Suporte pede acesso à tela", "Support requests screen access"),
        (
            "Quem controla a tela pode acompanhar códigos e aprovar operações. O nome de um aplicativo conhecido não identifica o atendente.",
            "Someone controlling the screen can read codes and approve transactions. A familiar app name cannot identify the technician.",
        ),
        (
            "Não instale o aplicativo sugerido. Se já concedeu acesso, desconecte o aparelho e procure seu banco usando outro dispositivo. Troque as senhas em um aparelho confiável.",
            "Do not install the suggested app. If you already allowed access, disconnect the device and contact your bank from another one. Change passwords on a trusted device.",
        ),
        BANK,
    ),
}
