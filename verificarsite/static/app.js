document.querySelector("form").onsubmit = async event => {
  event.preventDefault();
  const out = document.querySelector("section");
  out.textContent = "Verificando…";
  try {
    const response = await fetch("/api/v1/analises", {
      method: "POST",headers: {"Content-Type":"application/json"},
      body: JSON.stringify({url: document.querySelector("input").value})
    });
    if (!response.ok) throw Error();
    const data = await response.json();
    out.textContent = data.label.pt + " · " + data.action.pt;
    for (const f of data.findings) {
      const p = document.createElement("p");
      p.textContent = f.title.pt + " · " + f.evidence.pt;
      out.append(p);
    }
  } catch {out.textContent = "Não foi possível verificar.";}
};
