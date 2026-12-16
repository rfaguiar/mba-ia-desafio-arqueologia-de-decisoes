"""Gates da entrega: evidências (hash/caminho), metadados das ADRs, relações e Mermaid.

Uso: python -I docs/adrs/_verificacao.py <repo> evid <arquivos...>   -> confere hashes e caminhos citados
     python -I docs/adrs/_verificacao.py <repo> adrs                 -> confere todas as ADRs (nome, numeração, data, status, seções, relações)
     python -I docs/adrs/_verificacao.py <repo> mermaid              -> confere arestas do Mermaid do índice x metadados
"""
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
CMD = sys.argv[2]

HASH_RE = re.compile(r"(?<![0-9a-zA-Z/._-])([0-9a-f]{7,40})(?![0-9a-zA-Z])")
TICK_RE = re.compile(r"`([^`\n]+)`")
STATUS = {"Proposed", "Accepted", "Rejected", "Deprecated", "Superseded"}
REL_KINDS = ["superseded by", "supersedes", "amended by", "amends", "depends on", "relates to"]


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, encoding="utf-8")


def hashes(text):
    out = set()
    for h in HASH_RE.findall(text):
        if re.search(r"[a-f]", h) and re.search(r"[0-9]", h):
            out.add(h)
    return out


def paths(text):
    out = set()
    for t in TICK_RE.findall(text):
        t = t.strip()
        if " " in t or t.startswith(("/", "http", "-")) or any(c in t for c in "*<>{}$=:?"):
            continue
        if "/" in t or re.search(r"\.(php|md|yml|yaml|json|xml|sh|conf|ini|sql|puml|lock)$", t):
            out.add(t.rstrip("/"))
    return out


def check_evid(files):
    erros = 0
    for f in files:
        text = Path(f).read_text(encoding="utf-8")
        for h in sorted(hashes(text)):
            if git("cat-file", "-e", h + "^{commit}").returncode != 0:
                print(f"[HASH INVALIDO] {f}: {h}")
                erros += 1
        for p in sorted(paths(text)):
            proprio = p.startswith(("docs/adrs/", "docs/c4/")) or p in ("docs/HLD.md", "README.md")
            if proprio and (REPO / p).exists():
                continue  # arquivo da própria entrega: conferido de novo na main após o merge
            r = git("log", "main", "--oneline", "-1", "--", p)
            if r.returncode != 0 or not r.stdout.strip():
                print(f"[CAMINHO SEM HISTORICO] {f}: {p}")
                erros += 1
    return erros


def commit_dates(hs):
    ds = set()
    for h in hs:
        r = git("log", "-1", "--format=%ad", "--date=short", h)
        if r.returncode == 0:
            ds.add(r.stdout.strip())
    return ds


def parse_adr(path):
    text = path.read_text(encoding="utf-8")
    meta = {}
    for key in ["Status", "Data"]:
        m = re.search(rf"^\s*[-*]\s*\**{key}\**\s*:\s*\**\s*([^\n*]+)", text, re.M)
        meta[key] = m.group(1).strip() if m else None
    rels = []
    m = re.search(r"^\s*[-*]\s*\**Relações\**\s*:(.*?)(?=^\s*[-*]\s*\**[A-ZÁ-Ú][a-zá-ú]+\**\s*:|^#)", text, re.M | re.S)
    if m:
        block = m.group(1)
        for kind in REL_KINDS:
            for mm in re.finditer(rf"{kind}\s*\[?ADR-(\d{{3}})", block):
                rels.append((kind, mm.group(1)))
            block = re.sub(rf"{kind}\s*\[?ADR-\d{{3}}", "", block)
    return text, meta, rels


def check_adrs(subset=None):
    erros = 0
    adr_dir = REPO / "docs" / "adrs"
    files = sorted(adr_dir.glob("ADR-*.md"))
    full = subset is None
    nome_re = re.compile(r"^ADR-(\d{3})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
    nums, datas, info = [], [], {}
    for f in files:
        m = nome_re.match(f.name)
        if not m:
            print(f"[NOME] {f.name}")
            erros += 1
            continue
        n = m.group(1)
        text, meta, rels = parse_adr(f)
        info[n] = (f, text, meta, rels)
        nums.append(int(n))
        if meta["Status"] not in STATUS:
            print(f"[STATUS] {f.name}: {meta['Status']}")
            erros += 1
        d = meta["Data"]
        if not d or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
            print(f"[DATA FORMATO] {f.name}: {d}")
            erros += 1
        else:
            datas.append((int(n), d))
            citadas = commit_dates(hashes(text)) | set(re.findall(r"\d{4}-\d{2}-\d{2}", text.split("## Evid")[-1]))
            if d not in citadas:
                print(f"[DATA NAO CITADA] {f.name}: {d} nao e data de commit/rastro citado nas Evidencias")
                erros += 1
        for sec in ["## Contexto", "## Opções consideradas", "## Decisão", "## Consequências", "Positivas", "Negativas", "## Evidências"]:
            if sec not in text:
                print(f"[SECAO] {f.name}: falta '{sec}'")
                erros += 1
        if not hashes(text):
            print(f"[SEM HASH] {f.name}")
            erros += 1
        if not paths(text):
            print(f"[SEM CAMINHO] {f.name}")
            erros += 1
        for kind, alvo in rels:
            if not list(adr_dir.glob(f"ADR-{alvo}-*.md")):
                print(f"[REL ALVO INEXISTENTE] {f.name}: {kind} ADR-{alvo}")
                erros += 1
        for link in re.findall(r"\]\((ADR-[^)#]+\.md)", text):
            if not (adr_dir / link).exists():
                print(f"[LINK QUEBRADO] {f.name}: {link}")
                erros += 1
    if full and not (8 <= len(nums) <= 16):
        print(f"[QUANTIDADE] {len(nums)} ADRs (esperado 8..16)")
        erros += 1
    if full and sorted(nums) != list(range(1, len(nums) + 1)):
        print(f"[NUMERACAO] {sorted(nums)}")
        erros += 1
    ds = [d for _, d in sorted(datas)]
    if ds != sorted(ds):
        print(f"[ORDEM DE DATA] {ds}")
        erros += 1
    inversa = {"supersedes": "superseded by", "superseded by": "supersedes", "amends": "amended by", "amended by": "amends"}
    for n, (f, text, meta, rels) in info.items():
        for kind, alvo in rels:
            if kind in inversa:
                if alvo not in info or (inversa[kind], n) not in info[alvo][3]:
                    print(f"[RELACAO UNILATERAL] ADR-{n} {kind} ADR-{alvo} sem '{inversa[kind]} ADR-{n}' do outro lado")
                    erros += 1
            if kind == "superseded by" and meta["Status"] != "Superseded":
                print(f"[STATUS SUPERSEDED] ADR-{n} e substituida mas status={meta['Status']}")
                erros += 1
        if meta["Status"] == "Superseded" and not any(k == "superseded by" for k, _ in rels):
            print(f"[SUPERSEDED SEM SUCESSORA] ADR-{n}")
            erros += 1
    alvo_files = [str(i[0]) for i in info.values()] if full else [str(adr_dir / Path(x).name) for x in subset]
    erros += check_evid(alvo_files)
    print(f"{len(nums)} ADRs; datas: {ds}")
    return erros, info


def pares_metadados(info):
    pares = set()
    for n, (_, _, _, rels) in info.items():
        for _, alvo in rels:
            pares.add(frozenset((n, alvo)))
    return pares


def check_mermaid():
    erros, info = check_adrs()
    idx = (REPO / "docs" / "adrs" / "README.md").read_text(encoding="utf-8")
    m = re.search(r"```mermaid\n(.*?)```", idx, re.S)
    if not m:
        print("[MERMAID] bloco ausente")
        return erros + 1
    arestas = set()
    for a, b in re.findall(r"ADR(\d{3})\b[^\n]*?(?:-->|-\.->|==>|---)(?:\|[^|]*\|)?\s*ADR(\d{3})\b", m.group(1)):
        arestas.add(frozenset((a, b)))
    meta = pares_metadados(info)
    for p in sorted(meta - arestas, key=sorted):
        print(f"[MERMAID FALTA] {sorted(p)}")
        erros += 1
    for p in sorted(arestas - meta, key=sorted):
        print(f"[MERMAID SOBRA] {sorted(p)}")
        erros += 1
    for n, (f, _, meta_, _) in info.items():
        if f.name not in idx:
            print(f"[INDICE SEM LINK] {f.name}")
            erros += 1
    print(f"mermaid: {len(arestas)} arestas; metadados: {len(meta)} pares")
    return erros


if CMD == "evid":
    e = check_evid(sys.argv[3:])
elif CMD == "adrs":
    e, _ = check_adrs()
elif CMD == "adr":
    e, _ = check_adrs(sys.argv[3:])
elif CMD == "mermaid":
    e = check_mermaid()
else:
    sys.exit("comando desconhecido")
print("GATE OK" if e == 0 else f"GATE FALHOU: {e} problema(s)")
sys.exit(1 if e else 0)
