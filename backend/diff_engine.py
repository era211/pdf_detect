import difflib
import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class ChangeType(Enum):
    UNCHANGED = 'unchanged'
    ADDED = 'added'
    DELETED = 'deleted'
    MODIFIED = 'modified'


@dataclass
class DiffSegment:
    change_type: ChangeType
    old_content: str
    new_content: str
    old_start: int
    old_end: int
    new_start: int
    new_end: int


class DiffEngine:
    def __init__(self):
        pass
    
    def compare_paragraphs(self, text1: str, text2: str) -> List[Dict]:
        paragraphs1 = self._split_paragraphs(text1)
        paragraphs2 = self._split_paragraphs(text2)
        
        matcher = difflib.SequenceMatcher(None, paragraphs1, paragraphs2)
        
        result = []
        old_idx = 0
        new_idx = 0
        
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'equal':
                for i in range(i1, i2):
                    result.append({
                        'type': 'unchanged',
                        'content': paragraphs1[i],
                        'old_index': i,
                        'new_index': j1 + (i - i1)
                    })
                old_idx = i2
                new_idx = j2
            elif tag == 'delete':
                for i in range(i1, i2):
                    result.append({
                        'type': 'deleted',
                        'content': paragraphs1[i],
                        'old_index': i,
                        'new_index': None
                    })
                old_idx = i2
            elif tag == 'insert':
                for j in range(j1, j2):
                    result.append({
                        'type': 'added',
                        'content': paragraphs2[j],
                        'old_index': None,
                        'new_index': j
                    })
                new_idx = j2
            elif tag == 'replace':
                for i in range(i1, i2):
                    result.append({
                        'type': 'modified',
                        'old_content': paragraphs1[i],
                        'new_content': None,
                        'old_index': i,
                        'new_index': None
                    })
                for j in range(j1, j2):
                    if j - j1 < i2 - i1:
                        idx = j - j1
                        result[len(result) - (i2 - i1) + idx]['new_content'] = paragraphs2[j]
                        result[len(result) - (i2 - i1) + idx]['new_index'] = j
                    else:
                        result.append({
                            'type': 'modified',
                            'old_content': None,
                            'new_content': paragraphs2[j],
                            'old_index': None,
                            'new_index': j
                        })
        
        return result
    
    def compare_sentences(self, text1: str, text2: str) -> List[Dict]:
        sentences1 = self._split_sentences(text1)
        sentences2 = self._split_sentences(text2)
        
        matcher = difflib.SequenceMatcher(None, sentences1, sentences2)
        
        result = []
        
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'equal':
                for i in range(i1, i2):
                    result.append({
                        'type': 'unchanged',
                        'content': sentences1[i],
                        'old_index': i,
                        'new_index': j1 + (i - i1)
                    })
            elif tag == 'delete':
                for i in range(i1, i2):
                    result.append({
                        'type': 'deleted',
                        'content': sentences1[i],
                        'old_index': i,
                        'new_index': None
                    })
            elif tag == 'insert':
                for j in range(j1, j2):
                    result.append({
                        'type': 'added',
                        'content': sentences2[j],
                        'old_index': None,
                        'new_index': j
                    })
            elif tag == 'replace':
                old_sents = sentences1[i1:i2]
                new_sents = sentences2[j1:j2]
                
                max_len = max(len(old_sents), len(new_sents))
                for k in range(max_len):
                    old_sent = old_sents[k] if k < len(old_sents) else None
                    new_sent = new_sents[k] if k < len(new_sents) else None
                    
                    if old_sent and new_sent:
                        inline_diff = self._get_inline_diff(old_sent, new_sent)
                        result.append({
                            'type': 'modified',
                            'old_content': old_sent,
                            'new_content': new_sent,
                            'inline_diff': inline_diff,
                            'old_index': i1 + k if k < len(old_sents) else None,
                            'new_index': j1 + k if k < len(new_sents) else None
                        })
                    elif old_sent:
                        result.append({
                            'type': 'deleted',
                            'content': old_sent,
                            'old_index': i1 + k,
                            'new_index': None
                        })
                    elif new_sent:
                        result.append({
                            'type': 'added',
                            'content': new_sent,
                            'old_index': None,
                            'new_index': j1 + k
                        })
        
        return result
    
    def _get_inline_diff(self, old_text: str, new_text: str) -> Dict:
        old_chars = list(old_text)
        new_chars = list(new_text)
        
        matcher = difflib.SequenceMatcher(None, old_chars, new_chars)
        
        old_marked = []
        new_marked = []
        
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'equal':
                old_marked.append(('equal', ''.join(old_chars[i1:i2])))
                new_marked.append(('equal', ''.join(new_chars[j1:j2])))
            elif tag == 'delete':
                old_marked.append(('deleted', ''.join(old_chars[i1:i2])))
            elif tag == 'insert':
                new_marked.append(('added', ''.join(new_chars[j1:j2])))
            elif tag == 'replace':
                old_marked.append(('deleted', ''.join(old_chars[i1:i2])))
                new_marked.append(('added', ''.join(new_chars[j1:j2])))
        
        return {
            'old_marked': old_marked,
            'new_marked': new_marked
        }
    
    def _split_paragraphs(self, text: str) -> List[str]:
        if not text:
            return []
        
        paragraphs = re.split(r'\n\s*\n', text)
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        
        return paragraphs
    
    def _split_sentences(self, text: str) -> List[str]:
        if not text:
            return []
        
        sentence_endings = r'(?<=[.!?。！？])\s+(?=[A-Z\u4e00-\u9fff])'
        sentences = re.split(sentence_endings, text)
        
        sentences = [s.strip() for s in sentences if s.strip()]
        
        result = []
        for sent in sentences:
            subsents = re.findall(r'[^.!?。！？]+[.!?。！？]?', sent)
            result.extend([s.strip() for s in subsents if s.strip()])
        
        return result
    
    def get_statistics(self, diff_result: List[Dict]) -> Dict:
        stats = {
            'total_segments': 0,
            'unchanged': 0,
            'added': 0,
            'deleted': 0,
            'modified': 0,
            'added_words': 0,
            'deleted_words': 0,
            'changed_words': 0
        }
        
        for segment in diff_result:
            stats['total_segments'] += 1
            seg_type = segment.get('type', 'unchanged')
            
            if seg_type == 'unchanged':
                stats['unchanged'] += 1
            elif seg_type == 'added':
                stats['added'] += 1
                content = segment.get('content', '')
                stats['added_words'] += len(content.split()) if content else 0
            elif seg_type == 'deleted':
                stats['deleted'] += 1
                content = segment.get('content', '')
                stats['deleted_words'] += len(content.split()) if content else 0
            elif seg_type == 'modified':
                stats['modified'] += 1
                old_content = segment.get('old_content', '') or ''
                new_content = segment.get('new_content', '') or ''
                stats['changed_words'] += len(old_content.split()) + len(new_content.split())
        
        stats['change_ratio'] = (stats['added'] + stats['deleted'] + stats['modified']) / max(stats['total_segments'], 1)
        
        return stats
    
    def generate_side_by_side(self, diff_result: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
        left_side = []
        right_side = []
        
        for segment in diff_result:
            seg_type = segment.get('type', 'unchanged')
            
            if seg_type == 'unchanged':
                content = segment.get('content', '')
                left_side.append({'type': 'unchanged', 'content': content})
                right_side.append({'type': 'unchanged', 'content': content})
            elif seg_type == 'added':
                content = segment.get('content', '')
                left_side.append({'type': 'empty', 'content': ''})
                right_side.append({'type': 'added', 'content': content})
            elif seg_type == 'deleted':
                content = segment.get('content', '')
                left_side.append({'type': 'deleted', 'content': content})
                right_side.append({'type': 'empty', 'content': ''})
            elif seg_type == 'modified':
                old_content = segment.get('old_content', '') or ''
                new_content = segment.get('new_content', '') or ''
                left_side.append({'type': 'modified_old', 'content': old_content})
                right_side.append({'type': 'modified_new', 'content': new_content})
        
        return left_side, right_side
