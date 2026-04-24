import os
import sys
import uuid
from datetime import datetime
from typing import List, Dict, Optional
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, 
    PageBreak, KeepTogether, Image
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


class ReportGenerator:
    CHINESE_FONT_NAMES = [
        'SimSun',
        'Microsoft YaHei',
        'SimHei',
        'MS Gothic',
        'MingLiU',
        'PMingLiU',
    ]
    
    WINDOWS_FONT_PATHS = [
        'C:/Windows/Fonts/simsun.ttc',
        'C:/Windows/Fonts/msyh.ttc',
        'C:/Windows/Fonts/simhei.ttf',
        'C:/Windows/Fonts/msgothic.ttc',
        'C:/Windows/Fonts/mingliu.ttc',
    ]
    
    def __init__(self, output_folder: str):
        self.output_folder = output_folder
        self.font_name = 'SimSun'
        self.font_name_bold = 'SimHei'
        self._setup_fonts()
        self._setup_styles()
    
    def _setup_fonts(self):
        font_registered = False
        
        if sys.platform == 'win32':
            for font_path in self.WINDOWS_FONT_PATHS:
                if os.path.exists(font_path):
                    try:
                        base_name = os.path.basename(font_path).lower()
                        font_alias = 'ChineseFont'
                        
                        if 'simsun' in base_name:
                            pdfmetrics.registerFont(TTFont('SimSun', font_path))
                            self.font_name = 'SimSun'
                            font_registered = True
                        elif 'msyh' in base_name:
                            pdfmetrics.registerFont(TTFont('MicrosoftYaHei', font_path))
                            self.font_name = 'MicrosoftYaHei'
                            font_registered = True
                        elif 'simhei' in base_name:
                            pdfmetrics.registerFont(TTFont('SimHei', font_path))
                            self.font_name = 'SimHei'
                            self.font_name_bold = 'SimHei'
                            font_registered = True
                        
                        if font_registered:
                            print(f"Registered Chinese font: {font_path}")
                            break
                    except Exception as e:
                        print(f"Failed to register font {font_path}: {e}")
                        continue
        
        if not font_registered:
            try:
                from reportlab.pdfbase.cidfonts import UnicodeCIDFont
                pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
                self.font_name = 'STSong-Light'
                self.font_name_bold = 'STSong-Light'
                font_registered = True
                print("Using built-in STSong-Light font")
            except Exception as e:
                print(f"Failed to use STSong-Light: {e}")
        
        if not font_registered:
            self.font_name = 'Helvetica'
            self.font_name_bold = 'Helvetica-Bold'
            print("Warning: No Chinese font found, using default font")
    
    def _setup_styles(self):
        self.styles = getSampleStyleSheet()
        
        base_font_size = 10
        base_leading = 18
        
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Title'],
            fontName=self.font_name_bold,
            fontSize=20,
            leading=28,
            spaceAfter=30,
            textColor=colors.HexColor('#1a365d'),
            alignment=1
        )
        
        self.heading1_style = ParagraphStyle(
            'CustomHeading1',
            parent=self.styles['Heading1'],
            fontName=self.font_name_bold,
            fontSize=14,
            leading=20,
            spaceBefore=20,
            spaceAfter=10,
            textColor=colors.HexColor('#2d3748')
        )
        
        self.heading2_style = ParagraphStyle(
            'CustomHeading2',
            parent=self.styles['Heading2'],
            fontName=self.font_name_bold,
            fontSize=12,
            leading=18,
            spaceBefore=15,
            spaceAfter=8,
            textColor=colors.HexColor('#4a5568')
        )
        
        self.body_style = ParagraphStyle(
            'CustomBody',
            parent=self.styles['BodyText'],
            fontName=self.font_name,
            fontSize=base_font_size,
            leading=base_leading,
            spaceBefore=6,
            spaceAfter=6,
            textColor=colors.HexColor('#2d3748'),
            wordWrap='CJK'
        )
        
        self.added_style = ParagraphStyle(
            'AddedText',
            parent=self.body_style,
            fontName=self.font_name,
            fontSize=base_font_size,
            leading=base_leading,
            textColor=colors.HexColor('#155724'),
            backColor=colors.HexColor('#d4edda'),
            wordWrap='CJK'
        )
        
        self.deleted_style = ParagraphStyle(
            'DeletedText',
            parent=self.body_style,
            fontName=self.font_name,
            fontSize=base_font_size,
            leading=base_leading,
            textColor=colors.HexColor('#721c24'),
            backColor=colors.HexColor('#f8d7da'),
            wordWrap='CJK'
        )
        
        self.modified_style = ParagraphStyle(
            'ModifiedText',
            parent=self.body_style,
            fontName=self.font_name,
            fontSize=base_font_size,
            leading=base_leading,
            textColor=colors.HexColor('#856404'),
            backColor=colors.HexColor('#fff3cd'),
            wordWrap='CJK'
        )
        
        self.table_style = ParagraphStyle(
            'TableText',
            parent=self.body_style,
            fontName=self.font_name,
            fontSize=9,
            leading=14,
            wordWrap='CJK'
        )
    
    def generate_report(
        self,
        pdf1_name: str,
        pdf2_name: str,
        diff_result: List[Dict],
        stats: Dict,
        output_filename: Optional[str] = None
    ) -> Optional[str]:
        if not output_filename:
            output_filename = f'diff_report_{uuid.uuid4().hex[:8]}.pdf'
        
        output_path = os.path.join(self.output_folder, output_filename)
        
        try:
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=2*cm,
                leftMargin=2*cm,
                topMargin=2*cm,
                bottomMargin=2*cm
            )
            
            story = []
            
            story.extend(self._create_title_section(pdf1_name, pdf2_name))
            story.extend(self._create_summary_section(stats, pdf1_name, pdf2_name))
            story.extend(self._create_detailed_diff_section(diff_result))
            story.extend(self._create_footer_section())
            
            doc.build(story)
            
            print(f"Report generated successfully: {output_path}")
            return output_path
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"Error generating report: {str(e)}")
            return None
    
    def _create_paragraph(self, text: str, style=None):
        if style is None:
            style = self.body_style
        
        escaped_text = self._escape_html(text)
        return Paragraph(escaped_text, style)
    
    def _create_title_section(self, pdf1_name: str, pdf2_name: str) -> List:
        elements = []
        
        title = Paragraph('PDF 差异对比报告', self.title_style)
        elements.append(title)
        
        generated_time = Paragraph(
            f'生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
            self.body_style
        )
        elements.append(generated_time)
        
        elements.append(Spacer(1, 0.2*inch))
        
        file_info_data = [
            ['原始文件:', pdf1_name],
            ['修改文件:', pdf2_name]
        ]
        
        file_info = Table(file_info_data, colWidths=[2*inch, 4*inch])
        
        file_info.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f7fafc')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        elements.append(file_info)
        elements.append(Spacer(1, 0.3*inch))
        
        return elements
    
    def _create_summary_section(self, stats: Dict, pdf1_name: str, pdf2_name: str) -> List:
        elements = []
        
        heading = Paragraph('一、对比概览', self.heading1_style)
        elements.append(heading)
        
        summary_data = [
            ['统计项', '数量', '说明'],
            ['总段落数', str(stats.get('total_segments', 0)), '对比的总段落数量'],
            ['未变化', str(stats.get('unchanged', 0)), '保持不变的段落'],
            ['新增', str(stats.get('added', 0)), '新增的段落'],
            ['删除', str(stats.get('deleted', 0)), '删除的段落'],
            ['修改', str(stats.get('modified', 0)), '内容修改的段落'],
        ]
        
        summary_table = Table(summary_data, colWidths=[1.5*inch, 1*inch, 3.5*inch])
        
        summary_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4a5568')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), self.font_name_bold),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ALIGN', (1, 1), (1, -1), 'CENTER'),
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 0.2*inch))
        
        change_ratio = stats.get('change_ratio', 0) * 100
        ratio_text = Paragraph(
            f'<b>变更比例:</b> {change_ratio:.1f}%',
            self.body_style
        )
        elements.append(ratio_text)
        
        word_stats = Paragraph(
            f'<b>新增字数:</b> {stats.get("added_words", 0)} 字 | '
            f'<b>删除字数:</b> {stats.get("deleted_words", 0)} 字 | '
            f'<b>修改字数:</b> {stats.get("changed_words", 0)} 字',
            self.body_style
        )
        elements.append(word_stats)
        
        elements.append(Spacer(1, 0.3*inch))
        
        legend_data = [
            ['图例:', '', '', ''],
            ['新增内容', '删除内容', '修改内容', '未变化'],
        ]
        
        legend_table = Table(legend_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
        
        legend_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('BACKGROUND', (0, 1), (0, 1), colors.HexColor('#d4edda')),
            ('BACKGROUND', (1, 1), (1, 1), colors.HexColor('#f8d7da')),
            ('BACKGROUND', (2, 1), (2, 1), colors.HexColor('#fff3cd')),
            ('BACKGROUND', (3, 1), (3, 1), colors.HexColor('#ffffff')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ]))
        
        elements.append(legend_table)
        elements.append(Spacer(1, 0.3*inch))
        
        return elements
    
    def _create_detailed_diff_section(self, diff_result: List[Dict]) -> List:
        elements = []
        
        heading = Paragraph('二、详细差异', self.heading1_style)
        elements.append(heading)
        elements.append(Spacer(1, 0.1*inch))
        
        if not diff_result:
            no_diff = Paragraph('未检测到差异', self.body_style)
            elements.append(no_diff)
            return elements
        
        for idx, segment in enumerate(diff_result, 1):
            seg_type = segment.get('type', 'unchanged')
            
            section_elements = []
            
            section_title = Paragraph(
                f'2.{idx} 段落 {idx}',
                self.heading2_style
            )
            section_elements.append(section_title)
            
            if seg_type == 'unchanged':
                content = segment.get('content', '')
                if content:
                    para = self._create_colored_paragraph(
                        content,
                        text_color='#2d3748',
                        bg_color=None
                    )
                    section_elements.append(para)
            
            elif seg_type == 'added':
                content = segment.get('content', '')
                if content:
                    label = Paragraph('<b>[新增]</b>', self.added_style)
                    section_elements.append(label)
                    para = self._create_colored_paragraph(
                        content,
                        text_color='#155724',
                        bg_color='#d4edda'
                    )
                    section_elements.append(para)
            
            elif seg_type == 'deleted':
                content = segment.get('content', '')
                if content:
                    label = Paragraph('<b>[删除]</b>', self.deleted_style)
                    section_elements.append(label)
                    para = self._create_colored_paragraph(
                        content,
                        text_color='#721c24',
                        bg_color='#f8d7da',
                        strikethrough=True
                    )
                    section_elements.append(para)
            
            elif seg_type == 'modified':
                old_content = segment.get('old_content', '')
                new_content = segment.get('new_content', '')
                
                label = Paragraph('<b>[修改]</b>', self.modified_style)
                section_elements.append(label)
                
                if old_content:
                    old_label = Paragraph('<i>修改前:</i>', self.body_style)
                    section_elements.append(old_label)
                    old_para = self._create_colored_paragraph(
                        old_content,
                        text_color='#721c24',
                        bg_color='#f8d7da',
                        strikethrough=True
                    )
                    section_elements.append(old_para)
                
                if new_content:
                    new_label = Paragraph('<i>修改后:</i>', self.body_style)
                    section_elements.append(new_label)
                    new_para = self._create_colored_paragraph(
                        new_content,
                        text_color='#155724',
                        bg_color='#d4edda'
                    )
                    section_elements.append(new_para)
            
            section_elements.append(Spacer(1, 0.15*inch))
            
            try:
                elements.append(KeepTogether(section_elements))
            except Exception:
                elements.extend(section_elements)
        
        return elements
    
    def _create_colored_paragraph(self, text: str, text_color: str = None, bg_color: str = None, strikethrough: bool = False):
        escaped_text = self._escape_html(text)
        
        style_parts = []
        
        if text_color:
            style_parts.append(f'color: {text_color}')
        
        if bg_color:
            style_parts.append(f'background-color: {bg_color}')
        
        if strikethrough:
            style_parts.append('text-decoration: line-through')
        
        if style_parts:
            style_str = '; '.join(style_parts)
            escaped_text = f'<span style="{style_str}">{escaped_text}</span>'
        
        return Paragraph(escaped_text, self.body_style)
    
    def _create_footer_section(self) -> List:
        elements = []
        elements.append(Spacer(1, 0.5*inch))
        
        footer_text = Paragraph(
            '<i>本报告由 PDF 差异对比系统自动生成</i>',
            self.body_style
        )
        elements.append(footer_text)
        
        return elements
    
    def _escape_html(self, text: str) -> str:
        if not text:
            return ''
        
        html_escape_map = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&apos;',
            '\n': '<br/>',
        }
        
        for char, escaped in html_escape_map.items():
            text = text.replace(char, escaped)
        
        return text
    
    def _truncate_text(self, text: str, max_length: int = 200) -> str:
        if not text or len(text) <= max_length:
            return text
        return text[:max_length] + '...'
