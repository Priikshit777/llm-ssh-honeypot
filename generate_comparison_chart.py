import matplotlib.pyplot as plt
import numpy as np

# ==========================================
# MULTI-MODEL COMPARISON CHART
# ==========================================
# Results from evaluation on same test dataset

models = ['Llama3-8B', 'Phi-2', 'CodeLlama-7B']
cosine = [0.976, 0.800, 0.967]
jaro = [0.988, 0.680, 0.989]
levenshtein = [0.040, 0.655, 0.033]

x = np.arange(len(models))
width = 0.25

fig, ax = plt.subplots(figsize=(12, 7))

bars1 = ax.bar(x - width, cosine, width, label='Cosine Similarity (Higher = Better)', color='#2ecc71')
bars2 = ax.bar(x, jaro, width, label='Jaro-Winkler Similarity (Higher = Better)', color='#3498db')
bars3 = ax.bar(x + width, levenshtein, width, label='Levenshtein Distance (Lower = Better)', color='#e74c3c')

ax.set_xlabel('Models', fontsize=13, fontweight='bold')
ax.set_ylabel('Score', fontsize=13, fontweight='bold')
ax.set_title('LLM Honeypot: Multi-Model Comparison\nLlama3-8B vs Phi-2 vs CodeLlama-7B', fontsize=15, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(models, fontsize=12, fontweight='bold')
ax.set_ylim(0, 1.15)
ax.legend(fontsize=10, loc='upper right')
ax.grid(axis='y', alpha=0.3)

# Value labels
for bars in [bars1, bars2, bars3]:
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.02,
                f'{bar.get_height():.3f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('model_comparison_chart.png', dpi=300, bbox_inches='tight')
print("✅ model_comparison_chart.png saved!")
