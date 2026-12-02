import re, sys
CIR = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫"
def bold_term(body):
    body = body.replace("**", "")
    m = re.match(r"^([^：。；]{1,40})：", body)
    if m and body.count("*") % 2 == 0 or (m and True):
        h = m.group(1).replace("*", "") if m else None
        return "**" + h + "**" + body[len(m.group(1)):]
    m = re.match(r"^(“[^”]{1,30}”)", body)
    if m:
        return "**" + m.group(1).replace("*", "") + "**" + body[len(m.group(1)):]
    return body
def fix_bullet(line):
    m0 = re.match(r"^    - ([%s]) (.*)$" % CIR, line)
    if m0:
        return ["    - " + m0.group(1) + " " + bold_term(m0.group(2))]
    if not line.startswith("- ") or sum(line.count(c) for c in CIR) < 2: return [line]
    m = re.match(r"^(- \*\*[^*]+\*\*[：:])\s*(.*)$", line)
    if not m: return [line]
    head, rest = m.groups()
    parts = re.split(r"(?=[%s])" % CIR, rest)
    out = [head]
    for p in parts:
        p = p.strip()
        if not p: continue
        if p[0] not in CIR:
            out[0] += p; continue
        out.append("    - " + p[0] + " " + bold_term(p[1:].lstrip()))
    return out
for f in sys.argv[1:]:
    txt = open(f, encoding="utf-8").read().split("\n")
    res = []; incm = False
    for l in txt:
        if l.startswith(":::commentary"): incm = True
        elif l.startswith(":::"): incm = False
        res.extend(fix_bullet(l) if incm else [l])
    open(f, "w", encoding="utf-8", newline="\n").write("\n".join(res))
