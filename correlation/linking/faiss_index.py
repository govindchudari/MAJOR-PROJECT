import numpy as np
from typing import List, Tuple, Dict, Any

class FAISSSimilarityIndex:
    """Similarity index using FAISS or Scikit-learn Cosine Similarity fallback."""

    def __init__(self, dim: int = 384):
        self.dim = dim
        self.use_faiss = False
        self.faiss_index = None
        self.vectors = None
        self._init_index()

    def _init_index(self):
        try:
            import faiss
            self.faiss_index = faiss.IndexFlatIP(self.dim)
            self.use_faiss = True
        except Exception:
            self.use_faiss = False

    def add_vectors(self, vectors: np.ndarray):
        if len(vectors) == 0:
            return
        # Normalize vectors for Cosine / Inner Product similarity
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        norm_vectors = (vectors / norms).astype(np.float32)

        self.vectors = norm_vectors
        if self.use_faiss and self.faiss_index:
            self.faiss_index.reset()
            self.faiss_index.add(norm_vectors)

    def search_similar(self, query_vec: np.ndarray, top_k: int = 5) -> Tuple[np.ndarray, np.ndarray]:
        """Returns (distances/scores, indices) for top_k matches."""
        if self.vectors is None or len(self.vectors) == 0:
            return np.array([]), np.array([])

        q_norm = query_vec / max(np.linalg.norm(query_vec), 1e-8)
        q_norm = q_norm.reshape(1, -1).astype(np.float32)

        if self.use_faiss and self.faiss_index:
            scores, indices = self.faiss_index.search(q_norm, min(top_k, len(self.vectors)))
            return scores[0], indices[0]
        else:
            # Cosine similarity matrix multiplication fallback
            scores = np.dot(self.vectors, q_norm.T).flatten()
            top_indices = np.argsort(scores)[::-1][:top_k]
            return scores[top_indices], top_indices
