"""
Verso InDesign EPUB Extractor for 《绝对反冲》 (Absolute Recoil).
Automatically detects italic CSS classes from idGeneratedStyles.css,
preserves emphasis, cleanly separates body paragraphs from embedded
<div class="_idFootnotes">, merges multi-line verse/extract blocks,
drops trailing Part dividers (PN/PTT), and splits into balanced worker files.
"""
import argparse
import json
import os
import re
import zipfile
from lxml import html as lxml_html


def parse_italic_classes(css_text: str) -> set:
    italic_cls = set()
    for m in re.finditer(r"([^{]+)\{([^}]+)\}", css_text):
        sel, body = m.group(1), m.group(2)
        if re.search(r"font-style\s*:\s*italic", body, re.I):
            for cm in re.finditer(r"\.([A-Za-z0-9_-]+)", sel):
                italic_cls.add(cm.group(1))
    return italic_cls


def render_inline(el, italic_classes: set, fn_map: dict, is_footnote: bool = False) -> str:
    parts = []
    if el.text:
        parts.append(el.text)
    for child in el:
        tag = child.tag.lower() if isinstance(child.tag, str) else ""
        cls_list = (child.get("class") or "").split()
        if tag == "a" and "_idFootnoteLink" in cls_list:
            href = child.get("href", "")
            anchor = href.split("#")[-1] if "#" in href else ""
            num_txt = "".join(child.itertext()).strip()
            if anchor in fn_map:
                fn_num = fn_map[anchor]
            else:
                fn_num = int(re.sub(r"\D", "", num_txt)) if re.search(r"\d", num_txt) else len(fn_map) + 1
                fn_map[anchor] = fn_num
            parts.append(f"[FN{fn_num}]")
        elif tag == "a" and "_idFootnoteAnchor" in cls_list and is_footnote:
            # Skip leading footnote anchor number inside footnote body
            pass
        elif tag == "br":
            parts.append("\n")
        else:
            inner = render_inline(child, italic_classes, fn_map, is_footnote=is_footnote)
            is_ital = tag in ("i", "em") or any(c in italic_classes for c in cls_list)
            if is_ital and inner.strip():
                # Keep leading/trailing spaces outside asterisks
                m = re.match(r"^(\s*)(.*?)(\s*)$", inner, re.S)
                if m:
                    parts.append(f"{m.group(1)}*{m.group(2)}*{m.group(3)}")
                else:
                    parts.append(f"*{inner}*")
            else:
                parts.append(inner)
        if child.tail:
            parts.append(child.tail)
    txt = "".join(parts)
    # Clean adjacent italic spans like *foo* *bar* -> *foo bar* only when no punctuation? Keep safe: collapse ** -> ""
    txt = re.sub(r"\*\*(\s*)\*\*", r"\1", txt)
    return txt


def clean_ws(s: str, keep_newlines: bool = False) -> str:
    if keep_newlines:
        lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in s.splitlines()]
        return "\n".join(ln for ln in lines if ln)
    return re.sub(r"\s+", " ", s).strip()


def extract_unit(epub_path: str, spine_path: str, out_dir: str, split_chars: int = 24000):
    os.makedirs(out_dir, exist_ok=True)
    with zipfile.ZipFile(epub_path, "r") as z:
        css_files = [n for n in z.namelist() if n.endswith(".css")]
        italic_classes = set()
        for cf in css_files:
            italic_classes |= parse_italic_classes(z.read(cf).decode("utf-8", errors="replace"))
        raw = z.read(spine_path).decode("utf-8", errors="replace")

    doc = lxml_html.fromstring(raw.encode("utf-8"))

    # 1. Extract footnotes first so we know exact ID -> number mapping
    fn_map = {}
    footnotes = []
    fn_divs = doc.xpath('//div[contains(@class, "_idFootnote") and not(contains(@class, "_idFootnotes"))]')
    for idx, fdiv in enumerate(fn_divs, start=1):
        fid = fdiv.get("id", f"fn-{idx}")
        fn_map[fid] = idx
        ps = fdiv.xpath(".//p")
        fn_texts = []
        for p in ps:
            t = clean_ws(render_inline(p, italic_classes, fn_map, is_footnote=True))
            if t:
                fn_texts.append(t)
        footnotes.append((idx, fid, " ".join(fn_texts)))

    # 2. Extract body blocks (excluding _idFootnotes and trailing Part dividers PN/PTT)
    raw_blocks = []
    body_els = doc.xpath('//body//*[self::p or self::table][not(ancestor::div[contains(@class, "_idFootnotes")]) and not(ancestor::table)]')
    for el in body_els:
        cls_full = el.get("class") or ""
        cls0 = cls_full.split()[0] if cls_full else el.tag
        if cls0 in ("PN", "PTT", "Footnote"):
            continue
        if el.tag == "table":
            rows = []
            for tr in el.xpath(".//tr"):
                cells = [clean_ws(render_inline(td, italic_classes, fn_map)) for td in tr.xpath("./th|./td")]
                rows.append(" | ".join(cells))
            txt = "\n".join(rows)
            if txt.strip():
                raw_blocks.append({"cls": "table", "text": txt})
            continue
        txt = clean_ws(render_inline(el, italic_classes, fn_map))
        if not txt:
            continue
        raw_blocks.append({"cls": cls0, "text": txt})

    # 3. Merge multi-line Extracts (Extract-top / Extract-no-space / Extract-mid / Extract-end*)
    merged = []
    i = 0
    while i < len(raw_blocks):
        b = raw_blocks[i]
        if b["cls"] in ("Extract-top", "Extract-no-space"):
            lines = [b["text"]]
            i += 1
            while i < len(raw_blocks) and raw_blocks[i]["cls"] in ("Extract-no-space", "Extract-mid", "Extract-end", "Extract-end-no-indent"):
                lines.append(raw_blocks[i]["text"])
                is_end = raw_blocks[i]["cls"].startswith("Extract-end")
                i += 1
                if is_end:
                    break
            merged.append({"cls": "Extract-block", "text": "\n".join(lines)})
        else:
            merged.append(b)
            i += 1

    # 4. Number blocks P000..PNNN and group by section (<p.A>)
    sections = []
    cur_sec = {"title": "(Opening / Untitled Intro)", "blocks": []}
    p_idx = 0
    for b in merged:
        b["pid"] = f"P{p_idx:03d}"
        p_idx += 1
        if b["cls"] == "A":
            if cur_sec["blocks"]:
                sections.append(cur_sec)
            cur_sec = {"title": b["text"], "blocks": [b]}
        else:
            cur_sec["blocks"].append(b)
    if cur_sec["blocks"]:
        sections.append(cur_sec)

    # 5. Write split markdown files per section
    manifest = {"spine": spine_path, "total_blocks": p_idx, "total_footnotes": len(footnotes), "files": []}

    def format_block(b):
        tag_label = ""
        if b["cls"] in ("CN", "CTT"):
            tag_label = f" [{b['cls']}]"
        elif b["cls"] == "A":
            tag_label = " [SECTION_HEADING]"
        elif b["cls"].startswith("Extract"):
            tag_label = " [QUOTE]"
        elif b["cls"] == "table":
            tag_label = " [TABLE]"
        return f"### {b['pid']}{tag_label}\n{b['text']}\n"

    sec_num = 0
    for sec in sections:
        is_opening = sec["title"].startswith("(Opening")
        prefix = "s00" if is_opening else f"s{sec_num:02d}"
        if not is_opening:
            sec_num += 1
        else:
            sec_num = 1

        # Subdivide if exceeding split_chars
        chunks = []
        cur_chunk = []
        cur_len = 0
        for b in sec["blocks"]:
            blen = len(b["text"])
            if cur_chunk and cur_len + blen > split_chars and split_chars > 0:
                chunks.append(cur_chunk)
                cur_chunk = []
                cur_len = 0
            cur_chunk.append(b)
            cur_len += blen
        if cur_chunk:
            chunks.append(cur_chunk)

        for ci, ch in enumerate(chunks):
            suffix = "" if len(chunks) == 1 else chr(ord("a") + ci)
            fname = f"{prefix}{suffix}.md"
            fpath = os.path.join(out_dir, fname)
            fns_in_chunk = sorted(set(int(m) for b in ch for m in re.findall(r"\[FN(\d+)\]", b["text"])))
            header = f"# {sec['title']}" + (f" (Part {ci+1}/{len(chunks)})" if len(chunks) > 1 else "") + "\n\n"
            content = header + "\n".join(format_block(b) for b in ch)
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(content)
            char_cnt = sum(len(b["text"]) for b in ch)
            manifest["files"].append({
                "file": fname,
                "section": sec["title"],
                "part": f"{ci+1}/{len(chunks)}",
                "pids": f"{ch[0]['pid']}..{ch[-1]['pid']}",
                "blocks": len(ch),
                "chars": char_cnt,
                "fns": fns_in_chunk,
            })

    # 6. Write notes.md
    notes_path = os.path.join(out_dir, "notes.md")
    with open(notes_path, "w", encoding="utf-8") as f:
        f.write(f"# Original Footnotes ({len(footnotes)} total)\n\n")
        for idx, fid, txt in footnotes:
            f.write(f"[^fn{idx}] (id={fid}): {txt}\n\n")

    # Verify FN coverage
    body_fns = sorted(set(fn for item in manifest["files"] for fn in item["fns"]))
    expected_fns = list(range(1, len(footnotes) + 1))
    missing = sorted(set(expected_fns) - set(body_fns))
    extra = sorted(set(body_fns) - set(expected_fns))

    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"Extracted {spine_path} -> {out_dir}")
    print(f"Total blocks: {p_idx} | Total footnotes: {len(footnotes)} | Body FN match: missing={missing}, extra={extra}")
    for item in manifest["files"]:
        print(f"  {item['file']:10s} | {item['pids']:10s} | {item['blocks']:3d} blocks | {item['chars']:6d} chars | FNs={len(item['fns']):2d} | {item['section']}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--epub", required=True)
    ap.add_argument("--spine", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--split-chars", type=int, default=24000)
    args = ap.parse_args()
    extract_unit(args.epub, args.spine, args.out_dir, args.split_chars)
