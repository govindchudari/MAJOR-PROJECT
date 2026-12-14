import numpy as np
from typing import List, Dict, Any
from datetime import timedelta
from acquisition.schema.unified_schema import EvidenceArtifact
from correlation.linking.event_embedder import EventEmbedder
from correlation.linking.faiss_index import FAISSSimilarityIndex

class EventLink(Dict[str, Any]):
    """Data structure representing a link between two cross-device events."""
    pass

class CrossDeviceLinker:
    """Links multi-device forensic events using embedding similarity, temporal proximity, and entity overlap."""

    def __init__(self, time_window_minutes: float = 5.0, min_confidence: float = 0.65):
        self.time_window = timedelta(minutes=time_window_minutes)
        self.min_confidence = min_confidence
        self.embedder = EventEmbedder()
        self.index = FAISSSimilarityIndex()

    def find_cross_device_links(self, artifacts: List[EvidenceArtifact]) -> List[Dict[str, Any]]:
        links = []
        if len(artifacts) < 2:
            return links

        embeddings = self.embedder.embed_artifacts(artifacts)
        self.index.add_vectors(embeddings)

        for i, a1 in enumerate(artifacts):
            # Find top-5 candidate vector matches
            scores, indices = self.index.search_similar(embeddings[i], top_k=6)

            for score, j in zip(scores, indices):
                if j <= i or j >= len(artifacts):
                    continue

                a2 = artifacts[j]

                # Only link events across different devices or distinct artifact types
                if a1.source_device.device_id == a2.source_device.device_id:
                    continue

                # 1. Embedding Similarity Score
                emb_sim = max(0.0, float(score))

                # 2. Temporal Proximity Score
                time_diff = abs(a1.timestamp - a2.timestamp)
                if time_diff <= self.time_window:
                    temp_score = 1.0 - (time_diff.total_seconds() / self.time_window.total_seconds())
                else:
                    temp_score = 0.0

                # 3. Entity Overlap Score
                entities1 = {e.value for e in a1.entities}
                entities2 = {e.value for e in a2.entities}
                shared_entities = entities1.intersection(entities2)
                entity_score = 1.0 if len(shared_entities) > 0 else 0.0

                # Weighted Combined Confidence Score
                total_confidence = (0.45 * emb_sim) + (0.35 * temp_score) + (0.20 * entity_score)

                if total_confidence >= self.min_confidence:
                    links.append({
                        "event_a_id": a1.artifact_id,
                        "device_a": a1.source_device.device_type.value,
                        "type_a": a1.artifact_type.value,
                        "timestamp_a": a1.timestamp.isoformat(),
                        "event_b_id": a2.artifact_id,
                        "device_b": a2.source_device.device_type.value,
                        "type_b": a2.artifact_type.value,
                        "timestamp_b": a2.timestamp.isoformat(),
                        "confidence_score": round(float(total_confidence), 3),
                        "signals": {
                            "embedding_similarity": round(emb_sim, 3),
                            "temporal_proximity": round(temp_score, 3),
                            "shared_entities": list(shared_entities)
                        }
                    })

        return links
