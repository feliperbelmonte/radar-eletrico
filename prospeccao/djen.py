#!/usr/bin/env python3
"""Escritórios de advocacia que atuam em processos com questão técnica elétrica (trilha "pericia").

Decisão do Felipe (02/12/2026): a perícia só vai para escritórios que atuam na área técnica dele —
consumidor x Copel (danos elétricos, oscilação, TOI, solar), cível/incêndio (curto-circuito, choque),
seguros (regresso — aparecem nas mesmas ações de danos elétricos) e trabalhista (NR-10, eletricidade).

Fonte: Diário de Justiça Eletrônico Nacional (comunicaapi.pje.jus.br), que lista os advogados de cada
publicação. O CNJ bloqueia o GitHub Actions (HTTP 403), então a coleta roda no Chrome do Felipe com
prospeccao/djen.js e o resultado (linhas "area;termo;processos;ultimaData;NOME|NOME") vem para cá.

  importar → mesma saída do casar, a partir de linhas já casadas no navegador (carga inicial de 6 meses).
  casar  → cruza as linhas com os escritórios da trilha perícia do painel e monta os documentos da
           coleção "pericia_alvo" (um por CNPJ, com a evidência). O envio.py só manda perícia para quem
           está nessa coleção.

Uso:
  python prospeccao/djen.py casar    --painel index.html --linhas djen.txt --alvos DIR --saida DIR [--agora ISO]
  python prospeccao/djen.py importar --painel index.html --resultado casados.txt --alvos DIR --saida DIR
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from envio import BRT, ler_colecao, ler_painel  # noqa: E402

# Palavras do nome do escritório que não identificam ninguém.
GENERICAS = {
    "sociedade", "individual", "advocacia", "advogados", "advogado", "advogadas", "associados", "associadas",
    "consultoria", "juridica", "juridico", "juridicos", "escritorio", "assessoria", "servicos", "ltda", "eireli",
    "epp", "simples", "unipessoal", "limitada", "curitiba", "parana", "brasil", "group", "law", "legal",
    "partners", "cia", "the", "and", "dos", "das", "del", "san", "sao", "santa", "empresarial", "tributaria",
    "trabalhista", "civil", "direito", "advocacias",
}
# Sobrenomes muito comuns: sozinhos não bastam para dizer que o escritório é o do advogado.
COMUNS = {
    "silva", "santos", "oliveira", "souza", "sousa", "costa", "pereira", "ferreira", "almeida", "lima", "carvalho",
    "gomes", "ribeiro", "martins", "rodrigues", "alves", "correia", "correa", "rocha", "barbosa", "mendes", "nunes",
    "moraes", "morais", "castro", "araujo", "cardoso", "teixeira", "machado", "freitas", "campos", "dias", "vieira",
    "lopes", "monteiro", "moreira", "ramos", "reis", "nascimento", "fernandes", "andrade", "batista", "pinto",
    "mello", "melo", "cunha", "prado", "coelho", "cavalcanti", "farias", "santana", "marques", "borges", "miranda",
    "franco", "bueno", "cruz", "duarte", "medeiros", "rezende", "resende", "barros", "fonseca", "pires", "guimaraes",
    "lobo", "maia", "leite", "macedo", "azevedo", "brito", "tavares", "rosa", "camargo", "muller", "schmidt",
    "pinheiro", "diniz", "ribas", "carmo", "terra", "vicente", "motta", "garcia", "goncalves", "fagundes", "nogueira",
    "siqueira", "moura", "xavier", "soares", "neves", "filho", "junior", "neto", "sobrinho",
}
# Primeiros nomes comuns: "Sergio Souza" ou "Paula Souza" não identificam um advogado só.
PRIMEIROS = {
    "ana", "maria", "joao", "jose", "carlos", "luiz", "luis", "paulo", "paula", "pedro", "marcos", "marco", "sergio",
    "antonio", "francisco", "fernando", "fernanda", "ricardo", "rodrigo", "marcelo", "rafael", "lucas", "gabriel",
    "felipe", "daniel", "daniela", "andre", "eduardo", "gustavo", "bruno", "thiago", "tiago", "diego", "leonardo",
    "juliana", "juliano", "julio", "mariana", "patricia", "camila", "amanda", "bianca", "carla", "claudia", "adriana",
    "adriano", "alexandre", "alex", "fabio", "fabiana", "renato", "roberto", "roberta", "jorge", "mauricio", "marcia",
    "sandra", "silvia", "vanessa", "aline", "beatriz", "larissa", "leticia", "luciana", "luciano", "vinicius", "victor",
    "vitor", "guilherme", "henrique", "caio", "igor", "raquel", "renata", "simone", "tatiane", "karine", "karla",
}


def so_sobrenomes(cand: dict) -> bool:
    """Escritório cujo nome é feito de sobrenomes de sócios ("Salata & Wippel"), não o nome de uma pessoa."""
    toks = cand["tokens"]
    return not cand.get("individual") and bool(toks) and toks[0] not in PRIMEIROS


def raro(t: str) -> bool:
    return len(t) >= 4 and t not in COMUNS and t not in PRIMEIROS


def norm(txt: str) -> str:
    t = unicodedata.normalize("NFD", txt or "")
    t = "".join(c for c in t if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", t)).strip()


def tokens_do_escritorio(razao: str) -> list[str]:
    out = []
    for p in norm(razao).split():
        if len(p) < 3 or p in GENERICAS:
            continue
        if len(p) >= 5 and any(g.startswith(p) for g in GENERICAS):  # nome cortado no cadastro ("Associad")
            continue
        if p not in out:
            out.append(p)
    return out


def ler_linhas(arq: Path) -> list[dict]:
    grupos = []
    for linha in arq.read_text(encoding="utf-8").splitlines():
        partes = linha.strip().split(";")
        if len(partes) < 5 or not partes[4]:
            continue
        nomes = [norm(n) for n in partes[4].split("|") if norm(n)]
        try:
            proc = int(partes[2])
        except ValueError:
            proc = 1
        grupos.append({"areas": [a for a in partes[0].split(",") if a], "termos": [t for t in partes[1].split(",") if t],
                       "processos": proc, "ultima": partes[3], "nomes": nomes})
    return grupos


def casa(cand: dict, grupo: dict) -> tuple[str, list[str]] | None:
    """Se o escritório aparece entre os advogados da publicação: (como casou, advogados usados)."""
    nomes = grupo["nomes"]
    socios = {norm(s) for s in cand.get("socios") or []}
    achados = [n for n in nomes if n in socios]
    if achados:
        return "sócio", achados
    toks = cand["tokens"]
    if len(toks) >= 2:
        if len(toks) == 2 and not any(raro(t) for t in toks):
            return None  # "Oliveira Lima", "Paula Souza": nomes comuns demais para afirmar que é o mesmo escritório
        for n in nomes:  # o nome do escritório é o nome de um advogado (sociedade individual)
            if set(toks) <= set(n.split()):
                return "nome", [n]
        if not so_sobrenomes(cand):
            return None
        usados = [n for n in nomes if set(n.split()) & set(toks)]
        if set(toks) <= {p for n in usados for p in n.split()} and any(raro(t) for t in toks):
            return "sobrenomes", usados  # sócios do nome aparecem juntos na mesma publicação
    elif len(toks) == 1:
        t = toks[0]
        if len(t) >= 5 and raro(t):
            usados = [n for n in nomes if n.split()[-1] == t]
            if usados:
                return "sobrenome", usados
    return None


def casar(leads: list[dict], grupos: list[dict]) -> dict[str, dict]:
    cands = []
    for l in leads:
        if l.get("trilha") != "pericia":
            continue
        cands.append({"cnpj": l["cnpj"], "empresa": l.get("empresa", ""), "socios": l.get("socios") or [],
                      "tokens": tokens_do_escritorio(l.get("razao") or l.get("empresa") or ""),
                      "individual": "individual" in norm(l.get("razao") or l.get("empresa") or "")})
    indice: dict[str, list[dict]] = {}
    for c in cands:
        for t in set(c["tokens"]) | {p for s in c["socios"] for p in norm(s).split()[-1:]}:
            indice.setdefault(t, []).append(c)
    achados: dict[str, dict] = {}
    for g in grupos:
        palavras = {p for n in g["nomes"] for p in n.split()}
        vistos = set()
        for p in palavras:
            for c in indice.get(p, []):
                if c["cnpj"] in vistos:
                    continue
                vistos.add(c["cnpj"])
                r = casa(c, g)
                if not r:
                    continue
                via, advs = r
                a = achados.setdefault(c["cnpj"], {"empresa": c["empresa"], "areas": set(), "termos": set(),
                                                   "processos": 0, "ultimaPublicacao": "", "via": via, "advogados": set()})
                a["areas"].update(g["areas"])
                a["termos"].update(g["termos"])
                a["processos"] += g["processos"]
                a["ultimaPublicacao"] = max(a["ultimaPublicacao"], g["ultima"])
                a["advogados"].update(x.title() for x in advs)
                if via in ("sócio", "nome"):
                    a["via"] = via
    return achados


def valido(cand_tokens: list[str], via: str, individual: bool = False) -> bool:
    """Mesma régua do casa(), olhando só o nome do escritório (para resultados casados no navegador)."""
    if via == "sócio":
        return True
    if via == "sobrenomes" and not so_sobrenomes({"tokens": cand_tokens, "individual": individual}):
        return False
    if len(cand_tokens) == 1:
        return len(cand_tokens[0]) >= 5 and raro(cand_tokens[0])
    return len(cand_tokens) >= 3 or any(raro(t) for t in cand_tokens)


def ler_resultado(arq: Path, leads: list[dict]) -> dict[str, dict]:
    """Linhas já casadas no navegador: cnpj;via;areas;termos;processos;ultima;ADV|ADV."""
    por_cnpj = {l["cnpj"]: l for l in leads if l.get("trilha") == "pericia"}
    achados = {}
    for linha in arq.read_text(encoding="utf-8").splitlines():
        p = linha.strip().split(";")
        if len(p) < 7 or p[0] not in por_cnpj:
            continue
        l = por_cnpj[p[0]]
        razao = l.get("razao") or l.get("empresa") or ""
        if not valido(tokens_do_escritorio(razao), p[1], "individual" in norm(razao)):
            continue
        achados[p[0]] = {"empresa": l.get("empresa", ""), "areas": {x for x in p[2].split(",") if x},
                         "termos": {x for x in p[3].split(",") if x}, "processos": int(p[4] or 0),
                         "ultimaPublicacao": p[5], "via": p[1], "advogados": {x.title() for x in p[6].split("|") if x}}
    return achados


def cmd_casar(a) -> int:
    leads, _ = ler_painel(a.painel)
    achados = ler_resultado(a.resultado, leads) if a.cmd == "importar" else casar(leads, ler_linhas(a.linhas))
    atuais = ler_colecao(a.alvos)
    agora = (datetime.fromisoformat(a.agora) if a.agora else datetime.now(BRT)).isoformat(timespec="seconds")
    a.saida.mkdir(parents=True, exist_ok=True)
    writes, novos = [], 0
    for cnpj, x in sorted(achados.items()):
        velho = atuais.get(cnpj) or {}
        doc = {
            "empresa": x["empresa"],
            "areas": sorted(set(velho.get("areas", [])) | x["areas"]),
            "termos": sorted(set(velho.get("termos", [])) | x["termos"]),
            "processos": max(int(velho.get("processos", 0) or 0), x["processos"]),
            "ultimaPublicacao": max(velho.get("ultimaPublicacao", ""), x["ultimaPublicacao"]),
            "via": velho.get("via") if velho.get("via") in ("sócio", "nome") else x["via"],
            "advogados": sorted(set(velho.get("advogados", [])) | x["advogados"])[:5],
            "fonte": "DJEN",
            "atualizadoEm": agora,
        }
        if velho and all(velho.get(k) == doc[k] for k in ("areas", "termos", "processos", "ultimaPublicacao", "advogados")):
            continue
        arq = a.saida / f"{cnpj}.json"
        arq.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        w = {"op": "set", "collection": "pericia_alvo", "doc_id": cnpj, "file_path": str(arq.resolve())}
        if velho:
            w["existe"] = True  # pegar a versão com ArtifactData get antes de gravar
        else:
            novos += 1
        writes.append(w)
    lotes = []
    for i in range(0, len(writes), 50):
        p = a.saida / f"lote{i // 50 + 1}.json"
        p.write_text(json.dumps([{k: v for k, v in w.items() if k != "existe"} for w in writes[i:i + 50]], ensure_ascii=False), encoding="utf-8")
        lotes.append(str(p.resolve()))
    print(json.dumps({"escritorios_casados": len(achados), "novos": novos, "atualizados": len(writes) - novos,
                      "existentes_atualizar": [w["doc_id"] for w in writes if w.get("existe")], "lotes": lotes},
                     ensure_ascii=False))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("casar")
    c.add_argument("--painel", type=Path, required=True)
    c.add_argument("--linhas", type=Path, required=True)
    c.add_argument("--alvos", type=Path)
    c.add_argument("--saida", type=Path, required=True)
    c.add_argument("--agora")
    i = sub.add_parser("importar", help="linhas já casadas no navegador (carga inicial)")
    i.add_argument("--painel", type=Path, required=True)
    i.add_argument("--resultado", type=Path, required=True)
    i.add_argument("--alvos", type=Path)
    i.add_argument("--saida", type=Path, required=True)
    i.add_argument("--agora")
    a = p.parse_args(argv)
    return cmd_casar(a)


if __name__ == "__main__":
    sys.exit(main())
