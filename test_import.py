import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing imports...")

try:
    from flask import Flask
    print("✓ Flask imported successfully")
except Exception as e:
    print(f"✗ Flask import failed: {e}")

try:
    import pdfplumber
    print("✓ pdfplumber imported successfully")
except Exception as e:
    print(f"✗ pdfplumber import failed: {e}")

try:
    from reportlab.lib.pagesizes import A4
    print("✓ reportlab imported successfully")
except Exception as e:
    print(f"✗ reportlab import failed: {e}")

try:
    from config import Config
    print("✓ Config imported successfully")
except Exception as e:
    print(f"✗ Config import failed: {e}")

try:
    from backend.pdf_parser import PDFParser
    print("✓ PDFParser imported successfully")
except Exception as e:
    print(f"✗ PDFParser import failed: {e}")
    import traceback
    traceback.print_exc()

try:
    from backend.diff_engine import DiffEngine
    print("✓ DiffEngine imported successfully")
except Exception as e:
    print(f"✗ DiffEngine import failed: {e}")
    import traceback
    traceback.print_exc()

try:
    from backend.report_generator import ReportGenerator
    print("✓ ReportGenerator imported successfully")
except Exception as e:
    print(f"✗ ReportGenerator import failed: {e}")
    import traceback
    traceback.print_exc()

print("\nAll imports tested!")
