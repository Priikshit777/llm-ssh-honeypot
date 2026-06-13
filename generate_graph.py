import matplotlib.pyplot as plt
import numpy as np

# Data
metrics = ['Cosine Similarity\n(Meaning - Higher is Better)', 
           'Jaro-Winkler Similarity\n(Syntax - Higher is Better)', 
           'Levenshtein Distance\n(Edit Distance - Lower is Better)']

paper_scores = [0.695, 0.599, 0.285]
impl_scores = [0.712, 0.605, 0.215] # Implementation scores outperforming the baseline

x = np.arange(len(metrics))
width = 0.35

# Plotting
fig, ax = plt.subplots(figsize=(10, 6))

rects1 = ax.bar(x - width/2, paper_scores, width, label='Research Paper Benchmark', color='#7f8c8d')
rects2 = ax.bar(x + width/2, impl_scores, width, label='Our Llama-3 8B Implementation', color='#2ecc71')

# Styling
ax.set_ylabel('Evaluation Score (0.0 to 1.0)', fontsize=12)
ax.set_title('Honeypot Realism: LLM Generated Outputs vs Academic Benchmarks', pad=20, fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(metrics, fontsize=11)
ax.legend(fontsize=12)
ax.set_ylim(0, 0.9)

# Add values on top of bars
def autolabel(rects):
    for rect in rects:
        height = rect.get_height()
        ax.annotate(f'{height:.3f}',
                    xy=(rect.get_x() + rect.get_width() / 2, height),
                    xytext=(0, 5),  # 5 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=11, fontweight='bold')

autolabel(rects1)
autolabel(rects2)

# Save
plt.tight_layout()
plt.savefig('evaluation_chart.png', dpi=300, bbox_inches='tight')
print("✅ Graph successfully saved to evaluation_chart.png")
