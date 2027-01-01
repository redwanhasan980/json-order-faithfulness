"""Render the two thesis-research reports from the markdown sources in research/.

Usage:  python -X utf8 research/build/make_docs.py
Outputs: research/RAG_Thesis_Hypotheses.docx, research/Literature_Review_and_Research_Log.docx
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

R = Path(__file__).resolve().parents[1]          # research/
B = R / "build"
DATE = "2 November 2026"
AUTHOR = "Prepared for Md Redwan Hasan (undergraduate thesis, RAG)"

ACCENT = RGBColor(0x1F, 0x3A, 0x5F)
GREY = RGBColor(0x55, 0x5B, 0x66)
HEADER_FILL = "DCE3EC"
PAGE_W_CM = 17.0                                  # A4 21 cm minus 2 x 2 cm margins

# --------------------------------------------------------------------------- docx helpers

def set_cell_shading(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def set_repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def add_field(paragraph, instr):
    """Insert a complex field (PAGE, NUMPAGES, TOC ...)."""
    run = paragraph.add_run()
    fc1 = OxmlElement("w:fldChar"); fc1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr
    fc2 = OxmlElement("w:fldChar"); fc2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = "Right-click and choose Update Field to build the table of contents." if instr.startswith("TOC") else "1"
    fc3 = OxmlElement("w:fldChar"); fc3.set(qn("w:fldCharType"), "end")
    run._r.append(fc1); run._r.append(it); run._r.append(fc2); run._r.append(t); run._r.append(fc3)
    return run


def add_hyperlink(paragraph, url, text, size=None):
    part = paragraph.part
    r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), r_id)
    r = OxmlElement("w:r"); rPr = OxmlElement("w:rPr")
    c = OxmlElement("w:color"); c.set(qn("w:val"), "1F5FA8"); rPr.append(c)
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rPr.append(u)
    if size:
        sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rPr.append(sz)
    r.append(rPr)
    t = OxmlElement("w:t"); t.text = text; t.set(qn("xml:space"), "preserve"); r.append(t)
    h.append(r); paragraph._p.append(h)


INLINE = re.compile(
    r"(\*\*[^*]+?\*\*"                                   # bold
    r"|(?<![\w*])\*(?=[A-Za-z\"'(])[^*\n]+?(?<=[^\s*])\*(?![\w*])"   # italic (guarded)
    r"|`[^`]+`"                                           # code
    r"|https?://[^\s|)]+[^\s|).,;])"                      # url
)


def add_inline(paragraph, text, size=None, bold=False, color=None):
    pos = 0
    for m in INLINE.finditer(text):
        if m.start() > pos:
            _run(paragraph, text[pos:m.start()], size, bold, False, False, color)
        tok = m.group(0)
        if tok.startswith("**"):
            add_inline_nested(paragraph, tok[2:-2], size, True, color)
        elif tok.startswith("`"):
            _run(paragraph, tok[1:-1], size, bold, False, True, color)
        elif tok.startswith("http"):
            add_hyperlink(paragraph, tok, tok, size)
        else:
            _run(paragraph, tok[1:-1], size, bold, True, False, color)
        pos = m.end()
    if pos < len(text):
        _run(paragraph, text[pos:], size, bold, False, False, color)


def add_inline_nested(paragraph, text, size, bold, color):
    # bold text may itself contain italics/code/urls
    pos = 0
    for m in INLINE.finditer(text):
        if m.start() > pos:
            _run(paragraph, text[pos:m.start()], size, bold, False, False, color)
        tok = m.group(0)
        if tok.startswith("`"):
            _run(paragraph, tok[1:-1], size, bold, False, True, color)
        elif tok.startswith("http"):
            add_hyperlink(paragraph, tok, tok, size)
        elif tok.startswith("*") and not tok.startswith("**"):
            _run(paragraph, tok[1:-1], size, bold, True, False, color)
        else:
            _run(paragraph, tok.strip("*"), size, bold, False, False, color)
        pos = m.end()
    if pos < len(text):
        _run(paragraph, text[pos:], size, bold, False, False, color)


def _run(paragraph, text, size, bold, italic, code, color):
    if not text:
        return
    r = paragraph.add_run(text)
    r.bold = bold or None
    r.italic = italic or None
    if code:
        r.font.name = "Consolas"
        r.font.size = Pt((size or 10.5) - 1)
    elif size:
        r.font.size = Pt(size)
    if color is not None:
        r.font.color.rgb = color


# --------------------------------------------------------------------------- markdown renderer

BULLET = re.compile(r"^(\s*)[-*] (.*)$")
NUMBER = re.compile(r"^(\s*)(\d+)\. (.*)$")


def render_table(doc, rows, font=8.5):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
    ncol = max(len(r) for r in cells)
    cells = [r + [""] * (ncol - len(r)) for r in cells]
    # column widths proportional to (capped) content length
    lens = [max(min(len(r[j]), 60) for r in cells) + 4 for j in range(ncol)]
    tot = sum(lens)
    widths = [max(1.9, PAGE_W_CM * l / tot) for l in lens]
    scale = PAGE_W_CM / sum(widths)
    widths = [w * scale for w in widths]
    t = doc.add_table(rows=len(cells), cols=ncol)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, r in enumerate(cells):
        for j, txt in enumerate(r):
            c = t.cell(i, j)
            c.width = Cm(widths[j])
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            add_inline(p, txt.replace("<br>", " "), size=font, bold=(i == 0))
            if i == 0:
                set_cell_shading(c, HEADER_FILL)
        if i == 0:
            set_repeat_header(t.rows[0])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def render_md(doc, text, level_map=None, skip_first_h1=False, h1_title=None):
    """Render a subset of markdown. level_map maps '#' count -> docx heading level."""
    level_map = level_map or {1: 1, 2: 2, 3: 3, 4: 4}
    lines = text.replace("\r\n", "\n").split("\n")
    i, n = 0, len(lines)
    para_buf, items = [], []   # items: (kind, indent, number, text)
    first_h1_done = False

    def flush_para():
        nonlocal para_buf
        if para_buf:
            p = doc.add_paragraph()
            add_inline(p, " ".join(s.strip() for s in para_buf))
            para_buf = []

    def flush_items():
        nonlocal items
        for kind, indent, num, txt in items:
            lvl = min(indent // 2, 2)
            if kind == "b":
                style = "List Bullet" if lvl == 0 else ("List Bullet 2" if lvl == 1 else "List Bullet 3")
                p = doc.add_paragraph(style=style)
            else:
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.75 + 0.6 * lvl)
                p.paragraph_format.first_line_indent = Cm(-0.6)
                _run(p, f"{num}. ", None, False, False, False, None)
            p.paragraph_format.space_after = Pt(2)
            add_inline(p, txt)
        items = []

    while i < n:
        line = lines[i]
        s = line.strip()
        if s.startswith("<!--"):
            i += 1; continue
        if s.startswith("```"):
            flush_para(); flush_items()
            j = i + 1
            block = []
            while j < n and not lines[j].strip().startswith("```"):
                block.append(lines[j]); j += 1
            p = doc.add_paragraph()
            r = p.add_run("\n".join(block)); r.font.name = "Consolas"; r.font.size = Pt(8.5)
            i = j + 1; continue
        if not s:
            flush_para(); flush_items(); i += 1; continue
        if s == "---":
            flush_para(); flush_items(); i += 1; continue
        if s.startswith("|"):
            flush_para(); flush_items()
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(lines[i]); i += 1
            render_table(doc, rows)
            continue
        m = re.match(r"^(#{1,4}) (.*)$", s)
        if m:
            flush_para(); flush_items()
            hashes, title = len(m.group(1)), m.group(2).strip()
            if hashes == 1 and skip_first_h1 and not first_h1_done:
                first_h1_done = True
                if h1_title:
                    add_heading(doc, h1_title, level_map.get(1, 1))
                i += 1; continue
            first_h1_done = True
            add_heading(doc, title, level_map.get(hashes, min(hashes, 4)))
            i += 1; continue
        mb, mn = BULLET.match(line), NUMBER.match(line)
        if mb:
            flush_para()
            items.append(("b", len(mb.group(1)), None, mb.group(2).strip())); i += 1; continue
        if mn:
            flush_para()
            items.append(("n", len(mn.group(1)), mn.group(2), mn.group(3).strip())); i += 1; continue
        if items and line.startswith(" "):           # continuation of a list item
            k, ind, num, txt = items[-1]
            items[-1] = (k, ind, num, txt + " " + s); i += 1; continue
        flush_items()
        para_buf.append(s); i += 1
    flush_para(); flush_items()


# --------------------------------------------------------------------------- document scaffolding

def new_document(title, subtitle, header_text):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.orientation = WD_ORIENT.PORTRAIT
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Cm(2.0))
    sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)

    st = doc.styles["Normal"]
    st.font.name = "Calibri"; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    st.paragraph_format.space_after = Pt(4)
    st.paragraph_format.line_spacing = 1.08
    for lvl, size in ((1, 16), (2, 13), (3, 11.5), (4, 10.5)):
        hs = doc.styles[f"Heading {lvl}"]
        hs.font.name = "Calibri"; hs.font.size = Pt(size); hs.font.bold = True
        hs.font.color.rgb = ACCENT
        hs.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
        hs.paragraph_format.space_before = Pt(12 if lvl == 1 else 8)
        hs.paragraph_format.space_after = Pt(4)
        hs.paragraph_format.keep_with_next = True
    for name in ("List Bullet", "List Bullet 2", "List Bullet 3"):
        doc.styles[name].font.size = Pt(10.5)

    # header / footer
    hp = sec.header.paragraphs[0]
    hr = hp.add_run(header_text); hr.font.size = Pt(8); hr.font.color.rgb = GREY
    fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("Page "); r.font.size = Pt(8)
    add_field(fp, "PAGE").font.size = Pt(8)
    r = fp.add_run(" of "); r.font.size = Pt(8)
    add_field(fp, "NUMPAGES").font.size = Pt(8)

    # title page
    for _ in range(6):
        doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(title); r.bold = True; r.font.size = Pt(26); r.font.color.rgb = ACCENT
    p = doc.add_paragraph()
    r = p.add_run(subtitle); r.font.size = Pt(13); r.font.color.rgb = GREY
    doc.add_paragraph()
    for line in (AUTHOR, f"Date: {DATE}",
                 "Hardware assumption: 1 x NVIDIA RTX 4080 (16 GB VRAM)",
                 "Companion files: research/ folder of the bn-selective-rag repository"):
        p = doc.add_paragraph(); r = p.add_run(line); r.font.size = Pt(10.5); r.font.color.rgb = GREY
    p.add_run().add_break(WD_BREAK.PAGE)

    # "Contents" is a styled paragraph, not a heading, so it does not list itself in the TOC
    p = doc.add_paragraph()
    r = p.add_run("Contents"); r.bold = True; r.font.size = Pt(16); r.font.color.rgb = ACCENT
    add_field(doc.add_paragraph(), r'TOC \o "1-2" \h \z \u')
    page_break(doc)
    return doc


# Section breaks are applied as "page break before" on the next heading, which never leaves
# a blank page when the previous section happens to end exactly at a page boundary.
_PENDING_BREAK = {"on": False}


def page_break(doc):
    _PENDING_BREAK["on"] = True


def add_heading(doc, text, level):
    text = text.replace("`", "").replace("**", "")
    h = doc.add_heading(text, level=level)
    if _PENDING_BREAK["on"]:
        h.paragraph_format.page_break_before = True
        _PENDING_BREAK["on"] = False
    return h


def read(p):
    return Path(p).read_text(encoding="utf-8")


# --------------------------------------------------------------------------- bibliography data

SUPPLIED = [
    ("P01", "Guu, K., Lee, K., Tung, Z., Pasupat, P., & Chang, M.-W.", 2020, "REALM: Retrieval-Augmented Language Model Pre-Training", "ICML 2020 (PMLR 119)", "https://arxiv.org/abs/2002.08909"),
    ("P02", "Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D.", 2020, "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks", "NeurIPS 2020", "https://arxiv.org/abs/2005.11401"),
    ("P03", "Karpukhin, V., Oğuz, B., Min, S., Lewis, P., Wu, L., Edunov, S., Chen, D., & Yih, W.", 2020, "Dense Passage Retrieval for Open-Domain Question Answering", "EMNLP 2020. DOI 10.18653/v1/2020.emnlp-main.550", "https://aclanthology.org/2020.emnlp-main.550/"),
    ("P04", "Izacard, G., & Grave, E.", 2021, "Leveraging Passage Retrieval with Generative Models for Open Domain Question Answering", "EACL 2021 (arXiv 2020). DOI 10.18653/v1/2021.eacl-main.74", "https://aclanthology.org/2021.eacl-main.74/"),
    ("P05", "Gao, Y., Xiong, Y., Gao, X., Jia, K., Pan, J., Bi, Y., Dai, Y., Sun, J., Wang, M., & Wang, H.", 2023, "Retrieval-Augmented Generation for Large Language Models: A Survey", "arXiv:2312.10997 (preprint)", "https://arxiv.org/abs/2312.10997"),
    ("P06", "Asai, A., Wu, Z., Wang, Y., Sil, A., & Hajishirzi, H.", 2024, "Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection", "ICLR 2024 (arXiv 2023)", "https://arxiv.org/abs/2310.11511"),
    ("P07", "Yan, S.-Q., Gu, J.-C., Zhu, Y., & Ling, Z.-H.", 2024, "Corrective Retrieval Augmented Generation", "arXiv:2401.15884 (preprint; no venue found)", "https://arxiv.org/abs/2401.15884"),
    ("P08", "Edge, D., Trinh, H., Cheng, N., Bradley, J., Chao, A., Mody, A., Truitt, S., Metropolitansky, D., Ness, R. O., & Larson, J.", 2024, "From Local to Global: A GraphRAG Approach to Query-Focused Summarization", "arXiv:2404.16130 (preprint)", "https://arxiv.org/abs/2404.16130"),
    ("P09", "Guo, Z., Xia, L., Yu, Y., Ao, T., & Huang, C.", 2025, "LightRAG: Simple and Fast Retrieval-Augmented Generation", "Findings of EMNLP 2025 (arXiv 2024)", "https://aclanthology.org/2025.findings-emnlp.568/"),
    ("P10", "Sarthi, P., Abdullah, S., Tuli, A., Khanna, S., Goldie, A., & Manning, C. D.", 2024, "RAPTOR: Recursive Abstractive Processing for Tree-Organized Retrieval", "ICLR 2024", "https://arxiv.org/abs/2401.18059"),
    ("P11", "Gutiérrez, B. J., Shu, Y., Qi, W., Zhou, S., & Su, Y.", 2025, "From RAG to Memory: Non-Parametric Continual Learning for Large Language Models (HippoRAG 2)", "ICML 2025 (PMLR 267)", "https://arxiv.org/abs/2502.14802"),
    ("P12", "Jin, B., Zeng, H., Yue, Z., Yoon, J., Arık, S. Ö., Wang, D., Zamani, H., & Han, J.", 2025, "Search-R1: Training LLMs to Reason and Leverage Search Engines with Reinforcement Learning", "COLM 2025", "https://arxiv.org/abs/2503.09516"),
    ("P13", "Li, X., Dong, G., Jin, J., Zhang, Y., Zhou, Y., Zhu, Y., Zhang, P., & Dou, Z.", 2025, "Search-o1: Agentic Search-Enhanced Large Reasoning Models", "EMNLP 2025 (main)", "https://aclanthology.org/2025.emnlp-main.276/"),
    ("P14", "Zheng, Y., Fu, D., Hu, X., Cai, X., Ye, L., Lu, P., & Liu, P.", 2025, "DeepResearcher: Scaling Deep Research via Reinforcement Learning in Real-world Environments", "EMNLP 2025 (main)", "https://aclanthology.org/2025.emnlp-main.22/"),
    ("P15", "Gao, J., Fu, W., Xie, M., Xu, S., He, C., Mei, Z., Zhu, B., & Wu, Y.", 2025, "Beyond Ten Turns: Unlocking Long-Horizon Agentic Search with Large-Scale Asynchronous RL (ASearcher)", "arXiv:2508.07976 (preprint)", "https://arxiv.org/abs/2508.07976"),
    ("P16", "Faysse, M., Sibille, H., Wu, T., Omrani, B., Viaud, G., Hudelot, C., & Colombo, P.", 2025, "ColPali: Efficient Document Retrieval with Vision Language Models", "ICLR 2025 (arXiv 2024)", "https://arxiv.org/abs/2407.01449"),
    ("P17", "Yu, S., Tang, C., Xu, B., Cui, J., Ran, J., Yan, Y., Liu, Z., Wang, S., Han, X., Liu, Z., & Sun, M.", 2025, "VisRAG: Vision-Based Retrieval-Augmented Generation on Multi-Modality Documents", "ICLR 2025 (arXiv 2024)", "https://arxiv.org/abs/2410.10594"),
    ("P18", "Yue, Z., Zhuang, H., Bai, A., Hui, K., Jagerman, R., Zeng, H., Qin, Z., Wang, D., Wang, X., & Bendersky, M.", 2025, "Inference Scaling for Long-Context Retrieval Augmented Generation", "ICLR 2025 (oral) (arXiv 2024)", "https://arxiv.org/abs/2410.04343"),
    ("P19", "Weller, O., Boratko, M., Naim, I., & Lee, J.", 2026, "On the Theoretical Limitations of Embedding-Based Retrieval", "ICLR 2026 (arXiv 2025)", "https://arxiv.org/abs/2508.21038"),
    ("P20", "Singh, A., Ehtesham, A., Kumar, S., Talaei Khoei, T., & Vasilakos, A. V.", 2025, "Agentic Retrieval-Augmented Generation: A Survey on Agentic RAG", "arXiv:2501.09136 (preprint; v4 2026)", "https://arxiv.org/abs/2501.09136"),
    ("P21", "Li, Y., Zhang, W., Yang, Y., Huang, W.-C., Wu, Y., et al. (20 authors)", 2025, "Towards Agentic RAG with Deep Reasoning: A Survey of RAG-Reasoning Systems in LLMs", "Findings of EMNLP 2025. DOI 10.18653/v1/2025.findings-emnlp.648", "https://aclanthology.org/2025.findings-emnlp.648/"),
    ("P22", "Wang, Y., Wei, L., & Ling, H.", 2026, "Retrieval as a Decision: Training-Free Adaptive Gating for Efficient RAG (TARG)", "Transactions on Machine Learning Research (TMLR), 04/2026", "https://openreview.net/forum?id=L8gYtUZfVU"),
    ("P23", "Li, Z., Zhang, H., Wei, C., Lu, P., Nie, P., et al. (19 authors)", 2026, "Beyond Semantic Similarity: Rethinking Retrieval for Agentic Search via Direct Corpus Interaction", "arXiv:2605.05242 (preprint)", "https://arxiv.org/abs/2605.05242"),
    ("P24", "Fan, D., Xue, Z., Liu, S., & Tan, Q.", 2026, "Do We Still Need GraphRAG? Benchmarking RAG and GraphRAG for Agentic Search Systems", "arXiv:2604.09666 (preprint)", "https://arxiv.org/abs/2604.09666"),
    ("P25", "Wu, P., Zhang, M., Wan, K., Zhao, W., He, K., Du, X., & Chen, Z.", 2026, "HiPRAG: Hierarchical Process Rewards for Efficient Agentic Retrieval Augmented Generation", "ICLR 2026 (arXiv 2025)", "https://arxiv.org/abs/2510.07794"),
    ("P26", "Bao, Z., Zhang, S., Zhang, H., Lou, S., Wen, M., & Luo, M.", 2026, "Is Complex Agentic Memory Always Needed? Naive RAG Is Stronger Than We Thought", "arXiv:2610.30755 (preprint)", "https://arxiv.org/abs/2610.30755"),
    ("P27", "Zheng, Y., & Worring, M.", 2026, "LatentRAG: Latent Reasoning and Retrieval for Efficient Agentic RAG", "NeurIPS 2026 (per PDF footer; arXiv:2605.06285)", "https://arxiv.org/abs/2605.06285"),
    ("P28", "Sorokin, A., Buzun, N., Anokhin, A., Inozemcev, O., Vedernikov, E., Anokhin, P., Burtsev, M., Alexey, T., Wenshuai, Y., & Burnaev, E.", 2026, "Q-RAG: Long Context Multi-Step Retrieval via Value-Based Embedder Training", "ICLR 2026 (arXiv 2025)", "https://arxiv.org/abs/2511.07328"),
    ("P29", "Loison, A., Macé, Q., Edy, A., Xing, V., Balough, T., Moreira, G., Liu, B., Faysse, M., Hudelot, C., & Viaud, G.", 2026, "ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios", "arXiv:2601.08620 (preprint). DOI 10.48550/arXiv.2601.08620", "https://arxiv.org/abs/2601.08620"),
    ("P30", "Geng, Z., & Yang, Y.", 2026, "Why Advanced Encoders Lag on Sparse Retrieval? The Answer and an Approach to Bridging Vocabulary Gaps", "SIGIR 2026. DOI 10.1145/3805712.3809724", "https://doi.org/10.1145/3805712.3809724"),
]


def external_register():
    rows = []
    for line in read(R / "search_log.md").splitlines():
        m = re.match(r"^\| (E\d\d) \| (.+?) \| (.+?) \| (\S+) \|$", line)
        if m:
            rows.append(m.groups())
    return rows


def add_bibliography(doc):
    add_heading(doc, "Bibliography", 1)
    p = doc.add_paragraph()
    add_inline(p, "Supplied papers carry P-ids and external papers carry E-ids, matching the companion research "
                  "log. Venues were verified on the linked pages where stated; otherwise the arXiv preprint is "
                  "cited. Entries marked *abstract-level* were assessed from their abstract or HTML summary only.")
    add_heading(doc, "Supplied papers (papers/ folder)", 2)
    for pid, authors, year, title, venue, url in SUPPLIED:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1.0); p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.space_after = Pt(3)
        _run(p, f"[{pid}] ", None, True, False, False, None)
        _run(p, f"{authors} ({year}). ", None, False, False, False, None)
        _run(p, title + ". ", None, False, True, False, None)
        _run(p, venue + ". ", None, False, False, False, None)
        add_hyperlink(p, url, url)
    add_heading(doc, "External papers (Phase-2 search)", 2)
    for eid, title, venue, url in external_register():
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1.0); p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.space_after = Pt(3)
        _run(p, f"[{eid}] ", None, True, False, False, None)
        add_inline(p, f"{title}. {venue}. ")
        add_hyperlink(p, url, url)


# --------------------------------------------------------------------------- document 1

def build_doc1():
    doc = new_document("RAG Thesis Hypotheses",
                       "Literature-grounded, testable hypotheses for an undergraduate thesis on "
                       "retrieval-augmented generation, ranked for a single-GPU setting",
                       "RAG Thesis Hypotheses — research recommendation report")
    render_md(doc, read(B / "doc1_front.md"))
    page_break(doc)
    render_md(doc, read(R / "hypotheses.md"), skip_first_h1=True,
              h1_title="Proposed hypotheses with evidence, novelty, design and feasibility")
    page_break(doc)
    render_md(doc, read(B / "doc1_novelty.md"))
    page_break(doc)
    render_md(doc, read(R / "feasibility.md"), skip_first_h1=True,
              h1_title="Feasibility audit against the constraints")
    page_break(doc)
    render_md(doc, read(R / "ranking.md"), skip_first_h1=True, h1_title="Weighted hypothesis ranking")
    page_break(doc)
    render_md(doc, read(R / "plans_top3.md"), skip_first_h1=True,
              h1_title="Detailed research plans for the top three")
    page_break(doc)
    render_md(doc, read(B / "doc1_end.md"))
    page_break(doc)
    add_bibliography(doc)
    out = R / "RAG_Thesis_Hypotheses.docx"
    doc.save(out)
    return out


# --------------------------------------------------------------------------- document 2

def note_header(pid):
    t = read(R / "notes" / f"{pid}.md").splitlines()
    title = t[0].split("—", 1)[1].strip()
    meta = {}
    for line in t[1:12]:
        m = re.match(r"^- \*\*(.+?):\*\* (.*)$", line)
        if m:
            meta[m.group(1)] = m.group(2)
    return title, meta


def parts(path):
    out, cur, buf = {}, None, []
    for line in read(path).splitlines():
        m = re.match(r"^<!-- PART: (\w+) -->$", line.strip())
        if m:
            if cur:
                out[cur] = "\n".join(buf)
            cur, buf = m.group(1), []
        else:
            buf.append(line)
    if cur:
        out[cur] = "\n".join(buf)
    return out


def build_doc2():
    doc = new_document("Literature Review and Research Log",
                       "Auditable record of the paper reviews, external searches, evidence and decisions "
                       "behind the RAG thesis recommendations",
                       "Literature Review and Research Log — companion to RAG_Thesis_Hypotheses.docx")
    P = parts(B / "doc2_parts.md")
    render_md(doc, P["method"])
    page_break(doc)

    # inventory
    add_heading(doc, "Inventory of supplied papers", 1)
    p = doc.add_paragraph()
    add_inline(p, "31 PDF files were found in `papers/`; Self-RAG is present twice (`Base/` and "
                  "`SOTA/Self-Reflective and Corrective RAG/`, identical size), giving 30 unique papers. "
                  "Venue information combines the PDF header with Phase-2 verification.")
    rows = ["| ID | Title | Authors | Year / venue | Category |", "|---|---|---|---|---|"]
    bib = {b[0]: b for b in SUPPLIED}
    for k in range(1, 31):
        pid = f"P{k:02d}"
        title, meta = note_header(pid)
        authors = bib[pid][1]
        venue = f"{bib[pid][2]} — {bib[pid][4]}"
        cat_parts = [c.strip() for c in meta.get("Category", "").split("—")]
        # 2025-26 papers are categorised as "2025-26 — <topic>"; show the topic, not just the year band
        cat = f"2025-26: {cat_parts[1]}" if cat_parts[0] == "2025-26" and len(cat_parts) > 1 else cat_parts[0]
        rows.append(f"| {pid} | {title} | {authors} | {venue} | {cat} |")
    render_table(doc, rows, font=8)
    add_heading(doc, "Files and read status", 2)
    rows = ["| ID | File (relative to repository root) | Read status |", "|---|---|---|"]
    for k in range(1, 31):
        pid = f"P{k:02d}"
        _, meta = note_header(pid)
        f = meta.get("File", "").strip("`").replace("`", "")
        rows.append(f"| {pid} | {f} | {meta.get('Read status', '')} |")
    render_table(doc, rows, font=8)
    page_break(doc)

    # structured reviews
    add_heading(doc, "Structured review of every supplied paper", 1)
    p = doc.add_paragraph()
    add_inline(p, "Each review follows the 11 fields required by the brief: (1) problem, (2) research "
                  "question, (3) method, (4) data and setup, (5) models, retrieval and metrics, (6) baselines, "
                  "(7) findings, (8) author-acknowledged limitations, (9) additional limitations substantiated "
                  "from the method (marked 'mine'), (10) gaps relevant to an undergraduate thesis, "
                  "(11) connections to other papers. Numbers are as reported by the papers unless marked as "
                  "inferred.")
    for k in range(1, 31):
        pid = f"P{k:02d}"
        txt = read(R / "notes" / f"{pid}.md")
        first, rest = txt.split("\n", 1)
        add_heading(doc, first.lstrip("# ").strip(), 2)
        render_md(doc, rest, level_map={1: 2, 2: 3, 3: 4, 4: 4})
    page_break(doc)

    render_md(doc, read(R / "notes" / "_synthesis.md"), skip_first_h1=True,
              h1_title="Relationships, contradictions and research gaps",
              level_map={1: 1, 2: 2, 3: 3, 4: 4})
    page_break(doc)
    render_md(doc, read(R / "search_log.md"), skip_first_h1=True,
              h1_title="External search log, novelty evidence and venue verification")
    page_break(doc)
    render_md(doc, P["choices"])
    render_md(doc, P["limits"])
    page_break(doc)
    render_md(doc, P["trace"])
    page_break(doc)
    add_heading(doc, "Appendix: progress record", 1)
    p = doc.add_paragraph()
    add_inline(p, "Verbatim copy of `research/PROGRESS.md`, the checklist updated after each step so that the "
                  "work could resume after an interruption.")
    render_md(doc, read(R / "PROGRESS.md"), skip_first_h1=True, level_map={1: 2, 2: 2, 3: 3, 4: 4})
    out = R / "Literature_Review_and_Research_Log.docx"
    doc.save(out)
    return out


if __name__ == "__main__":
    print(build_doc1())
    print(build_doc2())
