import sys
import os
import re
import io
import base64
import markdown
from xhtml2pdf import pisa
import urllib.request
from bs4 import BeautifulSoup
from PIL import Image

# ---------------------------------------------------------
# Optional Imports
# ---------------------------------------------------------
try:
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
except ImportError:
    pass

try:
    import matplotlib.pyplot as plt
except ImportError:
    print("[ERROR] Matplotlib is missing. Please run: pip install matplotlib")
    sys.exit(1)

# ---------------------------------------------------------
# Font Configuration
# ---------------------------------------------------------
# Using Amiri as a base font, but you can switch this to Roboto or OpenSans for English
FONT_URL = "https://github.com/google/fonts/raw/main/ofl/amiri/Amiri-Regular.ttf"
FONT_FILENAME = "Amiri-Regular.ttf"
FONT_NAME = "Amiri"

def setup_font():
    """Downloads and registers the custom font."""
    if not os.path.exists(FONT_FILENAME):
        try:
            print(f"[INFO] Downloading font {FONT_FILENAME}...")
            urllib.request.urlretrieve(FONT_URL, FONT_FILENAME)
        except Exception as e:
            print(f"[WARNING] Failed to download font: {e}")
            return False
    try:
        pdfmetrics.registerFont(TTFont(FONT_NAME, os.path.abspath(FONT_FILENAME)))
        return True
    except Exception as e:
        print(f"[WARNING] Failed to register font: {e}")
        return False

# ---------------------------------------------------------
# Convert Equations to Images (JPEG - Robust Solution)
# ---------------------------------------------------------
def latex_to_base64(latex_str, fontsize=12):
    """Renders a LaTeX string into a base64 encoded JPEG using Matplotlib."""
    try:
        fig = plt.figure(figsize=(0.1, 0.1))
        # Strip generic LaTeX markers if present
        clean_latex = latex_str.strip('$')
        text = f"${clean_latex}$"
        
        # Render text
        fig.text(0, 0, text, fontsize=fontsize, color='black', va='baseline', ha='left')
        fig.patch.set_facecolor('white')
        
        # Save to buffer
        buffer = io.BytesIO()
        plt.axis('off')
        fig.savefig(buffer, format='png', bbox_inches='tight', pad_inches=0.01, dpi=300, facecolor='white')
        plt.close(fig)
        buffer.seek(0)
        
        # Convert to RGB (remove alpha channel) for JPEG compatibility
        img = Image.open(buffer)
        background = Image.new("RGB", img.size, (255, 255, 255))
        if img.mode in ('RGBA', 'LA'):
            background.paste(img, mask=img.split()[-1])
        else:
            background.paste(img)
            
        final_buffer = io.BytesIO()
        background.save(final_buffer, format="JPEG", quality=100)
        final_buffer.seek(0)
        
        image_base64 = base64.b64encode(final_buffer.read()).decode('utf-8')
        return f"data:image/jpeg;base64,{image_base64}"
    except Exception as e:
        print(f"[WARNING] Could not render math: {latex_str}. Error: {e}")
        return ""

# ---------------------------------------------------------
# Text Processing
# ---------------------------------------------------------
def process_markdown(text):
    """Finds LaTeX patterns and replaces them with image tags."""
    
    # Process block equations $$...$$
    def replace_block(match):
        img = latex_to_base64(match.group(1), fontsize=11)
        if img: 
            return f'<div style="text-align:center; margin:10px;"><img src="{img}" style="zoom:80%; max-width:80%;" /></div>'
        return match.group(0)
    
    # Process inline equations $...$
    def replace_inline(match):
        img = latex_to_base64(match.group(1), fontsize=7)
        if img: 
            return f'<img src="{img}" style="zoom:70%; vertical-align:middle; display:inline;" />'
        return match.group(0)

    # Regex replacement
    text = re.sub(r'\$\$(.*?)\$\$', replace_block, text, flags=re.DOTALL)
    text = re.sub(r'\$(.*?)\$', replace_inline, text)
    return text

# ---------------------------------------------------------
# Main Function
# ---------------------------------------------------------
def convert(md_file, pdf_file):
    setup_font()
    
    if not os.path.exists(md_file):
        print(f"[ERROR] File not found: {md_file}")
        return

    with open(md_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("[1/3] Processing math formulas...")
    content = process_markdown(content)
    
    print("[2/3] Converting to HTML...")
    html = markdown.markdown(content, extensions=['extra', 'tables'])
    
    # CSS styled for Left-to-Right (LTR) English documents
    css = f"""
    <style>
        @page {{ size: A4; margin: 2cm; }}
        body {{ 
            font-family: '{FONT_NAME}', sans-serif; 
            font-size: 14px; 
            direction: ltr; 
            text-align: left; 
        }}
        img {{ max-width: 100%; }}
        table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
        td, th {{ border: 1px solid #ccc; padding: 5px; text-align: center; }}
        img[src^="data:image"] {{ display: inline-block; }}
        h1, h2, h3 {{ text-align: left; }}
        ul, ol {{ padding-left: 20px; }}
    </style>
    """
    
    full_html = f'<!DOCTYPE html><html dir="ltr"><head><meta charset="utf-8">{css}</head><body>{html}</body></html>'
    
    print(f"[3/3] Generating PDF: {pdf_file}")
    with open(pdf_file, "wb") as f:
        pisa_status = pisa.CreatePDF(full_html, dest=f, encoding='utf-8')
    
    if pisa_status.err:
        print("[ERROR] An error occurred while generating the PDF")
    else:
        print("[SUCCESS] PDF generated successfully!")

if __name__ == "__main__":
    try:
        convert("input.md", "output.pdf")
    except Exception as e:
        print(f"\n[CRITICAL ERROR] {e}")
