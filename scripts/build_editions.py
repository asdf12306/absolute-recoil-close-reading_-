"""
Assembly & Compilation driver for 《绝对反冲》精读讲解版.
Assembles unit Markdown files from src/<unit>/, then compiles both the standalone
unit edition and the cumulative full-book edition into A4 PDF, EPUB 3, and HTML.
"""
import json
import os
import sys

SKILL_SCRIPTS = r"C:\Users\fzf19\.gemini\config\skills\close-reading-book\scripts"
if SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS)

from build_book import compile_edition

ROOT = r"d:\agyworkspace\绝对反冲讲解版"
SRC = os.path.join(ROOT, "src")
BUILD = os.path.join(ROOT, "build")
OUT = os.path.join(ROOT, "output")

with open(os.path.join(ROOT, "book_meta.json"), "r", encoding="utf-8") as f:
    BOOK_META = json.load(f)


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


def assemble_intro() -> str:
    intro_dir = os.path.join(SRC, "intro")
    s00 = read_text(os.path.join(intro_dir, "s00.md"))
    s01 = read_text(os.path.join(intro_dir, "s01.md"))
    s02a = read_text(os.path.join(intro_dir, "s02a.md"))
    s02b = read_text(os.path.join(intro_dir, "s02b.md"))
    s03 = read_text(os.path.join(intro_dir, "s03.md"))
    s04a = read_text(os.path.join(intro_dir, "s04a.md"))
    s04b = read_text(os.path.join(intro_dir, "s04b.md"))
    notes = read_text(os.path.join(intro_dir, "notes.md"))

    s02 = s02a + "\n\n" + s02b
    s04 = s04a + "\n\n" + s04b

    header = """# 导论：“这里肯定有一块骨头”

> *Introduction: “Certainly There Is a Bone Here”*

> *原书题献：献给耶拉，带着强迫性重复（For Jela, with a compulsion to repeat）*

:::roadmap
**【本篇路标】**

- **全书坐标**：本导论是《绝对反冲》的纲领性宣言，也是《少于无》（*Less Than Nothing*）之后齐泽克对“辩证唯物主义新基础”的总破题。全篇以列宁对恩格斯的反思起笔，阐明本书不是“关于”辩证唯物主义的教科书，而是以“非全”（non-All）的希腊式 *dialektika* 在字里行间**操演**辩证唯物主义。
- **核心概念锚点**：
  1. **绝对反冲（*absoluter Gegenstoß*）**：取自黑格尔《逻辑学》本质论，指某物恰恰从其自身的丧失中浮现、在回撤之中反向创生其前提的思辨运动。
  2. **“这里肯定有一块骨头”**：呼应黑格尔《精神现象学》无限判断“精神是一块骨头”，锚定主体性（思维）与物质性（残余之物）之间不可弥合却又直接短路的思辨同一性。
  3. **失衡（Disparity）与辩证历史性**：揭示当代“新唯物主义”与“通缩版黑格尔”各自如何逃避本体论裂隙，并将辩证法重新锚定于历史对抗与无产阶级的“危难之权”（*Notrecht*）。
- **四节推进路线**：无题引论（列宁—莎士比亚—黑格尔“绝对反冲”破题）→ **一、新旧唯物主义**（清算新唯物主义与后人类主义，确立本体论不完整性）→ **二、反对通缩版黑格尔**（正面迎击皮平/布兰顿的去本体论化黑格尔）→ **三、失衡**（界定主体作为实体内部的断裂与“骨头”残余）→ **四、辩证历史性**（重读卢卡奇、马克思、黑格尔法哲学“危难之权”与当代政治僵局）。
:::"""

    closing = """---

:::closing
**【本篇脉络收束】**

- **导论闭环**：本导论完成了全书的“双重清场”与“核心奠基”。一方面，齐泽克通过批判简·班尼特式“新唯物主义”的泛灵论倾向，以及罗伯特·皮平、罗伯特·布兰顿式“通缩版黑格尔”的社会规范化降格，划清了真正辩证唯物主义的边界；另一方面，他以黑格尔《逻辑学》中仅出现一次却至关重要的概念——**绝对反冲（*absoluter Gegenstoß*）**——为核心引擎，将主体界定为实体自身内部的**失衡（disparity）**与“骨头”般的过剩残余，并在末节通过黑格尔《法哲学原理》的“危难之权”（*Notrecht*）与“贱民”（*Pöbel*）逻辑，将这一本体论架构直接贯通至历史唯物主义与当代政治经济学批判。
- **下一单元预告（第一编 · 第一章）**：清场既毕，全书正式进入**第一编：超越先验领域（Part I: Beyond the Transcendental）**。在**第一章：走向一种唯物主义的主体性理论（Towards a Materialist Theory of Subjectivity）**中，齐泽克将让**康德与阿尔都塞**短兵相接，经由“自由的强迫选择”与“预期主体”两大关键枢纽，正面回答唯物主义如何能够——且必须——容纳一个非还原论的、撕裂性的主体概念。
:::"""

    parts = [
        header,
        s00,
        "---\n\n" + s01,
        "---\n\n" + s02,
        "---\n\n" + s03,
        "---\n\n" + s04,
        closing,
        "---\n\n## 原书注释\n\n" + notes,
    ]
    assembled = "\n\n".join(parts) + "\n"
    out_md = os.path.join(SRC, "00_intro.md")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(assembled)
    print(f"Assembled: {out_md} ({len(assembled):,} chars)")
    return out_md


def assemble_ch01() -> str:
    d = os.path.join(SRC, "ch01")
    s01 = read_text(os.path.join(d, "s01a.md")) + "\n\n" + read_text(os.path.join(d, "s01b.md"))
    s02 = read_text(os.path.join(d, "s02.md"))
    s03 = read_text(os.path.join(d, "s03a.md")) + "\n\n" + read_text(os.path.join(d, "s03b.md"))
    notes = read_text(os.path.join(d, "notes.md"))

    header = r"""# 第一章：走向一种唯物主义的主体性理论

> *Chapter 1: Towards a Materialist Theory of Subjectivity*

:::roadmap
**【本章路标】**

- **全书坐标**：本章开启全书**第一编：超越先验领域（Part I: Beyond the Transcendental）**。如果说导论完成了对“新唯物主义”与“通缩版黑格尔”的双重清场，本章则正面迎战辩证唯物主义最棘手的难题：如何在不滑回唯心主义“幽灵自我”的前提下，为**主体性（$\$$）**提供一套彻底的唯物主义奠基？
- **核心论敌与对话者**：路易·阿尔都塞（意识形态国家机器与询唤）、伊曼努尔·康德（外在规训、野性与先验自由）、阿兰·巴迪欧（事件与忠实主体）、弗兰克·鲁达（预期主体）以及雅克·拉康（拜物教式否认、象征阉割与大他者的匮乏 $\not{A}$）。
- **三节推进路线**：
  1. **一、康德与阿尔都塞**：解剖阿尔都塞询唤理论中“外在仪式与内在信仰”的视差裂隙，揭示其忽略的“缺席的在场”（象征界否定之否定），并让康德的“外在习俗/规训”与阿尔都塞短兵相接，剥离出先于主体化的空无主体（$\$$）。
  2. **二、自由的强迫选择**：辨析自由并非摆脱必然性的随意任性，而恰恰诞生于不可回避的“强迫选择”（forced choice）这一结构性悖论。
  3. **三、预期主体**：深入巴迪欧与鲁达关于“事件—力迫—预期主体”的辩论，在肯定主义与黑格尔—拉康“否定性居先”的对决中，勾勒出唯物主义主体性的完整轮廓，为第二章“从康德到黑格尔”的本体论跃迁蓄力。
:::"""

    parts = [
        header,
        s01,
        "---\n\n" + s02,
        "---\n\n" + s03,
        "---\n\n## 原书注释\n\n" + notes,
    ]
    assembled = "\n\n".join(parts) + "\n"
    out_md = os.path.join(SRC, "01_ch01.md")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(assembled)
    print(f"Assembled: {out_md} ({len(assembled):,} chars)")
    return out_md


def assemble_ch02() -> str:
    d = os.path.join(SRC, "ch02")
    s01 = read_text(os.path.join(d, "s01.md"))
    s02 = read_text(os.path.join(d, "s02a.md")) + "\n\n" + read_text(os.path.join(d, "s02b.md"))
    s03 = read_text(os.path.join(d, "s03.md"))
    notes = read_text(os.path.join(d, "notes.md"))

    header = r"""# 第二章：从康德到黑格尔

> *Chapter 2: From Kant to Hegel*

:::roadmap
**【本章路标】**

- **全书坐标**：本章是**第一编：超越先验领域（Part I: Beyond the Transcendental）**的第二站。第一章为主体性奠定了唯物主义的“否定性”基点；本章则回溯德国观念论的谱系，追问：从康德的先验批判过渡到黑格尔的绝对观念论，究竟是“更多的唯心主义”，还是一次让先验框架自身被“框定”、被还原为本体论裂隙的唯物主义转向？
- **核心论敌与对话者**：康德（先验观念论、物自身、先验幻象）、黑格尔（思辨命题、绝对知识）、海登·怀特（历史叙事的四重比喻学）、以及当代的思辨实在论、科学主义者与认知主义者。
- **三节推进路线**：
  1. **一、本体问题**：从“先验框架之外是否有本体论”的问题入手，剖析康德式有限性与“本体—本体论”之间的张力。
  2. **二、黑格尔式的举动**：黑格尔如何把康德的“不可知”转写为“认识自身的内在缺陷”，并借怀特的叙事学四分表检验“黑格尔式历史叙事”的位置。
  3. **三、被框定的框架**：当先验框架本身被“框入”它所限定的现实之中，主体与实体、认识与存在的裂隙便成为同一条裂隙的两面，为第三章“创伤”做铺垫。
:::"""

    parts = [
        header,
        s01,
        "---\n\n" + s02,
        "---\n\n" + s03,
        "---\n\n## 原书注释\n\n" + notes,
    ]
    assembled = "\n\n".join(parts) + "\n"
    out_md = os.path.join(SRC, "02_ch02.md")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(assembled)
    print(f"Assembled: {out_md} ({len(assembled):,} chars)")
    return out_md


def main():
    intro_md = os.path.join(SRC, "00_intro.md")
    ch01_md = os.path.join(SRC, "01_ch01.md")
    ch02_md = os.path.join(SRC, "02_ch02.md")  # final; no re-assembly
    import subprocess, sys
    subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "fix_commentary.py"), ch02_md], check=True)

    intro_item = {"type": "chapter", "id": "intro", "title": "导论：“这里肯定有一块骨头”", "md_path": intro_md}
    part1_item = {"type": "part", "id": "part1", "label": "PART I", "zh": "第一编：超越先验领域", "en": "BEYOND THE TRANSCENDENTAL"}
    ch01_item = {"type": "chapter", "id": "ch01", "title": "第一章：走向一种唯物主义的主体性理论", "md_path": ch01_md}
    ch02_item = {"type": "chapter", "id": "ch02", "title": "第二章：从康德到黑格尔", "md_path": ch02_md}

    for _it, _nm, _cs in ((intro_item, "导论", "导论：“这里肯定有一块骨头”"), (ch01_item, "第一章", "第一编 · 第一章：走向一种唯物主义的主体性理论")):
        compile_edition(out_dir=OUT, build_dir=BUILD, out_basename="绝对反冲_精读讲解版_" + _nm, book_meta=BOOK_META,
            edition_title="绝对反冲 · 精读讲解版（" + _nm + "）", header_right=_cs, cover_badge="SLAVOJ ŽIŽEK · 精读讲解版（单章独立版）", cover_scope=_cs, items=[_it])
    compile_edition(
        out_dir=OUT, build_dir=BUILD,
        out_basename="绝对反冲_精读讲解版_第二章",
        book_meta=BOOK_META,
        edition_title="绝对反冲 · 精读讲解版（第二章）",
        header_right="第二章：从康德到黑格尔",
        cover_badge="SLAVOJ ŽIŽEK · 精读讲解版（单章独立版）",
        cover_scope="第一编 · 第二章：从康德到黑格尔（3 节逐段精读 + 37 条原注双语校译）",
        items=[ch02_item],
    )
    compile_edition(
        out_dir=OUT, build_dir=BUILD,
        out_basename="绝对反冲_精读讲解版_全本合集",
        book_meta=BOOK_META,
        edition_title="绝对反冲 · 精读讲解版（全本合集）",
        header_right="全本合集 · 截至第二章",
        cover_badge="SLAVOJ ŽIŽEK · 精读讲解版（全本累计合集）",
        cover_scope="截至目前已完成：导论 + 第一编第一、二章（3 / 12 单元）",
        items=[intro_item, part1_item, ch01_item, ch02_item],
    )


if __name__ == "__main__":
    main()
