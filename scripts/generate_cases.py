"""Gera 7 casos novos por semana e os acrescenta ao fim de cases.json (só biblioteca padrão)."""
import json, os, pathlib, random, sys, unicodedata, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
N = 7

def norm(s):
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()

def call(prompt):
    body = json.dumps({"model": MODEL, "max_tokens": 8000,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, headers={
        "content-type": "application/json",
        "x-api-key": os.environ["ANTHROPIC_API_KEY"],
        "anthropic-version": "2023-06-01"})
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.load(r)
    return "".join(b.get("text", "") for b in d["content"])

def parse(t):
    return json.loads(t[t.find("["):t.rfind("]") + 1])

def valid(c, wanted):
    if not isinstance(c, dict) or c.get("a") != wanted: return False
    i = c.get("i")
    if not (isinstance(i, list) and len(i) == 4 and all(isinstance(x, str) and x.strip() for x in i)): return False
    if not (isinstance(c.get("n"), str) and c["n"].strip()): return False
    # evita spoiler: o nome do diagnóstico não pode aparecer nas 3 primeiras etapas
    return all(norm(wanted) not in norm(x) for x in i[:3])

def main():
    db = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
    hyp = json.loads((ROOT / "hypotheses.json").read_text(encoding="utf-8"))["list"]
    used = [c["a"] for c in db["cases"]]
    pool = [h for h in hyp if h not in used]
    if len(pool) < N:  # banco esgotado: reaproveita, exceto os 60 mais recentes
        pool = [h for h in hyp if h not in used[-60:]]
    pending = random.sample(pool, N)
    example = json.dumps(db["cases"][0], ensure_ascii=False)
    got = {}
    for _ in range(3):
        todo = [d for d in pending if d not in got]
        if not todo: break
        prompt = (
            "Escreva casos clínicos realistas, em português do Brasil, para um jogo educativo de adivinhar o diagnóstico. "
            "Um caso para cada diagnóstico desta lista: " + json.dumps(todo, ensure_ascii=False) + ".\n"
            "Formato de cada caso: {\"a\": diagnóstico exatamente como na lista, \"i\": [4 textos], \"n\": comentário didático de 1 ou 2 frases}.\n"
            "Os 4 textos: (0) identificação anônima (idade, sexo, ocupação) + queixa principal e história da doença atual; "
            "(1) antecedentes patológicos, fisiológicos, familiares, hábitos e medicações em uso; "
            "(2) exame físico e exames complementares (laboratório, imagem) com valores numéricos plausíveis; "
            "(3) exame mais conclusivo (a dica final). Nunca cite o nome do diagnóstico nos textos 0, 1 e 2. "
            "Cada texto tem de 1 a 4 frases. Varie idade, sexo e cenário. Responda só com um array JSON, sem texto fora dele.\n"
            "Exemplo do formato e do nível de detalhe: " + example)
        try:
            for c in parse(call(prompt)):
                if c.get("a") in todo and valid(c, c.get("a")):
                    got[c["a"]] = {"a": c["a"], "i": [x.strip() for x in c["i"]], "n": c["n"].strip()}
        except Exception as e:
            print("tentativa falhou:", e, file=sys.stderr)
    if len(got) < N:
        sys.exit("Só %d de %d casos válidos; nada foi gravado." % (len(got), N))
    db["cases"] += [got[d] for d in pending]
    (ROOT / "cases.json").write_text(json.dumps(db, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Adicionados:", ", ".join(pending))

main()
