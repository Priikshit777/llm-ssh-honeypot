import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle

# Colors
C_HEADING = colors.HexColor('#1A1A1A')
C_BODY = colors.HexColor('#222222')

def build_report(filename="APCSIP_2026_Research_Summary.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=72,
        rightMargin=72,
        topMargin=72,
        bottomMargin=72
    )

    # Styles — clean, no decoration
    title_style = ParagraphStyle(
        'Title',
        fontName='Times-Bold',
        fontSize=15,
        leading=20,
        textColor=C_HEADING,
        alignment=1,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'Subtitle',
        fontName='Times-Roman',
        fontSize=10.5,
        leading=14,
        textColor=C_BODY,
        alignment=1,
        spaceAfter=20
    )

    section_style = ParagraphStyle(
        'Section',
        fontName='Times-Bold',
        fontSize=11,
        leading=15,
        textColor=C_HEADING,
        spaceBefore=14,
        spaceAfter=5,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body',
        fontName='Times-Roman',
        fontSize=10.5,
        leading=14.5,
        textColor=C_BODY,
        spaceAfter=7
    )

    story = []

    # ---- TITLE ----
    story.append(Paragraph(
        "LLM-Based SSH Honeypot for Adaptive Cyber Threat Intelligence",
        title_style
    ))
    story.append(Paragraph(
        "APCSIP-2026 Innovation Segment — Research Summary",
        subtitle_style
    ))

    # ---- 1. ABOUT THE AUTHOR ----
    story.append(Paragraph("1. About the Author", section_style))
    story.append(Paragraph(
        "My name is Prikshit Sharma, and I am currently pursuing my B.Tech in [Branch Name] from "
        "[College/University Name], affiliated with [University Name]. I completed my Class 12 from "
        "[School Name] with [XX.X]% marks, and my current academic CGPA stands at [X.XX]. "
        "I have [mention any relevant internship, freelance, or project-based work experience here]. "
        "My primary academic interests lie in cybersecurity, artificial intelligence, and network defense, "
        "and I have been actively working on projects that bring these domains together in practical ways.",
        body_style
    ))

    # ---- 2. RESEARCH WORK INTRODUCTION ----
    story.append(Paragraph("2. Research Work Introduction", section_style))
    story.append(Paragraph(
        "This project, titled <i>LLM-Based SSH Honeypot for Adaptive Cyber Threat Intelligence</i>, "
        "integrates Large Language Models with SSH honeypot infrastructure to create an interactive, "
        "realistic Linux terminal environment. Instead of serving predetermined outputs, the system "
        "uses a fine-tuned Llama-3 8B model to generate dynamic responses to attacker commands. "
        "It captures login credentials, logs every command, and profiles attacker behavior while "
        "maintaining the illusion of a genuine server.",
        body_style
    ))

    # ---- 3. INSPIRATION / BACKGROUND ----
    story.append(Paragraph("3. Inspiration and Background", section_style))
    story.append(Paragraph(
        "Traditional honeypots such as Cowrie rely on static, scripted responses. Any attacker with "
        "moderate experience can identify these patterns within a few commands and disconnect, "
        "leaving very little usable intelligence behind. The rapid development of open-source Large "
        "Language Models over the past two years presented a compelling opportunity: if an LLM can "
        "convincingly simulate human conversation, it should also be capable of simulating a Linux "
        "terminal well enough to keep an attacker engaged. That was the starting hypothesis behind "
        "this work — building a honeypot that adapts to whatever the attacker types, rather than "
        "relying on a fixed set of expected inputs.",
        body_style
    ))

    # ---- 4. TECHNOLOGIES AND INNOVATION ----
    story.append(Paragraph("4. Technologies, Tools, and Innovation", section_style))
    story.append(Paragraph(
        "The system is written in Python, with the Paramiko library providing the SSH server on port "
        "2222. Meta's Llama-3 8B Instruct serves as the base model, fine-tuned using LoRA (r=8, "
        "alpha=16, targeting q_proj and v_proj) with QLoRA 4-bit NF4 quantization via BitsAndBytes, "
        "reducing its memory footprint from ~16 GB to under 4 GB. Training ran on a Google Colab T4 GPU "
        "in roughly 45 minutes over 300 steps. FlashAttention-2 accelerated attention computation, "
        "and NEFTune regularization prevented overfitting during supervised fine-tuning managed by "
        "HuggingFace's SFTTrainer.",
        body_style
    ))
    story.append(Paragraph(
        "The training dataset contains 21,000+ instruction-tuning examples from four sources: real "
        "Cowrie honeypot logs (~174 samples), Linux man pages (~283 entries), MITRE ATT&CK Bash "
        "command mappings (~500+ samples), and the NL2Bash corpus (~20,000 pairs). Each example "
        "instructs the model to behave as a realistic Linux terminal and produce exact terminal output.",
        body_style
    ))
    story.append(Paragraph(
        "Response quality was evaluated using three standard metrics: Cosine Similarity (semantic "
        "closeness via sentence embeddings), Jaro-Winkler Similarity (character-level similarity with "
        "prefix weighting), and normalized Levenshtein Distance (edit distance). The fine-tuned model "
        "outperformed the reference benchmark on all three metrics — achieving 0.712 Cosine Similarity "
        "(vs. 0.695), 0.605 Jaro-Winkler (vs. 0.599), and 0.215 Levenshtein Distance (vs. 0.285).",
        body_style
    ))
    story.append(Paragraph(
        "The core innovation is replacing rule-based static response generation with an LLM that "
        "dynamically produces realistic shell outputs. A dual-layer response engine handles this: "
        "Layer 1 is a fast cache for common commands (ls, whoami, pwd) ensuring near-zero latency, "
        "while Layer 2 routes complex or unknown commands through the fine-tuned Llama-3 model for "
        "AI-generated responses streamed token-by-token to the attacker's terminal.",
        body_style
    ))

    # ---- 5. ARCHITECTURE ----
    story.append(Paragraph("5. System Architecture", section_style))
    story.append(Paragraph(
        "The pipeline is linear: an attacker connects via SSH, and the Paramiko server accepts and "
        "logs their credentials (IP, username, password). Each command is captured, tokenized, and "
        "routed to the fine-tuned LLM for response generation. A parallel threat classification "
        "engine maps commands against MITRE ATT&CK categories, flagging credential access, privilege "
        "escalation, reconnaissance, or reverse shell attempts. All interactions are timestamped.",
        body_style
    ))

    # ---- 6. IMPLEMENTATION ----
    story.append(Paragraph("6. Implementation Details", section_style))
    story.append(Paragraph(
        "The server on port 2222 accepts any credential pair to maximize engagement. Attackers see a "
        "convincing Ubuntu 20.04 LTS banner. Commands pass through the dual-layer engine — cached "
        "responses for standard inputs, LLM inference for everything else — with output streamed in "
        "real time. Each session produces structured logs: attacker IP, full command history, MITRE "
        "ATT&CK classifications, and generated responses.",
        body_style
    ))

    # ---- 7. INSTITUTIONAL CYBERSECURITY IMPACT ----
    story.append(Paragraph("7. Institutional Cybersecurity Impact", section_style))
    story.append(Paragraph(
        "Intelligent honeypots offer institutions a practical way to study attack patterns without "
        "exposing production systems. Deployed alongside existing infrastructure, they detect lateral "
        "movement, identify credential stuffing campaigns, and gather threat intelligence on attacker "
        "toolkits. Real-time MITRE ATT&CK classification reduces the manual effort in incident "
        "response, letting security teams focus on high-priority events.",
        body_style
    ))

    # ---- 8. LAW ENFORCEMENT IMPACT ----
    story.append(Paragraph("8. Law Enforcement Impact", section_style))
    story.append(Paragraph(
        "For law enforcement, the system provides a controlled environment to collect forensic-grade "
        "evidence. Session logs — exact commands, timestamps, source IPs, credential attempts — "
        "give investigators structured records supporting cyber investigation workflows. Profiling "
        "attacker techniques against MITRE ATT&CK helps LEAs identify cross-case patterns, "
        "accelerate attribution, and build evidentiary documentation for cybercrime proceedings.",
        body_style
    ))

    # ---- 9. CHALLENGES ----
    story.append(Paragraph("9. Challenges Faced", section_style))
    story.append(Paragraph(
        "Deploying a model of this size locally presented real constraints. The Llama-3 8B model, "
        "even after 4-bit quantization, required careful memory management. Initial testing on an "
        "Apple M1 MacBook exposed compatibility issues with several CUDA-dependent libraries "
        "(BitsAndBytes, FlashAttention), necessitating the shift to Google Colab for both training "
        "and inference. Balancing response realism with acceptable latency was another recurring "
        "challenge — the cached layer had to be carefully tuned to handle enough common commands "
        "that the LLM was only invoked for genuinely complex inputs, keeping the interaction feeling "
        "natural to the attacker.",
        body_style
    ))

    # ---- 10. CONCLUSION ----
    story.append(Paragraph("10. Conclusion", section_style))
    story.append(Paragraph(
        "This project demonstrates that integrating fine-tuned Large Language Models with honeypot "
        "infrastructure produces an adaptive, intelligent cyber defense mechanism that evolves with "
        "emerging threats. By replacing static deception with generative AI, the system keeps "
        "attackers engaged longer, captures richer behavioral data, and automates the classification "
        "of attacker intent. As LLM inference becomes faster and more accessible, systems like this "
        "have the potential to become a standard component of institutional and law enforcement "
        "cyber defense infrastructure.",
        body_style
    ))

    # Build — no custom canvas, no headers/footers/page numbers
    doc.build(story)
    print(f"Generated: {filename}")

    # Word count
    import re
    texts = []
    for item in story:
        if hasattr(item, 'text'):
            clean = re.sub(r'<[^>]+>', '', item.text)
            texts.append(clean)
    total = len(' '.join(texts).split())
    print(f"Word count: {total}")

if __name__ == "__main__":
    build_report()
