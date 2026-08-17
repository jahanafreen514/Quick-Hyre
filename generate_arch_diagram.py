import matplotlib.pyplot as plt
import matplotlib.patches as patches

def create_architecture_diagram(output_path="architecture.png"):
    fig, ax = plt.subplots(figsize=(12, 8), dpi=300)
    ax.axis('off')
    
    # Background color
    fig.patch.set_facecolor('#f8fafc')
    
    # Title
    ax.text(0.5, 0.95, "GenAR Safety Reporting System Architecture", 
            ha='center', va='center', fontsize=18, fontweight='bold', color='#1a365d')
    ax.text(0.5, 0.91, "Deterministic Python Computation + Evidence-Grounded AI Narrative Generation", 
            ha='center', va='center', fontsize=12, color='#4a5568')

    # Box drawer helper
    def draw_box(x, y, w, h, title, subtitle, color, text_color="white"):
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02", 
                                     ec="#cbd5e0", fc=color, lw=1.5)
        ax.add_patch(rect)
        ax.text(x + w/2, y + h*0.65, title, ha='center', va='center', 
                fontsize=11, fontweight='bold', color=text_color)
        ax.text(x + w/2, y + h*0.35, subtitle, ha='center', va='center', 
                fontsize=8.5, color=text_color, alpha=0.9)

    # Arrow drawer helper
    def draw_arrow(x1, y1, x2, y2, label=""):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", color="#4a5568", lw=2, mutation_scale=15))
        if label:
            ax.text((x1+x2)/2 + 0.02, (y1+y2)/2, label, fontsize=8, color="#2d3748")

    # Layer 1: Data Input & Validation
    draw_box(0.05, 0.72, 0.25, 0.12, "1. Raw ICSR Dataset", ".xlsx (1,068 rows / 1,024 cases)", "#2b6cb0")
    draw_box(0.375, 0.72, 0.25, 0.12, "2. Loader & Validator", "Schema check & deduplication", "#2b6cb0")
    draw_box(0.70, 0.72, 0.25, 0.12, "3. Deterministic Engine", "Cases, Age, Sex, RX, Trends", "#2b6cb0")

    draw_arrow(0.30, 0.78, 0.375, 0.78)
    draw_arrow(0.625, 0.78, 0.70, 0.78)

    # Layer 2: Evidence & AI
    draw_box(0.70, 0.44, 0.25, 0.12, "4. Evidence Builder", "Produces 8 JSON Packets", "#2b6cb0")
    draw_box(0.375, 0.44, 0.25, 0.12, "5. Prompts & Rules", "Grounding & Safety Rules", "#dd6b20")
    draw_box(0.05, 0.44, 0.25, 0.12, "6. AI LLM Client", "Gemini / OpenAI / Fallback", "#805ad5")

    draw_arrow(0.825, 0.72, 0.825, 0.56)
    draw_arrow(0.70, 0.50, 0.625, 0.50)
    draw_arrow(0.375, 0.50, 0.30, 0.50)

    # Layer 3: Validation & Review & Output
    draw_box(0.05, 0.16, 0.25, 0.12, "7. Claim Validator", "Verifies figures vs Evidence", "#dd6b20")
    draw_box(0.375, 0.16, 0.25, 0.12, "8. Human Review", "Approve / Flag Overseer", "#dd6b20")
    draw_box(0.70, 0.16, 0.25, 0.12, "9. Multi-Format Report", "Markdown, HTML, PDF Reports", "#2b6cb0")

    draw_arrow(0.175, 0.44, 0.175, 0.28)
    draw_arrow(0.30, 0.22, 0.375, 0.22)
    draw_arrow(0.625, 0.22, 0.70, 0.22)

    # Legend
    ax.text(0.15, 0.05, "Blue = Python Deterministic Logic", fontsize=9.5, fontweight='bold', color='#2b6cb0')
    ax.text(0.45, 0.05, "Purple = AI Text Generation", fontsize=9.5, fontweight='bold', color='#805ad5')
    ax.text(0.72, 0.05, "Orange = Evidence Control & Review", fontsize=9.5, fontweight='bold', color='#dd6b20')

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Architecture diagram successfully saved to {output_path}")

if __name__ == "__main__":
    create_architecture_diagram()
