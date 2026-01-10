import numpy as np
from typing import List
from embeddings import generate_embedding_for_synapse

def calculate_cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """Calculates the cosine similarity between two vectors."""
    v1 = np.array(vec1)
    v2 = np.array(vec2)
    return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))

def detect_semantic_drift(old_content: str, new_content: str, threshold: float = 0.8) -> dict:
    """
    Detects if the meaning of a synapse has changed significantly.
    Returns a dict with drift info.
    """
    if old_content == new_content:
        return {"drift_detected": False, "similarity": 1.0}
    
    try:
        old_emb = generate_embedding_for_synapse(old_content)
        new_emb = generate_embedding_for_synapse(new_content)
        
        similarity = calculate_cosine_similarity(old_emb, new_emb)
        drift_detected = similarity < threshold
        
        return {
            "drift_detected": drift_detected,
            "similarity": float(similarity),
            "magnitude": float(1.0 - similarity)
        }
    except Exception as e:
        print(f"Error detecting drift: {e}")
        return {"drift_detected": False, "error": str(e)}
