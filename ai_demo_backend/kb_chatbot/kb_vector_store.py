import uuid
from typing import List, Dict, Any, Optional

import faiss
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class VectorStore:
    def __init__(self, model_name: str = "text-embedding-3-large"):
        self.client = OpenAI()
        self.model_name = model_name
        self.dim: Optional[int] = None
        self.index: Optional[faiss.Index] = None
        self.ids: List[str] = []
        self.texts: Dict[str, str] = {}
        self.meta: Dict[str, Dict[str, Any]] = {}

    def _ensure_index(self, dim: int):
        if self.index is None:
            self.dim = dim
            self.index = faiss.IndexFlatIP(dim)

    def _embed(self, texts: List[str], batch_size: int = 64) -> np.ndarray:
        if not texts:
            return np.zeros((0, self.dim or 1), dtype="float32")
        all_vecs: List[np.ndarray] = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            resp = self.client.embeddings.create(model=self.model_name, input=batch)
            vecs = np.array([d.embedding for d in resp.data], dtype="float32")
            norms = np.linalg.norm(vecs, axis=1, keepdims=True)
            norms[norms == 0] = 1.0
            vecs = vecs / norms
            all_vecs.append(vecs)
        out = np.vstack(all_vecs)
        self._ensure_index(out.shape[1])
        return out

    def add_pages(
        self,
        chunks: List[Dict[str, Any]],
        doc_id: Optional[str] = None,
        base_metadata: Optional[Dict[str, Any]] = None,
    ) -> List[str]:
        base = doc_id or str(uuid.uuid4())
        texts: List[str] = []
        mapping: List[Dict[str, Any]] = []
        per_page_counts: Dict[int, int] = {}

        for rec in chunks:
            t = rec.get("text", "")
            if not t:
                continue
            page_no = int(rec.get("page", 0))
            per_page_counts[page_no] = per_page_counts.get(page_no, 0) + 1
            i = per_page_counts[page_no] - 1
            cid = f"{base}::p{page_no}::chunk_{i}"

            md = {"doc_id": base, "page": page_no, "chunk_index": i}
            if "start_char" in rec:
                md["start_char"] = int(rec["start_char"])
            if "end_char" in rec:
                md["end_char"] = int(rec["end_char"])
            if base_metadata:
                md.update(base_metadata)

            texts.append(t)
            mapping.append({"id": cid, "metadata": md})

        if not texts:
            return []

        vecs = self._embed(texts)
        self.index.add(vecs)

        new_ids: List[str] = []
        for i, m in enumerate(mapping):
            cid = m["id"]
            self.ids.append(cid)
            self.texts[cid] = texts[i]
            self.meta[cid] = m["metadata"]
            new_ids.append(cid)
        return new_ids

    def _merge_chunks(self, parts: List[str]) -> str:
        if not parts:
            return ""
        acc = parts[0]
        for nxt in parts[1:]:
            max_ov = min(len(acc), len(nxt), 400)
            ov = 0
            for k in range(max_ov, 0, -1):
                if acc[-k:] == nxt[:k]:
                    ov = k
                    break
            acc += nxt[ov:]
        return acc

    def _page_full_text(self, doc_id: str, page: int) -> str:
        items = []
        for cid in self.ids:
            m = self.meta[cid]
            if m.get("doc_id") == doc_id and m.get("page") == page:
                items.append((int(m.get("chunk_index", 0)), self.texts[cid]))
        if not items:
            return ""
        items.sort(key=lambda x: x[0])
        return self._merge_chunks([t for _, t in items])

    def get_page_text(self, doc_id: str, page: int) -> str:
        return self._page_full_text(doc_id, page)

    def get_adjacent_chunks_by_id(
        self, chunk_id: str, n: int = 2
    ) -> List[Dict[str, Any]]:
        if chunk_id not in self.meta:
            return []
        m0 = self.meta[chunk_id]
        doc_id = str(m0.get("doc_id", ""))
        page = int(m0.get("page", 0))
        items = []
        for cid in self.ids:
            m = self.meta[cid]
            if m.get("doc_id") == doc_id and m.get("page") == page:
                items.append((int(m.get("chunk_index", 0)), cid))
        if not items:
            return []
        items.sort(key=lambda x: x[0])
        idx_map = {ci: i for i, (ci, _) in enumerate(items)}
        target_idx = int(m0.get("chunk_index", 0))
        if target_idx not in idx_map:
            return []
        pos = idx_map[target_idx]
        start = max(0, pos - n)
        end = min(len(items), pos + n + 1)
        out: List[Dict[str, Any]] = []
        for _, cid in items[start:end]:
            out.append({"id": cid, "text": self.texts[cid], "metadata": self.meta[cid]})
        return out

    def search(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        if not self.ids or self.index is None or self.index.ntotal == 0:
            return []
        qv = self._embed([query])
        k = min(k, len(self.ids))
        scores, idxs = self.index.search(qv, k)
        out: List[Dict[str, Any]] = []
        for score, i in zip(scores[0].tolist(), idxs[0].tolist()):
            cid = self.ids[i]
            m = self.meta[cid]
            full_text = self._page_full_text(
                str(m.get("doc_id", "")), int(m.get("page", 0))
            )
            entry = {
                "id": cid,
                "score": float(score),
                "text": self.texts[cid],
                "metadata": m,
            }
            entry["full_text"] = full_text or self.texts[cid]
            out.append(entry)
        return out

    def clear_all(self) -> None:
        self.dim = None
        self.index = None
        self.ids.clear()
        self.texts.clear()
        self.meta.clear()
