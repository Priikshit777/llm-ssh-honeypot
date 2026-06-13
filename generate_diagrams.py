import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Color Palette: Police/Cyber Security Theme (Deep Navy, Steel Blue, Teal, Muted Grey)
C_NAVY = '#1B365D'
C_STEEL = '#4A777A'
C_TEAL = '#008080'
C_BG = '#F5F7FA'
C_DARK = '#2D3748'
C_WHITE = '#FFFFFF'
C_BORDER = '#CBD5E0'

def draw_rounded_box(ax, x, y, width, height, text, title="", bg_color=C_BG, border_color=C_NAVY, text_color=C_DARK, font_size=9, align='center'):
    # Draw background box
    box = patches.FancyBboxPatch((x, y), width, height, boxstyle="round,pad=0.03", 
                                 linewidth=1.5, edgecolor=border_color, facecolor=bg_color, zorder=2)
    ax.add_patch(box)
    
    # Calculate vertical spacing
    if title:
        ax.text(x + width/2, y + height - 0.15, title, color=border_color, fontsize=font_size, fontweight='bold',
                ha='center', va='center', zorder=3)
        ax.text(x + width/2, y + (height - 0.2)/2, text, color=text_color, fontsize=font_size - 1.5,
                ha='center', va='center', zorder=3, wrap=True)
    else:
        ax.text(x + width/2, y + height/2, text, color=text_color, fontsize=font_size, fontweight='semibold' if align=='center' else 'normal',
                ha=align, va='center', zorder=3, wrap=True)

def draw_arrow(ax, x1, y1, x2, y2, color=C_STEEL):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", color=color, lw=2, shrinkA=5, shrinkB=5),
                zorder=1)

def generate_system_architecture():
    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis('off')
    
    # Title
    ax.text(5, 5.7, "Figure 1: AI-Powered Honeypot & OSINT System Architecture", color=C_NAVY, fontsize=11, fontweight='bold', ha='center')
    
    # Attacker Box (Left)
    draw_rounded_box(ax, 0.2, 2.2, 1.8, 1.6, "Inbound Connections\n(Credentials, Commands,\nIP: 103.88.x.x)", "ATTACKER", bg_color='#FFEEEE', border_color='#9B2C2C')
    
    # SSH Server Box (Middle)
    draw_rounded_box(ax, 2.8, 2.0, 3.2, 2.0, "Paramiko SSH Server\n(Port 2222 - Port Forwarded)\nAccepts all login attempts\nto log attacker passwords.", "SSH SERVER ENTRYWAY", bg_color=C_BG, border_color=C_NAVY)
    
    # Arrow from Attacker to SSH Server
    draw_arrow(ax, 2.0, 3.0, 2.8, 3.0)
    
    # Dual-Layer Deception Sub-Boxes (Middle Bottom & Top inside/below SSH)
    draw_rounded_box(ax, 2.8, 0.2, 3.2, 1.4, "Layer 1: Command Cache (Instant)\nLayer 2: Fine-Tuned Llama-3 8B (LoRA)\nstreams shell outputs in real-time.", "DECEPTION ENGINE", bg_color=C_WHITE, border_color=C_TEAL)
    draw_arrow(ax, 4.4, 2.0, 4.4, 1.6)
    
    # Threat Analysis and OSINT (Right Side)
    draw_rounded_box(ax, 6.8, 3.2, 2.8, 1.2, "Real-time parsing & mapping\nof attacker commands\nto MITRE ATT&CK techniques.", "MITRE CLASSIFIER", bg_color=C_BG, border_color=C_NAVY)
    draw_rounded_box(ax, 6.8, 1.8, 2.8, 1.2, "IP metadata enriched via\nShodan, IPinfo, VirusTotal\nto extract ISP, ASN & risk.", "OSINT CORRELATOR", bg_color=C_BG, border_color=C_NAVY)
    
    # Arrows from SSH Server to Threat Engine and OSINT
    draw_arrow(ax, 6.0, 3.2, 6.8, 3.8)
    draw_arrow(ax, 6.0, 2.8, 6.8, 2.4)
    
    # Forensic Report Output (Bottom Right)
    draw_rounded_box(ax, 6.8, 0.2, 2.8, 1.2, "PDF/JSON forensics report\nlinking IP, ASN, behaviors & \ncommands for investigator review.", "INTELLIGENCE REPORT", bg_color='#EBF8FF', border_color='#2B6CB0')
    
    # Arrows to Forensic Report
    draw_arrow(ax, 8.2, 1.8, 8.2, 1.4)
    draw_arrow(ax, 6.0, 0.8, 6.8, 0.8)
    
    plt.tight_layout()
    plt.savefig('diagram1.png', bbox_inches='tight', pad_inches=0.1)
    plt.close()
    print("Generated Diagram 1: System Architecture")

def generate_workflow():
    fig, ax = plt.subplots(figsize=(7.5, 4.8), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.2)
    ax.axis('off')
    
    # Title
    ax.text(5, 7.8, "Figure 2: Academic Threat Intelligence Workflow", color=C_NAVY, fontsize=11, fontweight='bold', ha='center')
    
    # Steps defined by user's workflow:
    # 1. Suspicious URLs / phishing emails / logs
    # 2. AI + LLM analysis
    # 3. Smart Honeypot monitoring
    # 4. Attacker behavior analysis
    # 5. OSINT correlation
    # 6. Automated investigation report generation
    
    steps = [
        ("Step 1: Ingestion & Trigger", "Suspicious URLs / Phishing Emails / Attacker Logs"),
        ("Step 2: AI & LLM Initial Analysis", "LLM parses files, commands or indicators for intent"),
        ("Step 3: Smart Honeypot Monitoring", "Spins up interactive Llama-3 SSH shell for the suspect IP"),
        ("Step 4: Attacker Behavior Analysis", "Captures executed shell commands & logs terminal session"),
        ("Step 5: OSINT Correlation", "Enriches attacker IP with geographic, ISP & ASN metadata"),
        ("Step 6: Intelligence Report Generation", "Compiles comprehensive investigation summary for Police")
    ]
    
    y_pos = 6.6
    for i, (title, desc) in enumerate(steps):
        # Background box colors: alternate to look highly professional
        bg = C_BG if i % 2 == 0 else C_WHITE
        border = C_NAVY if i % 2 == 0 else C_TEAL
        
        draw_rounded_box(ax, 1.5, y_pos, 7.0, 0.85, desc, title, bg_color=bg, border_color=border)
        
        # Draw connecting arrow to next box
        if i < 5:
            draw_arrow(ax, 5.0, y_pos, 5.0, y_pos - 0.3)
            
        y_pos -= 1.15
        
    plt.tight_layout()
    plt.savefig('diagram2.png', bbox_inches='tight', pad_inches=0.1)
    plt.close()
    print("Generated Diagram 2: Workflow Dataflow")

def generate_investigation_support():
    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis('off')
    
    # Title
    ax.text(5, 5.6, "Figure 3: Law Enforcement Investigation Support Mapping", color=C_NAVY, fontsize=11, fontweight='bold', ha='center')
    
    # Left Box: Raw Attacker Telemetry
    draw_rounded_box(ax, 0.2, 1.5, 2.5, 3.0, 
                     "• Source IP (e.g., 45.12.x.x)\n• Keystroke logs\n• Credential attempts\n• Downloaded script URLs\n• Commands (e.g., wget, curl)", 
                     "RAW ATTACKER TELEMETRY", bg_color=C_BG, border_color=C_NAVY, font_size=8, align='left')
    
    # Middle Box: Cognitive Enrichment
    draw_rounded_box(ax, 3.5, 1.5, 3.0, 3.0, 
                     "• MITRE ATT&CK TTP Mapping\n  (Command -> Technique)\n• Geolocation & ASN Lookup\n• Malicious Host Reputation\n• Passive Port Scanning\n• Intent Classification (LLM)", 
                     "COGNITIVE ENRICHMENT ENGINE", bg_color=C_WHITE, border_color=C_TEAL, font_size=8, align='left')
    
    # Right Box: Actionable Forensic Output
    draw_rounded_box(ax, 7.3, 1.5, 2.5, 3.0, 
                     "• Case Attribution Leads\n• Attack Timeline Graphs\n• Court-Ready PDF Reports\n• IOC Signatures (IP/URL)\n• Proactive Threat Alerts", 
                     "ACTIONABLE LEA OUTPUT", bg_color='#EBF8FF', border_color='#2B6CB0', font_size=8, align='left')
    
    # Arrows connecting left to middle to right
    draw_arrow(ax, 2.7, 3.0, 3.5, 3.0)
    draw_arrow(ax, 6.5, 3.0, 7.3, 3.0)
    
    # Sub-text showing benefits at the bottom
    ax.text(5, 0.4, "Translates chaotic, low-level server logs into structured, tactical evidence for cyber investigators.", 
            color=C_DARK, fontsize=8.5, fontstyle='italic', ha='center')
    
    plt.tight_layout()
    plt.savefig('diagram3.png', bbox_inches='tight', pad_inches=0.1)
    plt.close()
    print("Generated Diagram 3: Investigation Support Mapping")

if __name__ == "__main__":
    generate_system_architecture()
    generate_workflow()
    generate_investigation_support()
    print("All diagrams generated successfully!")
