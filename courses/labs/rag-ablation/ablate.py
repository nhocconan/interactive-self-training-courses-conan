#!/usr/bin/env python3
"""Offline RAG ablation harness (stdlib only):
Compares Vector-only (simulated semantic topic + soft bag-of-words), BM25 lexical,
and Hybrid RRF — with and without pre-ranking tenant ACL filter.
"""
import json, math, re, pathlib
from collections import Counter

ROOT = pathlib.Path(__file__).parent
CORPUS = json.loads((ROOT / "corpus.json").read_text(encoding="utf-8"))
QRELS = json.loads((ROOT / "qrels.json").read_text(encoding="utf-8"))

RRF_K = 60
BM25_K1, BM25_B = 1.5, 0.75


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9à-ỹ\-]+", text.lower())


def bm25_rank(query: str, docs: list[dict]) -> list[dict]:
    q_terms = tokenize(query)
    doc_tokens = [tokenize(d["text"]) for d in docs]
    n = len(docs)
    avgdl = sum(len(t) for t in doc_tokens) / max(n, 1)
    df = Counter()
    for toks in doc_tokens:
        for w in set(toks):
            df[w] += 1
    scored = []
    for doc, toks in zip(docs, doc_tokens):
        tf = Counter(toks)
        dl = len(toks)
        score = 0.0
        for w in q_terms:
            if df[w] == 0:
                continue
            idf = math.log((n - df[w] + 0.5) / (df[w] + 0.5) + 1.0)
            score += idf * (tf[w] * (BM25_K1 + 1)) / (tf[w] + BM25_K1 * (1 - BM25_B + BM25_B * dl / max(avgdl, 1)))
        scored.append((score, doc))
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    return [d for _, d in scored]


def vector_sim_rank(q: dict, docs: list[dict]) -> list[dict]:
    """Simulates dense embedding behavior: strong on topic/semantics, weak on exact IDs/proper nouns."""
    q_words = set(w for w in tokenize(q["query"]) if not re.match(r"^(err|sku)-\d+$", w))
    scored = []
    for doc in docs:
        d_words = set(tokenize(doc["text"]))
        topic_bonus = 0.65 if doc["topic"] == q["topic"] else 0.0
        overlap = len(q_words & d_words) / max(len(q_words | d_words), 1)
        # Embeddings blur sibling brand names ("Demo AM" vs "Demo Media" vs "Demo Group")
        brand_blur = 0.15 if ("demo" in q_words and "demo" in d_words) else 0.0
        scored.append((topic_bonus + overlap + brand_blur, doc))
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    return [d for _, d in scored]


def rrf_fuse(rank_a: list[dict], rank_b: list[dict], k: int = RRF_K) -> list[dict]:
    scores = Counter()
    by_id = {}
    for ranking in (rank_a, rank_b):
        for pos, doc in enumerate(ranking, start=1):
            scores[doc["id"]] += 1.0 / (k + pos)
            by_id[doc["id"]] = doc
    return [by_id[doc_id] for doc_id, _ in sorted(scores.items(), key=lambda x: (-x[1], x[0]))]


def evaluate(name: str, mode: str, enforce_acl: bool) -> dict:
    hits_at_3, rr_sum, acl_leaks = 0, 0.0, 0
    for q in QRELS:
        pool = [d for d in CORPUS if d["tenant"] == q["tenant"]] if enforce_acl else CORPUS
        if mode == "vector":
            ranked = vector_sim_rank(q, pool)
        elif mode == "bm25":
            ranked = bm25_rank(q["query"], pool)
        else:
            ranked = rrf_fuse(vector_sim_rank(q, pool), bm25_rank(q["query"], pool))
        top3 = ranked[:3]
        for d in top3:
            if d["tenant"] != q["tenant"]:
                acl_leaks += 1
        rel = set(q["relevant"])
        if any(d["id"] in rel for d in top3):
            hits_at_3 += 1
        for pos, d in enumerate(ranked, start=1):
            if d["id"] in rel:
                rr_sum += 1.0 / pos
                break
    n = len(QRELS)
    return {"name": name, "recall@3": hits_at_3 / n, "mrr": rr_sum / n, "acl_leaks": acl_leaks}


def main():
    runs = [
        evaluate("1. Naive Vector (NO ACL — unsafe!)", "vector", enforce_acl=False),
        evaluate("2. Vector-only + Tenant ACL", "vector", enforce_acl=True),
        evaluate("3. BM25 lexical + Tenant ACL", "bm25", enforce_acl=True),
        evaluate("4. Hybrid RRF (Vector+BM25) + ACL", "hybrid", enforce_acl=True),
    ]
    print(f"{'Pipeline':<36} | {'Recall@3':>8} | {'MRR':>6} | {'ACL leaks':>9}")
    print("-" * 68)
    for r in runs:
        print(f"{r['name']:<36} | {r['recall@3']:>7.1%} | {r['mrr']:>6.3f} | {r['acl_leaks']:>9d}")
    assert runs[-1]["acl_leaks"] == 0, "ACL leak detected in hybrid pipeline!"
    assert runs[-1]["mrr"] >= runs[1]["mrr"], "Hybrid RRF should beat or match vector-only MRR"


if __name__ == "__main__":
    main()
