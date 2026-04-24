import pdfplumber
import os
from typing import Dict, List, Optional


class PDFParser:
    def __init__(self):
        pass
    
    def parse(self, pdf_path: str) -> Optional[Dict]:
        if not os.path.exists(pdf_path):
            return None
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                result = {
                    'page_count': len(pdf.pages),
                    'pages': [],
                    'full_text': '',
                    'paragraphs': [],
                    'metadata': pdf.metadata if pdf.metadata else {}
                }
                
                all_text = []
                all_paragraphs = []
                
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text() or ''
                    page_paragraphs = self._extract_paragraphs(page_text)
                    
                    page_info = {
                        'page_number': page_num,
                        'text': page_text,
                        'paragraphs': page_paragraphs,
                        'word_count': len(page_text.split()) if page_text else 0
                    }
                    
                    result['pages'].append(page_info)
                    all_text.append(page_text)
                    all_paragraphs.extend(page_paragraphs)
                
                result['full_text'] = '\n\n'.join(all_text)
                result['paragraphs'] = all_paragraphs
                
                return result
                
        except Exception as e:
            print(f"Error parsing PDF: {str(e)}")
            return None
    
    def _extract_paragraphs(self, text: str) -> List[str]:
        if not text:
            return []
        
        lines = text.split('\n')
        paragraphs = []
        current_paragraph = []
        
        for line in lines:
            stripped = line.strip()
            
            if not stripped:
                if current_paragraph:
                    paragraphs.append(' '.join(current_paragraph))
                    current_paragraph = []
            else:
                if stripped.endswith(('.', '。', '!', '！', '?', '？')):
                    current_paragraph.append(stripped)
                    paragraphs.append(' '.join(current_paragraph))
                    current_paragraph = []
                elif len(stripped) < 50 and (stripped.isupper() or stripped[0].isdigit()):
                    if current_paragraph:
                        paragraphs.append(' '.join(current_paragraph))
                        current_paragraph = []
                    paragraphs.append(stripped)
                else:
                    current_paragraph.append(stripped)
        
        if current_paragraph:
            paragraphs.append(' '.join(current_paragraph))
        
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        
        return paragraphs
    
    def extract_sentences(self, text: str) -> List[str]:
        if not text:
            return []
        
        import re
        sentence_endings = r'(?<=[.!?。！？])\s+'
        sentences = re.split(sentence_endings, text)
        
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences
    
    def get_page_text(self, pdf_path: str, page_num: int) -> Optional[str]:
        if not os.path.exists(pdf_path):
            return None
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                if page_num < 1 or page_num > len(pdf.pages):
                    return None
                page = pdf.pages[page_num - 1]
                return page.extract_text()
        except Exception as e:
            print(f"Error extracting page text: {str(e)}")
            return None
