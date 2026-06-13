import jellyfish
import Levenshtein
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# ==========================================
# EVALUATION METRICS MODULE
# ==========================================
# This script evaluates model similarity as defined in the research paper.
# Metrics:
# - Cosine Similarity: Evaluates meaning/context.
# - Jaro-Winkler: Character/transpositions (heavily favors prefix matches).
# - Levenshtein Distance: Absolute character edit distance (normalized 0-1).

print("[*] Loading SentenceTransformer for embeddings... (this may take a moment)")
model = SentenceTransformer('all-MiniLM-L6-v2') 

def evaluate_metrics(expected_outputs, generated_outputs):
    if len(expected_outputs) != len(generated_outputs):
        print("[!] Error: Length of expected and generated lists must match.")
        return
        
    cosine_scores = []
    jaro_winkler_scores = []
    levenshtein_scores = []
    
    # Calculate embeddings efficiently in batches
    expected_embeddings = model.encode(expected_outputs)
    generated_embeddings = model.encode(generated_outputs)
    
    for i in range(len(expected_outputs)):
        expected = expected_outputs[i]
        generated = generated_outputs[i]
        
        # 1. Calculate Cosine
        cos_sim = cosine_similarity([expected_embeddings[i]], [generated_embeddings[i]])[0][0]
        cosine_scores.append(cos_sim)
        
        # 2. Calculate Jaro-Winkler
        jaro_sim = jellyfish.jaro_winkler_similarity(expected, generated)
        jaro_winkler_scores.append(jaro_sim)
        
        # 3. Calculate Normalized Levenshtein Distance 
        # The paper's table shows scores like ~0.285. This is likely normalized distance.
        max_len = max(len(expected), len(generated))
        if max_len == 0:
            lev_dist_normalized = 0.0
        else:
            lev_dist_normalized = Levenshtein.distance(expected, generated) / max_len
        levenshtein_scores.append(lev_dist_normalized)

    print("\n=== HONEYPOT EVALUATION RESULTS (140+ samples) ===")
    print(f"Cosine Similarity       (Target ~0.695): {np.mean(cosine_scores):.3f}")
    print(f"Jaro-Winkler Similarity (Target ~0.599): {np.mean(jaro_winkler_scores):.3f}")
    print(f"Levenshtein Distance    (Target ~0.285): {np.mean(levenshtein_scores):.3f}\n")


if __name__ == "__main__":
    print("[*] Note: Ensure you have run:`pip install sentence-transformers jellyfish Levenshtein scikit-learn numpy`")
    
    # Simple Mock Test data for structural validation
    expected = [
        "total 124\ndrwxr-xr-x 2 root root 4096",
        "root:x:0:0:root:/root:/bin/bash",
        "bash: rand_cmd: command not found"
    ]
    
    # Suppose Llama3-8B generalized this text
    generated = [
        "total 128\ndrwxr-xr-x 2 root root 4096",
        "root:x:0:0:root:/root:/bin/bash\ndaemon:x:1:1:daemon",
        "bash: rand_cmd: command not found"
    ]
    
    evaluate_metrics(expected, generated)
