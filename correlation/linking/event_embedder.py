import gc
import numpy as np
from typing import List, Union
from acquisition.schema.unified_schema import EvidenceArtifact

class EventEmbedder:
    """Transforms EvidenceArtifact objects into 384-dimensional dense embedding vectors."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2", batch_size: int = 1):
        self.model_name = model_name
        self.batch_size = batch_size
        self.model = None
        self._init_transformer()

    def _init_transformer(self):
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(self.model_name)
            self.model.max_seq_length = min(self.model.max_seq_length, 128)
        except Exception:
            self.model = None

    def serialize_artifact_to_text(self, artifact: EvidenceArtifact) -> str:
        device_str = f"[DEVICE:{artifact.source_device.device_type.value}]"
        type_str = f"[TYPE:{artifact.artifact_type.value}]"
        time_str = f"[TIME:{artifact.timestamp.isoformat()}]"
        content_str = f"[CONTENT:{str(artifact.content)}]"
        return f"{device_str} {type_str} {time_str} {content_str}"

    def _hash_vectorize(self, texts: List[str]) -> np.ndarray:
        """Deterministic 384-dim hash vectorizer — zero memory overhead, no model needed."""
        embeddings = []
        for t in texts:
            vec = np.zeros(384, dtype=np.float32)
            for w in t.split():
                vec[abs(hash(w)) % 384] += 1.0
            norm = np.linalg.norm(vec)
            if norm > 0:
                vec /= norm
            embeddings.append(vec)
        return np.array(embeddings, dtype=np.float32)

    def embed_artifacts(self, artifacts: List[EvidenceArtifact]) -> np.ndarray:
        texts = [self.serialize_artifact_to_text(a) for a in artifacts]
        if not texts:
            return np.empty((0, 384), dtype=np.float32)

        if self.model is None:
            return self._hash_vectorize(texts)

        # Batched encoding — prevents single-shot OOM on large artifact sets
        all_embeddings: List[np.ndarray] = []
        try:
            import torch
            for start in range(0, len(texts), self.batch_size):
                batch = texts[start : start + self.batch_size]
                with torch.no_grad():  # disable autograd to save ~50% memory
                    batch_emb = self.model.encode(
                        batch,
                        show_progress_bar=False,
                        batch_size=self.batch_size,
                        convert_to_numpy=True,
                    )
                all_embeddings.append(np.array(batch_emb, dtype=np.float32))
                gc.collect()  # release intermediate tensors between batches
            return np.vstack(all_embeddings)
        except Exception as e:  # noqa: BLE001
            # Catches RuntimeError, torch's EnforceNotMet (CPU OOM), and CUDA OOM
            err = str(e).lower()
            if any(kw in err for kw in ("memory", "alloc", "enforce", "oom")):
                all_embeddings.clear()
                self.model = None
                gc.collect()
                return self._hash_vectorize(texts)
            raise
