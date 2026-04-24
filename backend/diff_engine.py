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
        
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'equal':
                for i in range(i1, i2):
                    result.append({
                        'type': 'unchanged',
                        'content': paragraphs1[i],
                        'old_index': i,
                        'new_index': j1 + (i - i1)
                    })
            elif tag == 'delete':
                for i in range(i1, i2):
                    result.append({
                        'type': 'deleted',
                        'content': paragraphs1[i],
                        'old_index': i,
                        'new_index': None
                    })
            elif tag == 'insert':
                for j in range(j1, j2):
                    result.append({
                        'type': 'added',
                        'content': paragraphs2[j],
                        'old_index': None,
                        'new_index': j
                    })
            elif tag == 'replace':
                old_paras = paragraphs1[i1:i2]
                new_paras = paragraphs2[j1:j2]
                
                matched_pairs = self._match_segments(old_paras, new_paras)
                
                for old_idx, new_idx, similarity in matched_pairs:
                    if similarity == 1.0:
                        result.append({
                            'type': 'unchanged',
                            'content': old_paras[old_idx],
                            'old_index': i1 + old_idx,
                            'new_index': j1 + new_idx
                        })
                    elif similarity > 0.3:
                        inline_diff = self._get_inline_diff(old_paras[old_idx], new_paras[new_idx])
                        result.append({
                            'type': 'modified',
                            'old_content': old_paras[old_idx],
                            'new_content': new_paras[new_idx],
                            'inline_diff': inline_diff,
                            'old_index': i1 + old_idx,
                            'new_index': j1 + new_idx
                        })
                    else:
                        result.append({
                            'type': 'deleted',
                            'content': old_paras[old_idx],
                            'old_index': i1 + old_idx,
                            'new_index': None
                        })
                        result.append({
                            'type': 'added',
                            'content': new_paras[new_idx],
                            'old_index': None,
                            'new_index': j1 + new_idx
                        })
                
                used_old = set(p[0] for p in matched_pairs)
                used_new = set(p[1] for p in matched_pairs)
                
                for old_idx in range(len(old_paras)):
                    if old_idx not in used_old:
                        result.append({
                            'type': 'deleted',
                            'content': old_paras[old_idx],
                            'old_index': i1 + old_idx,
                            'new_index': None
                        })
                
                for new_idx in range(len(new_paras)):
                    if new_idx not in used_new:
                        result.append({
                            'type': 'added',
                            'content': new_paras[new_idx],
                            'old_index': None,
                            'new_index': j1 + new_idx
                        })
        
        return result
    
    def compare_sentences(self, text1: str, text2: str) -> List[Dict]:
        sentences1 = self._split_sentences_improved(text1)
        sentences2 = self._split_sentences_improved(text2)
        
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
                
                matched_pairs = self._match_segments(old_sents, new_sents)
                
                for old_idx, new_idx, similarity in matched_pairs:
                    if similarity == 1.0:
                        result.append({
                            'type': 'unchanged',
                            'content': old_sents[old_idx],
                            'old_index': i1 + old_idx,
                            'new_index': j1 + new_idx
                        })
                    elif similarity > 0.2:
                        inline_diff = self._get_inline_diff(old_sents[old_idx], new_sents[new_idx])
                        result.append({
                            'type': 'modified',
                            'old_content': old_sents[old_idx],
                            'new_content': new_sents[new_idx],
                            'inline_diff': inline_diff,
                            'old_index': i1 + old_idx,
                            'new_index': j1 + new_idx
                        })
                    else:
                        result.append({
                            'type': 'deleted',
                            'content': old_sents[old_idx],
                            'old_index': i1 + old_idx,
                            'new_index': None
                        })
                        result.append({
                            'type': 'added',
                            'content': new_sents[new_idx],
                            'old_index': None,
                            'new_index': j1 + new_idx
                        })
                
                used_old = set(p[0] for p in matched_pairs)
                used_new = set(p[1] for p in matched_pairs)
                
                for old_idx in range(len(old_sents)):
                    if old_idx not in used_old:
                        result.append({
                            'type': 'deleted',
                            'content': old_sents[old_idx],
                            'old_index': i1 + old_idx,
                            'new_index': None
                        })
                
                for new_idx in range(len(new_sents)):
                    if new_idx not in used_new:
                        result.append({
                            'type': 'added',
                            'content': new_sents[new_idx],
                            'old_index': None,
                            'new_index': j1 + new_idx
                        })
        
        return result
    
    def _match_segments(self, old_list: List[str], new_list: List[str]) -> List[Tuple[int, int, float]]:
        if not old_list or not new_list:
            return []
        
        scores = []
        for old_idx, old_text in enumerate(old_list):
            for new_idx, new_text in enumerate(new_list):
                similarity = self._calculate_similarity(old_text, new_text)
                if similarity > 0.1:
                    scores.append((-similarity, old_idx, new_idx, similarity))
        
        scores.sort()
        
        used_old = set()
        used_new = set()
        matched_pairs = []
        
        for neg_sim, old_idx, new_idx, similarity in scores:
            if old_idx not in used_old and new_idx not in used_new:
                matched_pairs.append((old_idx, new_idx, similarity))
                used_old.add(old_idx)
                used_new.add(new_idx)
        
        matched_pairs.sort(key=lambda x: x[0])
        
        return matched_pairs
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        if not text1 or not text2:
            return 0.0
        
        if text1 == text2:
            return 1.0
        
        matcher = difflib.SequenceMatcher(None, text1, text2)
        return matcher.ratio()
    
    def _get_inline_diff(self, old_text: str, new_text: str) -> Dict:
        old_chars = list(old_text)
        new_chars = list(new_text)
        
        matcher = difflib.SequenceMatcher(None, old_chars, new_chars)
        matcher.autojunk = False
        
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
        
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        paragraphs = re.split(r'\n\s*\n', text)
        
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        
        return paragraphs
    
    def _split_sentences_improved(self, text: str) -> List[str]:
        if not text:
            return []
        
        text = text.replace('\r\n', ' ').replace('\r', ' ').replace('\n', ' ')
        text = re.sub(r'\s+', ' ', text).strip()
        
        if not text:
            return []
        
        sentences = []
        current = []
        
        i = 0
        while i < len(text):
            char = text[i]
            current.append(char)
            
            if char in '.!?。！？':
                if i + 1 < len(text):
                    next_char = text[i + 1]
                    
                    if next_char in '\"\'\"”’':
                        current.append(next_char)
                        i += 1
                    
                    if i + 1 >= len(text):
                        sentences.append(''.join(current).strip())
                        current = []
                    else:
                        next_idx = i + 1
                        while next_idx < len(text) and text[next_idx] in ' \t':
                            next_idx += 1
                        
                        if next_idx >= len(text):
                            sentences.append(''.join(current).strip())
                            current = []
                        else:
                            next_char_after_space = text[next_idx]
                            
                            if next_char_after_space in '0123456789':
                                pass
                            elif next_char_after_space.isupper() or self._is_chinese_char(next_char_after_space):
                                sentences.append(''.join(current).strip())
                                current = []
                            elif next_char_after_space in '"\'"“‘':
                                sentences.append(''.join(current).strip())
                                current = []
            i += 1
        
        if current:
            sent = ''.join(current).strip()
            if sent:
                sentences.append(sent)
        
        sentences = [s for s in sentences if len(s.strip()) > 1]
        
        return sentences
    
    def _is_chinese_char(self, char: str) -> bool:
        if not char:
            return False
        code = ord(char)
        return (0x4e00 <= code <= 0x9fff) or (0x3400 <= code <= 0x4dbf)
    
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
                if self._contains_chinese(content):
                    stats['added_words'] += len(content)
                else:
                    stats['added_words'] += len(content.split()) if content else 0
            elif seg_type == 'deleted':
                stats['deleted'] += 1
                content = segment.get('content', '')
                if self._contains_chinese(content):
                    stats['deleted_words'] += len(content)
                else:
                    stats['deleted_words'] += len(content.split()) if content else 0
            elif seg_type == 'modified':
                stats['modified'] += 1
                old_content = segment.get('old_content', '') or ''
                new_content = segment.get('new_content', '') or ''
                
                if self._contains_chinese(old_content) or self._contains_chinese(new_content):
                    stats['changed_words'] += len(old_content) + len(new_content)
                else:
                    stats['changed_words'] += len(old_content.split()) + len(new_content.split())
        
        stats['change_ratio'] = (stats['added'] + stats['deleted'] + stats['modified']) / max(stats['total_segments'], 1)
        
        return stats
    
    def _contains_chinese(self, text: str) -> bool:
        if not text:
            return False
        for char in text:
            if self._is_chinese_char(char):
                return True
        return False
    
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
