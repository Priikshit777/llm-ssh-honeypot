import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

# Theme Palette (Police / Cyber Security Accent)
C_NAVY = colors.HexColor('#1B365D')    # Deep Navy
C_STEEL = colors.HexColor('#4A777A')   # Muted Blue/Green
C_DARK = colors.HexColor('#2D3748')    # Charcoal for body text
C_SLATE = colors.HexColor('#718096')   # Slate grey for borders and footers
C_LIGHT_BG = colors.HexColor('#F8FAFC')# Off-white / light slate for tables

class NumberedCanvas(canvas.Canvas):
    """
    Custom canvas that performs two-pass rendering to dynamically compute total page count,
    drawing identical professional headers and footers with a 'Page X of Y' layout.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        # Save page state for the second rendering pass
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_decorations(self, page_count):
        self.saveState()
        
        # 1. Header (Omit on page 1 for title page aesthetics)
        if self._pageNumber > 1:
            self.setLineWidth(0.5)
            self.setStrokeColor(C_STEEL)
            self.line(54, 735, 558, 735) # Margins: 54 to 558 (0.75" to 7.75")
            
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(C_NAVY)
            self.drawString(54, 742, "APCSIP-2026 Innovation Segment — Academic Research Summary")
            
            self.setFont("Helvetica", 8)
            self.setFillColor(C_SLATE)
            self.drawRightString(558, 742, "Prikshit Sharma | Cyber Security & OSINT")

        # 2. Running Footer (On all pages)
        self.setLineWidth(0.5)
        self.setStrokeColor(C_STEEL)
        self.line(54, 60, 558, 60)
        
        self.setFont("Helvetica", 8)
        self.setFillColor(C_SLATE)
        self.drawString(54, 47, "Amroha Police Cyber Security Internship Program (APCSIP-2026)")
        
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 47, page_str)
        
        # 3. Decorative Top Accent Bar (Page 1 only)
        if self._pageNumber == 1:
            self.setFillColor(C_NAVY)
            self.rect(54, 770, 504, 6, stroke=0, fill=1)
            
        self.restoreState()

def build_pdf(filename="Research_Summary.pdf"):
    # Target 4 pages with comfortable margins (0.75" left/right, 1.0" top/bottom)
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=72,
        bottomMargin=72
    )
    
    styles = getSampleStyleSheet()
    
    # Custom Paragraph Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=C_NAVY,
        alignment=1, # Centered
        spaceAfter=12
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=9.5,
        leading=12,
        textColor=C_STEEL,
        alignment=1, # Centered
        spaceAfter=18
    )
    
    h1_style = ParagraphStyle(
        'DocH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11.5,
        leading=15,
        textColor=C_NAVY,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=C_DARK,
        spaceAfter=8
    )
    
    author_style = ParagraphStyle(
        'AuthorStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=C_DARK
    )
    
    caption_style = ParagraphStyle(
        'CaptionStyle',
        parent=styles['Normal'],
        fontName='Helvetica-BoldOblique',
        fontSize=8,
        leading=10,
        textColor=C_STEEL,
        alignment=1, # Centered
        spaceBefore=4,
        spaceAfter=12
    )
    
    ref_style = ParagraphStyle(
        'RefStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=10,
        textColor=C_SLATE,
        spaceAfter=4
    )
    
    story = []
    
    # ==================== PAGE 1 ====================
    story.append(Spacer(1, 10))
    story.append(Paragraph("AI-Powered Cyber Threat Intelligence and Honeypot System using LLMs and OSINT for Cyber Investigations", title_style))
    story.append(Paragraph("APCSIP-2026 Academic Innovation Segment — Research Summary & Implementation Brief", subtitle_style))
    
    # Section 1: Author Information Table
    author_data = [
        [
            Paragraph("<b>Author:</b> Prikshit Sharma<br/><b>Academic Status:</b> B.Tech Student (Computer Science & Eng.)", author_style),
            Paragraph("<b>Research Area:</b> Cyber Security, AI Security, OSINT, Cyber Defense<br/><b>Affiliation:</b> [Your College/Institution Name]", author_style)
        ]
    ]
    author_table = Table(author_data, colWidths=[240, 264])
    author_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), C_LIGHT_BG),
        ('BOX', (0,0), (-1,-1), 1, C_SLATE),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(author_table)
    story.append(Spacer(1, 15))
    
    # Section 2: Short Academic Introduction
    story.append(Paragraph("2. Short Academic Introduction", h1_style))
    story.append(Paragraph(
        "I am currently pursuing my B.Tech degree, focusing my academic efforts on the intersection of machine learning and active network defense. Over the last couple of years, my focus has shifted from standard security configurations to offensive and defensive security mechanisms. I want to build systems that actively protect digital infrastructure rather than just passive monitoring dashboards. My long-term career aspiration is to work within India's national cyber defense ecosystem, specifically supporting law enforcement agencies (LEAs) and security operations with practical, AI-driven automation that reduces response latency and simplifies complex threat forensics.",
        body_style
    ))
    
    # Section 3: Research Work Introduction
    story.append(Paragraph("3. Research Work Introduction", h1_style))
    story.append(Paragraph(
        "This research focuses on building a dynamic SSH honeypot that moves past the predictable patterns of classic low-interaction honeypots. When threat actors compromise a typical decoy, they run custom diagnostic commands and immediately detect static, pre-configured responses, causing them to disconnect before leaving useful intelligence. This system implements a fine-tuned Meta Llama-3 8B model to generate realistic, non-deterministic Linux terminal outputs in real-time. By coupling this generative terminal environment with an automated OSINT correlation layer, the system acts as an interactive decoy that logs login credentials, profiles attacker behaviors using MITRE ATT&CK categories, and correlates attacker IPs with active cyber threat databases.",
        body_style
    ))
    
    # Section 4: Inspiration / Background
    story.append(Paragraph("4. Inspiration / Background", h1_style))
    story.append(Paragraph(
        "The project was inspired by looking closely at the bottleneck faced by police cyber cells, a topic of major focus under the Amroha Police Cyber Security Internship Program (APCSIP-2026). When threat intelligence or server intrusions are reported, cyber cells are inundated with massive, raw, contextless logs that take hours of manual triage to understand. I wanted to design a defensive solution that doesn't just block an attack, but actively traps the intruder, analyzes their methods, queries threat databases automatically, and outputs a clean, structured forensic summary. By turning simple intrusion alerts into comprehensive threat intelligence, we can help overburdened investigators quickly understand the scope of an attack.",
        body_style
    ))
    
    story.append(PageBreak()) # Force break to keep visual formatting clean
    
    # ==================== PAGE 2 ====================
    # Section 5: Technologies and Innovation
    story.append(Paragraph("5. Technologies and Innovation", h1_style))
    story.append(Paragraph(
        "The system is built on a Python backend using the Paramiko SSH library, listening on port 2222. To simulate an organic Linux environment, I fine-tuned a <b>Meta Llama-3 8B Instruct</b> model via QLoRA (4-bit quantization, PEFT LoRA with parameters r=8, alpha=16) on a Google Colab T4 GPU over 300 training steps. The model was trained on a synthesized dataset of 21,000+ examples compiling Cowrie honeypot logs, Unix manual pages, MITRE ATT&CK command sets, and the NL2Bash corpus. The core innovation lies in the <b>dual-layer response engine</b>: a fast memory cache handles common static commands (like 'ls', 'whoami', 'pwd') to keep response latency near zero, while the fine-tuned Llama-3 model dynamically processes complex or obscure commands. Simultaneously, the attacker's IP triggers background OSINT queries to extract ISP, ASN, geographic, and reputation data.",
        body_style
    ))
    
    # Section 6: Architecture / Workflow
    story.append(Paragraph("6. Architecture / Workflow", h1_style))
    story.append(Paragraph(
        "The operational workflow follows a structured progression (visualized below). The ingestion layer receives initial threat indicators, such as suspicious URLs, phishing email headers, or traffic logs. These trigger an initial local AI model parsing step to classify the vector. When an active SSH intrusion attempt is registered, the attacker is routed transparently into our Paramiko-based smart honeypot shell. As they execute commands, the dual-layer engine generates convincing responses, while the threat engine logs and classifies behaviors against MITRE ATT&CK categories in real-time. In parallel, background OSINT correlation fetches threat-reputation metrics. Finally, the system automatically correlates all terminal inputs, attacker intent classifications, and IP metadata into a structured, court-ready incident report.",
        body_style
    ))
    
    # Figure 1: System Architecture Diagram
    if os.path.exists("diagram1.png"):
        story.append(Spacer(1, 10))
        story.append(Image("diagram1.png", width=420, height=252))
        story.append(Paragraph("Figure 1: Dual-Layer SSH Honeypot and OSINT System Architecture", caption_style))
        
    story.append(PageBreak())
    
    # ==================== PAGE 3 ====================
    # Figure 2: Workflow Diagram
    if os.path.exists("diagram2.png"):
        story.append(Spacer(1, 5))
        story.append(Image("diagram2.png", width=420, height=268.8))
        story.append(Paragraph("Figure 2: Step-by-Step Data Processing & Investigation Workflow", caption_style))
        story.append(Spacer(1, 10))
        
    # Section 7: How it improves existing cybersecurity frameworks
    story.append(Paragraph("7. How it improves existing cybersecurity frameworks", h1_style))
    story.append(Paragraph(
        "Standard security deployments rely heavily on firewalls and static honeypots like Cowrie. Experienced attackers bypass static setups easily because they expect canned terminal outputs; once detected, they scrub their tracks and leave. Our dynamic LLM terminal simulation dramatically improves engagement times, keeping the hacker on the decoy server significantly longer to reveal their primary objective. Furthermore, typical security monitoring separates intrusion logs from threat analysis. Our framework integrates real-time MITRE ATT&CK TTP mapping and active OSINT querying directly into the capture layer, turning raw system logs into immediate threat intelligence without requiring manual post-incident forensic correlation.",
        body_style
    ))
    
    # Section 8: How it benefits law enforcement agencies
    story.append(Paragraph("8. How it benefits law enforcement agencies", h1_style))
    story.append(Paragraph(
        "For law enforcement teams, such as cyber cells, manual analysis of chaotic terminal commands and IP lookups represents a massive operational sink. This system acts as a direct force multiplier. By automatically translating raw command histories (like malware downloads or credential cracking) into a chronological, MITRE-mapped forensic report, the system presents a clear picture of the attacker's technical capabilities. Coupled with immediate geolocational metadata, hosting-provider/residential ASN detection, and threat-reputation lookups, the system provides investigators with direct leads, solid attribution indicators, and court-ready incident documentation out of the box.",
        body_style
    ))
    
    story.append(PageBreak())
    
    # ==================== PAGE 4 ====================
    # Figure 3: Investigation Support Diagram
    if os.path.exists("diagram3.png"):
        story.append(Spacer(1, 5))
        story.append(Image("diagram3.png", width=420, height=252))
        story.append(Paragraph("Figure 3: Forensic Log Enrichment and LEA Investigation Support Mapping", caption_style))
        story.append(Spacer(1, 10))
        
    # Section 9: Future Scope
    story.append(Paragraph("9. Future Scope", h1_style))
    story.append(Paragraph(
        "There are several expansion paths I want to develop. First, extending this dynamic deception beyond SSH to include Windows RDP (Remote Desktop) and standard web portals. Second, deploying these honeypots as a distributed mesh network across regional cloud zones will allow us to map localized IP threat groups. I am also working on reducing LLM inference latency utilizing high-performance runtimes like vLLM. Finally, I plan to integrate a secure automated sandboxing layer to analyze and document malware payloads dropped by the attacker in real-time without risking host server safety.",
        body_style
    ))
    
    # Section 10: Conclusion
    story.append(Paragraph("10. Conclusion", h1_style))
    story.append(Paragraph(
        "This project demonstrates a highly practical approach to cyber defense by combining fine-tuned generative AI with active OSINT enrichment. By shifting our posture from passive detection to intelligent deception, the system successfully bridges the gap between raw intrusion logging and actionable cyber forensics. The resulting framework provides a reliable, robust, and automated tool designed to support cyber investigators, protect production resources, and keep pace with the evolving capabilities of modern threat actors.",
        body_style
    ))
    
    # Spacer and small references section to complete academic look
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>Academic References</b>", h1_style))
    story.append(Paragraph("1. Hu, E. J. et al. (2021). <i>LoRA: Low-Rank Adaptation of Large Language Models</i>. arXiv preprint arXiv:2106.09685.", ref_style))
    story.append(Paragraph("2. Dettmers, T. et al. (2023). <i>QLoRA: Efficient Finetuning of Quantized LLMs</i>. arXiv preprint arXiv:2305.14314.", ref_style))
    story.append(Paragraph("3. MITRE ATT&CK Framework. (2026). <i>Tactics, Techniques, and Common Attack Patterns</i>. https://attack.mitre.org/", ref_style))
    story.append(Paragraph("4. Amroha Police Cyber Security Internship Program (APCSIP-2026) Deception Benchmarks.", ref_style))
    
    # Build Document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated {filename}!")

if __name__ == "__main__":
    build_pdf()
