// Coleta no Diário de Justiça Eletrônico Nacional (comunicaapi.pje.jus.br) — roda no Chrome do Felipe,
// numa aba aberta em https://comunicaapi.pje.jus.br/api/v1/comunicacao (o CNJ bloqueia o GitHub Actions).
// Limite da API: 20 consultas por minuto (cabeçalho x-ratelimit-limit) → 3,1 s entre páginas.
// HTTP 500 numa consulta sem resultado no período é tratado como vazio.
// Uso (javascript_tool, uma chamada por período curto, <= ~35 s):
//   window.__DJEN_DESDE='2026-11-01'; window.__DJEN_ATE='2026-11-30';  <cole este arquivo>
// Sem IIFE: o javascript_tool usa await no nível de cima e devolve a última expressão.
// Acumula em window.__D (sobrevive entre chamadas enquanto a aba não navegar) e devolve um resumo.
// Para ler o resultado: window.__djenTexto() → escreve as linhas no body; leia com get_page_text.
// Linha: area;termo;processos;ultimaData;NOME A|NOME B   (advogados que aparecem juntos na publicação)
{
  const CONSULTAS = [
    ["TJPR", "consumidor", "danos elétricos"], ["TJPR", "consumidor", "oscilação de energia"],
    ["TJPR", "consumidor", "descarga elétrica"], ["TJPR", "consumidor", "termo de ocorrência e inspeção"],
    ["TJPR", "consumidor", "fotovoltaico"], ["TJPR", "civel", "curto-circuito"],
    ["TJPR", "civel", "choque elétrico"], ["TJPR", "civel", "sobretensão"],
    ["TRT9", "trabalhista", "eletricidade"], ["TRT9", "trabalhista", "choque elétrico"],
    ["TRT9", "trabalhista", "sistema elétrico de potência"], ["TRT9", "trabalhista", "NR-10"],
  ];
  const norm = (s) => (s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toUpperCase()
    .replace(/[^A-Z ]/g, " ").replace(/\s+/g, " ").trim();
  window.__D = window.__D || {};
  window.__DJEN_FEITO = window.__DJEN_FEITO || {};
  const desde = window.__DJEN_DESDE, ate = window.__DJEN_ATE, t0 = Date.now();
  let lidas = 0, erros = 0, pendente = false;
  for (const [trib, area, termo] of CONSULTAS) {
    const chave = `${trib}|${termo}|${desde}|${ate}`;
    if (window.__DJEN_FEITO[chave]) continue;
    for (let pag = 1; pag <= 30; pag++) {
      if (Date.now() - t0 > 30000) { pendente = true; break; }
      const q = new URLSearchParams({ siglaTribunal: trib, texto: termo, dataDisponibilizacaoInicio: desde,
        dataDisponibilizacaoFim: ate, itensPorPagina: "100", pagina: String(pag) });
      let j = null;
      for (let tent = 0; tent < 3 && !j; tent++) {
        try { const r = await fetch(`/api/v1/comunicacao?${q}`); if (r.ok) j = await r.json(); else if (r.status === 500) j = { items: [] }; else await new Promise((s) => setTimeout(s, 2000)); }
        catch (e) { await new Promise((s) => setTimeout(s, 2000)); }
      }
      if (!j) { erros++; break; }
      for (const it of j.items || []) {
        lidas++;
        const nomes = [...new Set((it.destinatarioadvogados || []).map((a) => norm(a.advogado && a.advogado.nome)).filter(Boolean))].sort();
        if (!nomes.length) continue;
        const k = nomes.join("|");
        const d = (window.__D[k] = window.__D[k] || { a: {}, t: {}, p: {}, u: "" });
        d.a[area] = 1; d.t[termo] = 1; d.p[it.numero_processo || it.id] = 1;
        const dt = String(it.data_disponibilizacao || "").slice(0, 10);
        if (dt > d.u) d.u = dt;
      }
      if ((j.items || []).length < 100) { window.__DJEN_FEITO[chave] = 1; break; }
      await new Promise((s) => setTimeout(s, 3100));
    }
    if (pendente) break;
  }
  window.__djenTexto = () => {
    const linhas = Object.entries(window.__D).map(([k, d]) =>
      `${Object.keys(d.a).join(",")};${Object.keys(d.t).join(",")};${Object.keys(d.p).length};${d.u};${k}`);
    document.body.innerText = linhas.join("\n");
    return linhas.length;
  };
  window.__DJEN_RES = `${desde}..${ate}: ${lidas} publicações lidas, ${erros} erros, ${Object.keys(window.__D).length} grupos de advogados` +
    (pendente ? " — PENDENTE: rode de novo o mesmo período" : " — período completo");
}
window.__DJEN_RES;
