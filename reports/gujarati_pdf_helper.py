# s:\school\reports\gujarati_pdf_helper.py
"""
G5: Gujarati PDF Helper for ReportLab.

Call register_gujarati_font() ONCE at the top of every PDF
generation function. Returns the font name string to use
with setFont() calls.
"""

import os
from django.conf import settings
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Font name constant — use this string everywhere in PDF generation
GUJARATI_FONT_NAME = 'NotoSansGujarati'

# Track if already registered to avoid double-registration errors
_font_registered = False


def register_gujarati_font() -> str:
    """
    Register NotoSansGujarati TTF font with ReportLab pdfmetrics.
    
    Must be called once before any PDF text rendering.
    Safe to call multiple times — only registers once.
    
    Returns:
        str: The font name to use with canvas.setFont()
    """
    global _font_registered
    
    if _font_registered:
        return GUJARATI_FONT_NAME
    
    font_path = str(settings.GUJARATI_FONT_PATH)
    
    if not os.path.exists(font_path):
        raise FileNotFoundError(
            f"Gujarati font not found at: {font_path}\n"
            f"Please download NotoSansGujarati-Regular.ttf and place it at:\n"
            f"static/fonts/gujarati/NotoSansGujarati-Regular.ttf"
        )
    
    try:
        pdfmetrics.registerFont(TTFont(GUJARATI_FONT_NAME, font_path))
        _font_registered = True
        return GUJARATI_FONT_NAME
    except Exception as e:
        raise RuntimeError(f"Failed to register Gujarati font: {e}")


def get_gujarati_font_name() -> str:
    """
    Get the registered Gujarati font name.
    Registers the font if not already done.
    """
    return register_gujarati_font()


def reset_font_registration():
    """Reset font registration flag (useful for testing)."""
    global _font_registered
    _font_registered = False
