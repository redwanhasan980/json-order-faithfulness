# RAG Thesis Hypotheses — Revision 2 (22 November 2026)

Prepared for: discussion with the thesis advisor.
Constraint assumed throughout: one RTX 4080 (16 GB VRAM), 32 GB RAM, dual-boot Linux, no cloud GPU, no paid
APIs. "Feasible" below means inference on models up to ~9B (4-bit) and LoRA/QLoRA fine-tuning up to ~4B.

This file supersedes `hypotheses.md` and `ranking.md` (kept unchanged for the record). Section 3 gives a verdict on
every old hypothesis H01–H15.

---

## 0. Final verdict after the third verification pass (22 Nov 2026)

**Three options pass all five fixed criteria: A (hybrid readers) and E (honest citations) equally, then B (pixels vs.
the token tax).** C fails the new-method criterion and strains the hardware. D is dropped (Bengali no longer
required). Letters keep their earlier meanings; E is new.

Fixed selection criteria:
1. **Hardware:** one RTX 4080 (16 GB), 32 GB RAM, no cloud GPU. Software is not a constraint.
2. **A new method:** tested against a published baseline; a loss is still a reportable result.
3. **Novelty:** searches dated 22 Nov 2026 found no paper testing the exact claim.
4. **Impact:** the answer would change what practitioners or researchers do.
5. **Falsifiable:** every prediction has a stated failure condition.

| Option | New method | Fits one RTX 4080? | Novelty after re-check | Verdict |
|---|---|---|---|---|
| A. Hybrid readers | Query Anchoring, Address-LoRA, reader-head self-reranking and gate | Yes, 40-60 GPU-h | High | **Passes all five** |
| E. Honest citations | Counterfactual sensitivity by attribution patching, copy-head evidence, provenance probe; relabel or regenerate flagged citations | Yes, 40-70 GPU-h | High (anchor paper calls it "the open problem") | **Passes all five** |
| B. Pixels vs. the token tax | Budget-aware text-or-image router, per-script rendering for RAG budgets, render-reading LoRA | Yes, 60-90 GPU-h | Medium (See the Text, Glyph, LensVLM cover general/English cases) | **Passes, weaker novelty** |
| C. Low-rank agentic RL | Mostly a study | Barely, 250-350 GPU-h | Medium-low | Fails new-method criterion |
| D. Translate, retrieve, or answer | 3-way gate | Yes | Medium | Dropped |

Drop an option only if a paper tests its exact claim, or its first two weeks of pilots show no effect at all; then
move to the next in the order A or E, then B.

### Option A - literature review and cross-check
No paper found tests distractor RAG, question placement or query-building interventions in hybrid readers.
- *Position bias and distractors (transformers only):* Lost in the Middle (TACL 2024, 2307.03172); Found in the Middle
  (2406.16008); The Power of Noise (SIGIR 2024, 2401.14887); The Distracting Effect (ACL 2025); Do RAG Systems Really
  Suffer From Positional Bias? (EMNLP 2025, 2505.15561).
- *Retrieval in recurrent/hybrid models (synthetic or no causal mechanism):* Zoology (2312.04927); Just Read Twice
  (2407.05483); Retrievit (TMLR 2026, 2603.02874); In-Context Learning Beyond Transformers (ACL Findings 2026,
  2510.23006); Mixing Matters (NeurIPS 2026, 2610.31135).
- *Mechanisms and fixes in hybrids (no distractor RAG):* Who Asks, Who Answers (2611.01909); Massive Activations in
  Hybrid Linear Attention (2608.12149, training-free spike-to-plateau fix: a required baseline); Attention Amnesia
  (EMNLP 2026, 2606.11052: fine-tuning damages hybrid recall, so Address-LoRA must report NIAH recall before/after);
  Differential Mamba (2507.06204).
- *Attention heads as retrievers (transformers only):* Retrieval Head (ICLR 2025, 2404.15574); In-Context Re-ranking
  (ICLR 2025, 2410.02642); QRHead (EMNLP 2025, 2506.09944); Contrastive Retrieval Heads (2510.02219).

### Option E - Did the model use what it cited? Honest citations in RAG
**Claim.** Internal signals (copy-head attention to the cited span; sensitivity of the claim to the passage's
*content*) separate "used" from "knew" well enough to act on, where output-only detectors cannot.

**Anchor and gap.** Cited but Unused (2611.17161, 12 Nov 2026): counterfactual value substitution on Qwen2.5-Instruct
0.5B-14B and Llama-3.1-8B over ASQA, ELI5, QAMPARI; 1.2-15.7% of cited claims come from memory, rising with size. Ten
detectors tested; best (context contrast) about 0.79 AUROC, which "measures what the model knew rather than what it
used, and separating those remains the open problem"; "still not accurate enough to act on". Attention and
hidden-state methods were "cited but not run"; no probe on counterfactual labels or gradient approximation was
tested. Their protocol covers only numeric values (16.5-70% of answers).

**New methods.** (1) Counterfactual sensitivity by attribution patching: estimate the claim's log-prob change if the
cited value were swapped, in one forward and one backward pass (second-order correction where needed). (2) Copy-head
evidence: attention from claim tokens to the cited span, heads chosen on a calibration set. (3) Provenance probe on
hidden states trained on counterfactual labels; test transfer across sizes and families. (4) Honest citing: relabel
memory-based claims or regenerate them grounded; report citation precision against coverage. Also extend the
counterfactual protocol from numbers to entities and dates.

**Predictions and failure conditions.** E1: sensitivity beats the best output contrast by at least 0.05 AUROC (fails
if under 0.02). E2: combined signals reach at least 0.85 AUROC and 90% precision at 50% recall (fails if none reaches
0.82). E3: probes transfer within a family, not across (fails if no within-family transfer). E4: memory-based
citation is more common for popular entities (reuses the repo's PopQA popularity code). E5: honest citing raises
citation precision with at most 10% citation loss (fails if the gain is under 5 points). A negative E1/E2 result is
still publishable.

**Design and feasibility.** Same models and datasets as the anchor (directly comparable), plus Qwen3.5 as a hybrid
contrast. Baselines: the anchor's ten detectors, MIRAGE, ContextCite, FACTUM, LUMINA, ReDeEP. Counterfactual labels
about 30-50 GPU-h; gradient methods on models up to 4B in bf16 or 7-8B in 4-bit; 14B inference only in 4-bit.

**Literature review and cross-check.** Two 2026 papers call used-vs-knew unsolved; none tests internal signals
against counterfactual provenance labels.
- *Measuring citation faithfulness:* ALCE (EMNLP 2023, 2305.14627); Correctness is not Faithfulness (ICTIR 2025,
  2412.18004, up to 57% post-rationalized); Attributable Post-Rationalization (2609.23053, RL does not fix it);
  Cited but Unused (2611.17161).
- *Context attribution (fails when the fact is also in the weights):* ContextCite (NeurIPS 2024, 2409.00729);
  AttriBoT (ICLR 2025, 2411.15102); SelfCite (2502.09604); MIRAGE (EMNLP 2024, 2406.13663); How Context Attribution
  Handles What the Model Already Knows (2607.23804: adapted methods "cannot do the disentanglement").
- *Internal context-vs-memory signals (target hallucination, not provenance):* ReDeEP (ICLR 2025, 2410.11414); LUMINA
  (ICLR 2026, 2509.21875); FACTUM (ECIR 2026, 2601.05866); latent probing for faithful RAG (ACL 2026, 2510.12460).
- *Causal tools:* attribution patching (Nanda 2023); When Attribution Patching Lies (2606.09899).

**Risks.** A model can know and use a fact at once, so "used" is hard to define; the counterfactual protocol is the
operational definition. Concurrent work is likely, so post a preprint early.

### Option B - literature review and cross-check
Narrowed: Glyph (ACL 2026, 2510.17800) already searches rendering settings per script and trails text by 5-11 points
on Bengali, Hindi and Odia MMLU. Open: RAG under a fixed token budget, where compression savings and reading losses
trade off per script. Per-script rendering becomes a baseline step; the contribution is the per-script crossover and
the budget-aware router.
- *Pixel LMs:* PIXEL (ICLR 2023, 2207.06991); MIXAR (2604.11575).
- *Visual-text compression:* DeepSeek-OCR (2510.18234); Glyph; See the Text (2510.18840, 13 languages, larger savings
  for low-resource); VTCBench (2512.15649, English-only); LensVLM (2605.07019, English); Text or Pixels? (2510.18279).
- *Optical/visual RAG (no cross-script study):* PixelRAG (2606.28344); RAGOCR (2608.00765); OpticalRAG (2611.13675);
  ColPali (2407.01449); VisRAG (2410.10594).
- *Token tax and multilingual reading:* Tokenizers Introduce Unfairness Between Languages (NeurIPS 2023, 2305.15425);
  The Indic Token Tax in 2026 (2611.13058); MIRACL-VISION (2505.11651); Retrieval or Representation? (2603.04238).

### Rejected while searching for more options
Steering vectors replacing search RL (2509.06608, 2610.22316); hybrid recurrent memory for KV eviction (GateSight
2610.14754, DeltaS 2609.27470, PACE 2611.10240); quantization-aware retrieval gating (2506.12044, 2508.16785); hybrid
state as document embedding (EmbeddingRWKV 2601.07861, Mamba Retriever 2408.08066); layer-targeted RL in hybrids
(Where Should LoRA Go? 2604.22127); diffusion-LM evidence-first decoding (2511.21338, 2606.23567, 2511.05563).

Sections 1-7 below are the first-pass write-up, kept for detail; where they conflict with this section, this
section wins.

---

## 1. Bottom line

The field moved fast in 2026. Almost every "obvious" RAG idea now has a paper, often from the last three months.
Novelty therefore has to come from **intersections**: a 2026 SOTA finding × an axis its authors did not test
(new architecture, low-resource script, single-GPU scale). The four options below each sit on such a gap, and
each gap was checked with several differently-worded searches up to 22 Nov 2026.

| Option | One-line claim | Novelty | Compute risk | Extra effort | Best if your advisor values… |
|---|---|---|---|---|---|
| **A. Hybrid readers** | In the new hybrid linear-attention models (Qwen3.5, Granite-4.0-H), RAG failures under distractors come from how linear layers *build the query*, not from the lookup — so simple, targeted fixes work for hybrids but not transformers | **High** (two anchor papers from Oct–Nov 2026; the gap is stated by one of them) | Low (inference + small LoRA, ~40–60 GPU-h) | Interpretability tooling | Novelty, top-venue potential, short time to first result |
| **B. Pixels vs. the token tax** | Rendering retrieved Bengali passages as images removes Bengali's 2–4× token tax, so "optical RAG" helps Bengali far more than English — *if* the VLM can read Bengali script, which a cheap LoRA can fix | **Med-High** | Low-Med (~60–90 GPU-h) | Building a small real-document benchmark | Local impact, a dataset contribution, multimodal RAG |
| **C. Low-rank agentic RL** | Training a small search agent with RL is a very low-rank update (rank-1 LoRA ≈ full fine-tuning), and this holds across scales — so agentic-search RL fits on one consumer GPU | **Medium** | **High** (~250–350 GPU-h, RL instability) | RL engineering | Agentic RL, industry relevance |
| **D. Translate, retrieve, or answer?** | For Bengali questions, much of what looks like "retrieval benefit" is really "language-access benefit" that self-translation recovers without retrieval; a 3-way gate beats the usual 2-way gate | Medium | Low (~30–50 GPU-h) | Translation of PopQA | Continuity with the existing code (TARG gates, PopQA, Bengali arm) |

**My recommendation:** A as the core thesis if the goal is a strong paper; B if the goal is a Bengali-focused thesis
with a dataset. D is the safe fallback and can be bolted onto A or B as a short chapter. C is the most
exciting to industry but the riskiest on one GPU.

---

## 2. Where the field is (Nov 2026) — what top labs are doing

- **Agentic search replaced one-shot RAG as the default framing.** RL-trained search agents (Search-R1 lineage)
  are now a crowded field. Recent attention has shifted to the *search interface*:
  - Direct Corpus Interaction (grep/read instead of embeddings, NeurIPS 2026) and GrepSeek, which trains Qwen3.5-9B for it.
  - SearchWeaver (Oct 2026), which auto-optimises the interface and lifts GPT-5.4-nano on BrowseComp-Plus from 71.6% to 78.4%.
  - IndexAct (Oct 2026), which exposes set operations over an inverted index.
  - A VentureBeat Q1-2026 survey reports standalone vector DBs losing share while hybrid retrieval intent tripled.
- **Compute is moving from query time to index time.** Karpathy's "LLM wiki" pattern (compile the corpus once
  into pages) went viral. "RAG Deserves an Index" (CIDR 2027 submission) and WiCER study it, and WiCER shows
  compilation can catastrophically lose facts.
- **Context compression.**
  - Meta Superintelligence Labs' REFRAG feeds pre-computed chunk embeddings to the decoder, with an RL policy that expands a few chunks (reported 30.85× faster time-to-first-token).
  - DeepSeek-OCR and Zhipu's Glyph started "optical" compression: render text as an image and read it with a VLM.
  - Optical RAG followed in 2026: PixelRAG, RAGOCR, OpticalRAG.
- **Retrieval theory.** Google DeepMind's LIMIT (ICLR 2026) proved single-vector embeddings cannot represent all
  top-k sets. 2026 theory papers now prove exponential separations for multi-vector retrieval.
- **Knowledge in weights vs. context.** Stanford's Cartridges (ICLR 2026) trains a small KV cache per corpus.
  Parametric RAG (DyPRAG, ICLR 2026) maps documents to LoRA weights. Thinking Machines' "LoRA Without Regret"
  showed RL needs very little capacity (rank-1 LoRA matches full fine-tuning).
- **Architecture shift that RAG research has not caught up with.** Most strong small open models in 2026 are
  *hybrid linear-attention* models:
  - Qwen3.5 0.8B–9B (released 2 Mar 2026) uses Gated DeltaNet and full attention at a 3:1 ratio, with native multimodality and 262K context.
  - IBM Granite 4.0 is a Mamba-2 hybrid. Granite 4.0 Nano ships hybrid and pure-transformer twins at 1B and 350M, trained with the same recipe.
  - Kimi Linear and Nemotron-H are further hybrids.

  RAG best practices (prompt layout, number of passages, ordering, gating) were all established on transformers.
- **Multilingual/low-resource.**
  - Cross-lingual BrowseComp-Plus (Jun 2026) shows deep-research agents collapse on low-resource evidence.
  - "The Indic Token Tax in 2026" (Nov 2026) measures 1.6–2.6× token cost for most Indian languages on GPT-4o's tokenizer and 3–9× on several open tokenizers.
  - In NVIDIA's MIRACL-VISION, visual retrievers score 0.24–0.38 NDCG@10 on Bengali versus 0.82–0.86 for text retrievers.

---

## 3. Verdicts on the old hypotheses (H01–H15)

The old set was mostly "does effect X depend on factor Y" studies inside adaptive retrieval, a sub-area that is now
saturated: a 35-method benchmark (Moskvoretskii et al., ACL 2025), TARG, E02, E03, E44, E65, SURE-RAG (May 2026), and
gating for reasoning models (ReaLM-Retrieve). That is why they felt weak.

| ID | Old claim (short) | Verdict | Reason / new evidence |
|---|---|---|---|
| H01 | Adaptive retrieval's advantage depends on retriever quality | **Demote** | Saturated sub-area; keep only as a sub-analysis inside Option D |
| H02 | TARG's results don't survive replication | **Keep as warm-up only** | A reproduction, useful to build the pipeline; reused in Option D |
| H03 | Instruction tuning degrades entropy gating | **Drop** | Generic effect already known (E04); narrow |
| H04 | Post-retrieval scores beat pre-retrieval uncertainty | **Drop** | Largely covered by E03 (CIKM 2026) |
| H05 | Method rankings change on non-memorised questions | **Drop** | SeedRG (E61), PhantomWiki, "Cited but Unused" (Nov 2026) |
| H06 | Reader size × memory representation | **Drop** | E57, MemDelta (E63), "Correct Answers from Insufficient Histories" (Nov 2026); memory evaluation is crowded |
| H07 | Training-free gating removes over-search in RL agents | **Drop** | Search-G1 (necessity-gated reward, Aug 2026), AutoSearch (adaptive depth), TASR, E32 |
| H08 | Thought budgets in RL search agents | **Drop** | Adjacent knobs covered (E14, E19, E20) |
| H09 | GraphRAG advantage is a corpus-scope effect | **Drop** | Same-corpus comparisons exist (E08, P11) |
| H10 | GraphRAG judge vs ground truth | Already dropped | E45 |
| H11 | Reranker × context scaling | **Drop** | E53, E54 |
| H12 | Constraint count × dense deficit | **Park** | 2026 theory wave plus SMART (training-free single→multi-vector) make the end-to-end version incremental |
| H13 | Q-RAG Q-values as stopping signal | **Drop** | Narrow; Stop-RAG, TASR |
| H14 | Retrieval need is model-specific | **Fold in** | Cheap analysis; reusable inside Option A or D |
| H15 | Robustness fine-tuning removes gating benefit | **Park** | Could return as an extension of Option A's LoRA intervention |

---

## 4. The four hypotheses

### Option A — How hybrid linear-attention models read retrieved evidence

**Claim.** In hybrid readers, RAG errors under distractors are mainly *addressing errors*. The linear-attention
layers build the query that the few softmax layers use for lookup, and distractor text corrupts that query. Hence
(i) putting the question *before* the passages helps hybrids much more than transformers. Also, (ii) restoring the
query-building block's output repairs most hybrid errors. Finally, (iii) a training-free signal read from the
softmax "reader" layers predicts when the answer will be wrong.

**Why now.** Two papers from the last six weeks set this up and leave the gap open:
- **Mixing Matters** (NeurIPS 2026, arXiv 2610.31135).
  - It measures evidence-position bias across Transformer, Mamba and hybrid models on the 10-document
    Lost-in-the-Middle task. It tested Pythia, Mamba/Mamba-2, NVIDIA Mamba2-hybrid-8B, Nemotron-H, Llama-3.1 and
    Qwen2.5, but *no Qwen3.5, no Granite 4.0 and no Gated DeltaNet*.
  - It ran no patching or intervention. It says "current evidence does not establish a causal mechanism", and its
    hybrid-vs-pure contrast was not significant.
  - Its future work explicitly lists matched architectures, "targeted interventions on how evidence is retained
    and used", and "retrieval-augmented generation".
  - Question placement appears only as a 200-question appendix check, and it moved the bias.
- **Who Asks, Who Answers** (Nov 2026, arXiv 2611.01909).
  - It finds an Encode→Address circuit in Qwen3.5 (0.8B–27B) and Granite-4.0 (1B, 7B), in which linear attention
    builds the query and softmax attention does the lookup.
  - It uses causal patching, but *only on a synthetic 8-pair key–value dictionary*: no natural text, no
    distractors, no RAG. Its code is public.
- **Twins exist.** IBM's Granite 4.0 Nano ships hybrid and transformer versions at 1B and 350M with the same
  recipe. That is the controlled comparison Mixing Matters asked for. Parameter counts differ slightly, so report them.
- **JRT-Prompt** ("Just Read Twice", Hazy Research 2024) showed that recurrent models need the query early. Nobody
  has tested this on modern hybrids in RAG.

**Sub-hypotheses and falsifiable predictions**

| ID | Prediction | Test | Kill criterion |
|---|---|---|---|
| A1 | Hybrids show weaker primacy and stronger recency than their matched transformer twins | Gold-position sweep, Granite-4.0-H-1B vs Granite-4.0-1B (and the 350M pair) | No position × architecture interaction after Holm correction |
| A2 | Question-first or question-sandwich layouts help hybrids significantly more than transformers | 3 layouts × architecture, paired bootstrap on the interaction | Interaction CI contains 0 |
| A3 | Patching the Address-block output from a gold-only run into a distractor run restores far more errors than patching other blocks | Activation patching on ≤4B models, 300–500 items | Address block not better than a random linear block |
| A4 | Softmax reader-layer attention concentration on passages predicts correctness better than output entropy (TARG-style) | AUROC with bootstrap CIs | ΔAUROC ≤ 0 |
| A5 | LoRA on the Address-block layers only recovers most of the gain of full-layer LoRA on distractor QA | Small LoRA runs on 0.8B/2B | Address-only LoRA < 50% of the full-LoRA gain |

Even if A2/A3 fail, the result is publishable. It would be the first systematic RAG study of Qwen3.5 and Granite-4
hybrids against matched twins, and the mechanism would be shown absent.

**Design.**
- **Models:**
  - Qwen3.5-0.8B, 2B, 4B and 9B (4-bit).
  - Granite-4.0-H-1B vs Granite-4.0-1B, and H-350M vs 350M (matched twins).
  - Transformer references: Qwen3-1.7B, 4B and 8B.
- **Data:**
  - Lost-in-the-Middle NQ (10/20/30 docs).
  - HotpotQA distractor setting.
  - MuSiQue.
  - "Hard distractor" sets from E5 top-k without gold, following Amiraz et al. (ACL 2025).
- **Conditions:** gold position × number of distractors × question layout (after / before / both / JRT repeat).
- **Mechanistic tools:** the LinearQuery code from Who Asks, Who Answers; nnsight or plain PyTorch hooks.
- **Statistics:**
  - Paired bootstrap with 10k resamples.
  - Logistic mixed-effects models (question random effect) for the interactions.
  - Holm correction.
  - Pre-register predictions A1–A5 before running the held-out split, as Mixing Matters did.

**RTX 4080 feasibility.** Inference only for A1–A4. Prompts of 2–6k tokens on ≤9B models run comfortably in vLLM,
which supports both hybrid families. Patching runs on ≤4B in bf16. Budget: ~20–30 GPU-h behavioural, ~10–20 GPU-h
mechanistic, ~5–10 GPU-h LoRA.

**Ties to your earlier work.** A4 is a training-free post-retrieval gate, so the selective-retrieval idea carries
over. It is applied to a new architecture with a mechanistic justification.

**Contribution / venue.** First causal account of RAG behaviour in hybrid readers, plus practical layout rules for
the models people actually deploy. Venue targets: ACL/EMNLP main or Findings, BlackboxNLP, or a NeurIPS workshop.

**Risks.**
- Someone else follows up Mixing Matters quickly, so post a preprint early.
- Hooking Gated DeltaNet kernels may need custom code; the public LinearQuery code reduces this.
- The effects may be small at 1B, so include the 4B/9B Qwen models.

---

### Option B — Pixels pay no token tax: optical context for Bengali RAG

**Claim.** In RAG the context budget is spent in tokens. Bengali text costs 2–4× more tokens than English in
common open tokenizers, while the vision-token cost of a rendered page barely depends on the script. So at a fixed
budget, rendering retrieved passages as images should help Bengali much more than English. The catch is that
current VLMs read Bengali script poorly, which shows up as weak Bengali visual retrieval in MIRACL-VISION. The
outcome is a crossover, and a cheap LoRA on synthetic renders should move it.

**Why now.**
- Optical RAG is a 2026 trend, but every paper is English-centric:
  - PixelRAG (Jun 2026): Wikipedia screenshots beat text, with up to 3× token savings.
  - RAGOCR (Aug 2026): medical QA, 1/8 of the tokens.
  - OpticalRAG (Nov 2026): LongBench-v2 with 16 injected tokens.
  - Glyph and LensVLM: long-context compression.
- The closest prior work is "See the Text" (Oct 2025). It shows that vision-centric tokenization compresses
  low-resource languages more than English (4.43× for English vs 13.05× for Georgian), but on general tasks, not
  RAG budgets, and not Bengali's conjunct-heavy script.
- Bengali documents in the wild add a second argument for pixels:
  - Many government and press PDFs use legacy Bijoy/SutonnyMJ encodings, so text extraction returns Latin
    gibberish.
  - Scans need OCR.
  - Pixels bypass both problems.
- Existing Bengali document benchmarks are about understanding (KhatianDoc for land records, BaFCo for forms at
  ECCV 2026, BanglaWild for scene text), not corpus-level RAG.
- NayanaIR/NetraEmbed (Dec 2025) covers multilingual *retrieval* embeddings but not optical *reading* under a token
  budget.

**Sub-hypotheses**

| ID | Prediction | Test |
|---|---|---|
| B1 | Token-tax ratio (Bengali/English text tokens for the same content) is ≥2× in Qwen3.5's tokenizer, while vision tokens at equal legibility differ by ≤20% | Parallel passages (XHotpotQA evidence, or HotpotQA passages machine-translated with IndicTrans2), rendered with proper complex-script shaping (HarfBuzz/Pango or PIL+libraqm) |
| B2 | The budget at which optical RAG overtakes text RAG is lower for Bengali than for English, provided the VLM's Bengali character error rate (CER) on renders is below a threshold | QA accuracy vs context budget (1k/2k/4k/8k tokens), text vs optical, both languages |
| B3 | A LoRA trained only on synthetic rendered Bengali (no human labels) lowers CER and shifts the Bengali crossover to a smaller budget | QLoRA on Qwen3.5-2B/4B; CER and QA before/after |
| B4 | On real Bengali documents (scans, Bijoy PDFs), pixel-based retrieval and reading beat extract-then-OCR text pipelines by a large margin | New small benchmark: ~300–500 questions over ~1–2k real pages (circulars, textbooks, newspapers) |

**Design.**
- **Readers:** Qwen3.5-2B, 4B and 9B, all natively multimodal. Optionally Gemma-3 as a second family.
- **Retrievers:**
  - Text: bge-m3 or multilingual-e5.
  - Visual: ColQwen2 or NetraEmbed.
- **Data:**
  - XHotpotQA (24 languages incl. Bengali, parallel questions with fixed evidence).
  - TyDi QA-GoldP Bengali.
  - MIRACL bn.
  - The new real-document set for B4.
- **Metrics:** EM/F1, CER, tokens per question, latency and VRAM on the 4080.

**RTX 4080 feasibility.** ~40–60 GPU-h for B1–B2 inference, ~10–20 GPU-h for B3 QLoRA. B4 is mostly human effort:
2–4 weeks of collection and question writing, which is realistic for a native speaker.

**Contribution / venue.** First cross-script study of optical RAG; an open Bengali real-document RAG benchmark; a
recipe for low-resource visual reading. Venue targets: ACL/EMNLP Findings, LREC-COLING, the BLP workshop, or a
multimodal workshop. A dataset contribution is a safe thesis floor.

**Risks.**
- If Qwen3.5 small models already read Bengali well, B3 shrinks. The B1–B2 crossover is still a result.
- Rendering Bengali wrongly (broken conjuncts) would invalidate everything, so validate the renders by eye first.

---

### Option C — Is agentic-search RL low-rank? A single-GPU study across scales

**Claim.** Outcome-reward RL conveys only about one bit per episode, so the change it makes to a search agent is
very low-rank. Rank-1 LoRA should reach ≥90% of the full-fine-tuning gain, and this should hold from 0.8B to 2B–4B.
The reward-shape finding of the anchor paper (EM-only reward is worst at 0.8B) may flip at larger scale.

**Why now.**
- Thinking Machines' "LoRA Without Regret" showed rank-1 LoRA matches full fine-tuning in policy-gradient RL, but
  on math-style tasks.
- A Dec 2025 PEFT-for-RLVR study (arXiv 2512.23165) found rank-1 *underperforms* there. That is an open
  disagreement to settle in the agentic setting.
- "RL with Verifiable Rewards for Small Search Agents" (Sep 2026, arXiv 2609.28765) trained Qwen3.5-0.8B with GRPO
  plus Wikipedia search on a 4-GPU node and raised held-out EM from 0.092 to about 0.27–0.31. It lists
  single-model, single-scale scope as its main limitation, and it gives you a full-fine-tuning reference point for
  the same model.
- No paper found in this search sweeps LoRA rank × model scale for multi-turn search RL. The nearest is a 2026
  controlled study of SFT vs RL for tool calling (arXiv 2609.17848), which compares training methods rather than ranks.

**Sub-hypotheses.**
- **C1 (rank):** rank-1 ≥ 90% of the full-FT gain on the 7-benchmark suite at 0.8B.
- **C2 (scale):** the rank needed does not grow from 0.8B to 2B/4B.
- **C3 (what changes):** RL gains are explained mostly by search *policy* (calls per question, query–gold overlap,
  stopping), not by knowledge. Measure the behaviour metrics and the LoRA weight-update spectrum.
- **C4 (reward × scale):** the EM-only reward's deficit at 0.8B shrinks at larger scale.

**Design.**
- Same task as the anchor paper (MuSiQue training, 7-benchmark evaluation).
- Ranks {1, 8, 64} plus full fine-tuning (0.8B only), 2 seeds, Qwen3.5-0.8B and 2B, with 4B via QLoRA if time
  allows.
- Retriever: BM25 (Pyserini) or a cached E5 IVF-PQ index. A flat 21M-passage index does not fit in 32 GB RAM.
- Frameworks: verl or verl-agent (LoRA plus multi-turn), or TRL GRPO with custom rollouts. A public single-24 GB-GPU
  Qwen3-1.7B search-agent recipe (agentrl-search) shows it is doable.

**RTX 4080 feasibility.** This is the tight one. Expect ~12–24 GPU-h per run and ~14 runs, so ~250–350 GPU-h, about
2–3 weeks of continuous GPU time. Use cached retrievals, short horizons (≤4 turns) and small groups (G=4–5).

**Contribution / venue.** Settles a live disagreement about LoRA in RL, in the agentic setting; a reproducible
consumer-GPU recipe. Venue targets: Findings, or a workshop on efficient or agentic RL.

**Risks.** RL instability and engineering time. If full fine-tuning of 0.8B does not fit, compare against the anchor
paper's published numbers instead. That is weaker but still valid.

---

### Option D — Translate, retrieve, or answer? Decomposing retrieval benefit for Bengali

**Claim.** For a Bengali question, retrieval helps for two different reasons. One is *missing knowledge*. The other
is *language access*: the model knows the fact in English but cannot reach it in Bengali. Self-translation (ask in
English internally) recovers the second for free.

Predictions:
1. A large share (target >40%) of RAG's gain on mid- and high-popularity entities is recoverable by self-translation alone.
2. English-side popularity predicts Bengali closed-book failure better than Bengali-side popularity.
3. TARG-style token-uncertainty gates are miscalibrated on Bengali drafts, because high tokenizer fertility dilutes
   per-token entropy; word-level aggregation fixes this.
4. A 3-way gate (answer / self-translate / retrieve) matches always-retrieve accuracy with fewer retrievals than a 2-way gate.

**Closest prior work.**
- "Translate, Search, or Answer" (Kazakh, MDPI BDCC 2026) built a cost-aware 3-way router for Kazakh. Only its
  abstract was read, so check the full text for any gain decomposition or gate calibration before claiming them as new.
- Papers on cross-lingual knowledge barriers (arXiv 2406.16135) and on cross-script knowledge transfer in reasoning
  models (arXiv 2603.17070).
- WILA-PopQA (popularity-matched multilingual QA).
- Novelty is therefore **moderate**. The decomposition and the fertility-dilution mechanism are the new parts.

**Design.**
- PopQA translated to Bengali with IndicTrans2/NLLB, plus a manually checked subset.
- Popularity from both English and Bengali Wikipedia pageviews.
- Readers: Qwen3.5-4B and 9B, plus one non-Qwen model.
- Bengali Wikipedia index: ~1–2M passages; a flat bge-m3 index fits in RAM.
- Conditions:
  - closed-book in Bengali;
  - closed-book with self-translation;
  - RAG with Bengali passages;
  - RAG with English passages.

**RTX 4080 feasibility.** ~30–50 GPU-h inference; reuses `src/signals/uncertainty.py`, the gate scoring, bootstrap
and plots already in this repository.

**Contribution / venue.** A clear decomposition and a better gate for low-resource RAG. Venue targets: BLP workshop,
Findings, or LREC. It works best as a chapter attached to A or B, or as the whole thesis if the time is short.

---

## 5. Multiple-choice menu for the advisor meeting

1. **Pick the core:**
   - (a) A, hybrid readers: highest novelty, lowest compute.
   - (b) B, optical Bengali RAG: local impact and a dataset.
   - (c) C, low-rank agentic RL: industry-relevant, high compute risk.
   - (d) D, translate-retrieve-answer: safest, continues the existing code.
2. **Add a second chapter?**
   - A + D4 (gates). D4 reuses A's attention signal idea on Bengali.
   - B + D1 (decomposition). This shares the Bengali data.
   - None.
3. **Questions to settle with the advisor:**
   - How many months remain, and is a preprint expected?
   - Is mechanistic interpretability acceptable as a thesis method?
   - Does a new dataset count as a contribution in this department?
   - Must the thesis include a Bengali component?

**Suggested plan if A is chosen.**
- Week 1–2: reproduce Mixing Matters on Granite twins.
- Week 3–4: A1/A2 sweeps on Qwen3.5.
- Week 5–7: patching (A3).
- Week 8: gate (A4).
- Week 9–10: Address-block LoRA (A5).
- Then writing.

---

## 6. Ideas checked and rejected (so you can answer "has this been done?")

| Idea | Killed by |
|---|---|
| Do RL search agents really use retrieved evidence? (counterfactual corpus) | Search-G1 (2608.07531), RAG-Stress (2610.11183), Beyond Correctness (TMLR 2026), Cited but Unused (2611.17161) |
| LLM-wiki / ingest-time compilation for small models | WiCER (2605.07068), LLM-Wiki retrieval (2605.25480), RAG Deserves an Index (2608.20845), ingest-time fact compilation (2609.29661) |
| Pre-computed state/KV caching for hybrid models in RAG | LinearKV (2608.11231), Tail-Replay (2608.30310), DASC (2608.30386), Suffix Replay (2609.33477) |
| Evidence position bias across sequence mixers | Mixing Matters (2610.31135), now used as the anchor of Option A |
| Parametric RAG / documents → LoRA | DyPRAG (ICLR 2026), MergePRAG, DistilledPRAG, LoRA latent routing (2511.17044) |
| Cartridges as retrievable memories | Cartridges (ICLR 2026), Cartridges++ (2609.35621), composition costs (2608.30647) |
| Training-free selective expansion for compressed context (REFRAG-lite) | Selective context compression (2611.16384), two-stage soft compression (2609.05152) |
| Diffusion LMs as RAG readers | SARDI (ICML 2026), DLLM-Searcher (2602.07035), "Masks can be distracting" (2511.21338); possible but tooling-heavy |
| grep / direct corpus interaction for small models | GrepSeek (Qwen3.5-9B, Qwen3-4B), "A New Role for Relevance" (2607.24223) |
| Search-interface design | SearchWeaver (2610.29250), IndexAct (2610.07960) |
| Multilingual language-preference bias | LAURA (ACL Findings 2026), DELTA (2601.02956), All Languages Matter (2604.20199) |
| Cross-lingual deep research | XBCP (2606.15345), MARS (2611.09090) |
| Bengali visual document retrieval embeddings | NayanaIR / NetraEmbed (M3DR, 2512.03514); folded into Option B4 instead |
| Optical RAG (English) | PixelRAG (2606.28344), RAGOCR (2608.00765), OpticalRAG (2611.13675) |
| Query decomposition vs the LIMIT bound | SMART (2605.24938) and the 2026 multi-vector theory papers |
| Think-or-retrieve budget allocation | ThinkRetrieve (2608.10928), ReaLM-Retrieve (2604.26649) |
| Memory / knowledge-base poisoning | AgentPoison (NeurIPS 2024), SMSR (2606.12703) |

**Caveat.** Novelty was checked by web search up to 22 Nov 2026. Re-check arXiv weekly once a topic is chosen,
and post an early preprint: Options A and B build on papers that are weeks old.

---

## 7. Key sources

- Mixing Matters — https://arxiv.org/abs/2610.31135 · code https://github.com/beingamanforever/Mixing-Matters
- Who Asks, Who Answers — https://arxiv.org/abs/2611.01909 · code https://github.com/yuang-chen/LinearQuery
- Just Read Twice — https://arxiv.org/abs/2407.05483
- Granite 4.0 Nano (matched twins) — https://www.marktechpost.com/2025/10/29/ibm-ai-team-releases-granite-4-0-nano-series-compact-and-open-source-small-models-built-for-ai-at-the-edge/
- Qwen3.5 small models — https://huggingface.co/docs/transformers/en/model_doc/qwen3_5
- PixelRAG — https://arxiv.org/abs/2606.28344 · RAGOCR — https://arxiv.org/abs/2608.00765 · OpticalRAG — https://arxiv.org/abs/2611.13675
- See the Text (vision-centric tokenization) — https://arxiv.org/abs/2510.18840
- The Indic Token Tax in 2026 — https://arxiv.org/abs/2611.13058
- MIRACL-VISION — https://arxiv.org/abs/2505.11651 · M3DR/NetraEmbed — https://arxiv.org/abs/2512.03514
- XHotpotQA — https://arxiv.org/abs/2608.27481 · KhatianDoc — https://arxiv.org/abs/2609.03597
- LoRA Without Regret — https://thinkingmachines.ai/blog/lora/
- RLVR for Small Search Agents — https://arxiv.org/abs/2609.28765 · PEFT for RLVR — https://arxiv.org/html/2512.23165
- SFT or RL for Tool-Calling Agents — https://arxiv.org/html/2609.17848
- Translate, Search, or Answer (Kazakh) — https://www.mdpi.com/2504-2289/10/8/278
- Cross-lingual knowledge barriers — https://arxiv.org/abs/2406.16135
- REFRAG overview — https://datasciencedojo.com/blog/refrag-metas-breakthrough-in-rag/
- LIMIT — https://github.com/google-deepmind/limit · multi-vector separation — https://arxiv.org/abs/2608.21494
- Cartridges — https://arxiv.org/abs/2506.06266 · DyPRAG — https://openreview.net/forum?id=sbIyZoPKJW
- Direct Corpus Interaction — https://arxiv.org/abs/2605.05242 · GrepSeek — https://arxiv.org/abs/2605.29307
- SearchWeaver — https://arxiv.org/abs/2610.29250 · IndexAct — https://arxiv.org/abs/2610.07960
- BrowseComp-Plus — https://aclanthology.org/2026.acl-long.1023/ · XBCP — https://arxiv.org/abs/2606.15345
- RAG Deserves an Index — https://arxiv.org/abs/2608.20845 · WiCER — https://arxiv.org/abs/2605.07068
- VentureBeat on the compilation layer — https://venturebeat.com/data/the-rag-era-is-ending-for-agentic-ai-a-new-compilation-stage-knowledge-layer-is-what-comes-next
- Search-G1 — https://arxiv.org/abs/2608.07531 · Cited but Unused — https://arxiv.org/abs/2611.17161
- LinearKV — https://arxiv.org/abs/2608.11231 · SARDI — https://arxiv.org/abs/2606.06474
