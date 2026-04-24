import os
import sys
import uuid
import traceback
from datetime import datetime
from typing import List, Dict, Optional, Tuple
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
    FONT_CONFIGS = [
        {
            'name': 'SimSun',
            'paths': ['C:/Windows/Fonts/simsun.ttc', 'C:/Windows/Fonts/simsun.ttf'],
            'subfont': 0
        },
        {
            'name': 'MicrosoftYaHei',
            'paths': ['C:/Windows/Fonts/msyh.ttc', 'C:/Windows/Fonts/msyh.ttf'],
            'subfont': 0
        },
        {
            'name': 'SimHei',
            'paths': ['C:/Windows/Fonts/simhei.ttc', 'C:/Windows/Fonts/simhei.ttf'],
            'subfont': 0
        },
    ]
    
    def __init__(self, output_folder: str):
        self.output_folder = output_folder
        self.font_name = 'Helvetica'
        self.font_name_bold = 'Helvetica-Bold'
        self.font_registered = False
        self.setup_log = []
        
        self._setup_fonts()
        self._setup_styles()
    
    def _log(self, message: str):
        print(f"[ReportGenerator] {message}")
        self.setup_log.append(message)
    
    def _setup_fonts(self):
        self._log("Setting up fonts...")
        
        if sys.platform == 'win32':
            for font_config in self.FONT_CONFIGS:
                for font_path in font_config['paths']:
                    if os.path.exists(font_path):
                        try:
                            self._log(f"Attempting to register font: {font_path}")
                            
                            if font_path.lower().endswith('.ttc'):
                                font = TTFont(font_config['name'], font_path, subfontIndex=font_config['subfont'])
                            else:
                                font = TTFont(font_config['name'], font_path)
                            
                            pdfmetrics.registerFont(font)
                            
                            self.font_name = font_config['name']
                            self.font_name_bold = font_config['name']
                            self.font_registered = True
                            
                            self._log(f"Successfully registered font: {font_config['name']} from {font_path}")
                            return
                            
                        except Exception as e:
                            self._log(f"Failed to register {font_path}: {str(e)}")
                            continue
        
        try:
            self._log("Trying built-in STSong-Light font...")
            from reportlab.pdfbase.cidfonts import UnicodeCIDFont
            font = UnicodeCIDFont('STSong-Light')
            pdfmetrics.registerFont(font)
            self.font_name = 'STSong-Light'
            self.font_name_bold = 'STSong-Light'
            self.font_registered = True
            self._log("Successfully registered STSong-Light font")
            return
        except Exception as e:
            self._log(f"Failed to register STSong-Light: {str(e)}")
        
        self._log(f"Warning: Using default fonts. font_name={self.font_name}, font_name_bold={self.font_name_bold}")
        self._log("Chinese text may appear as garbled characters!")
    
    def _setup_styles(self):
        self._log(f"Setting up styles with font: {self.font_name}")
        
        self.styles = getSampleStyleSheet()
        
        base_font_size = 11
        base_leading = 20
        
        self.title_style = ParagraphStyle(
            'PDFDiffTitle',
            parent=self.styles['Normal'],
            fontName=self.font_name_bold,
            fontSize=18,
            leading=26,
            spaceAfter=20,
            textColor=colors.HexColor('#1a365d'),
            alignment=1
        )
        
        self.heading1_style = ParagraphStyle(
            'PDFDiffHeading1',
            parent=self.styles['Normal'],
            fontName=self.font_name_bold,
            fontSize=14,
            leading=22,
            spaceBefore=15,
            spaceAfter=10,
            textColor=colors.HexColor('#2d3748')
        )
        
        self.heading2_style = ParagraphStyle(
            'PDFDiffHeading2',
            parent=self.styles['Normal'],
            fontName=self.font_name_bold,
            fontSize=12,
            leading=18,
            spaceBefore=12,
            spaceAfter=6,
            textColor=colors.HexColor('#4a5568')
        )
        
        self.body_style = ParagraphStyle(
            'PDFDiffBody',
            parent=self.styles['Normal'],
            fontName=self.font_name,
            fontSize=base_font_size,
            leading=base_leading,
            spaceBefore=4,
            spaceAfter=4,
            textColor=colors.HexColor('#2d3748')
        )
        
        self.added_style = ParagraphStyle(
            'PDFDiffAdded',
            parent=self.body_style,
            fontName=self.font_name,
            fontSize=base_font_size,
            leading=base_leading,
            textColor=colors.HexColor('#155724'),
            backColor=colors.HexColor('#d4edda')
        )
        
        self.deleted_style = ParagraphStyle(
            'PDFDiffDeleted',
            parent=self.body_style,
            fontName=self.font_name,
            fontSize=base_font_size,
            leading=base_leading,
            textColor=colors.HexColor('#721c24'),
            backColor=colors.HexColor('#f8d7da')
        )
        
        self.modified_style = ParagraphStyle(
            'PDFDiffModified',
            parent=self.body_style,
            fontName=self.font_name,
            fontSize=base_font_size,
            leading=base_leading,
            textColor=colors.HexColor('#856404'),
            backColor=colors.HexColor('#fff3cd')
        )
        
        self.label_style = ParagraphStyle(
            'PDFDiffLabel',
            parent=self.body_style,
            fontName=self.font_name_bold,
            fontSize=base_font_size,
            leading=base_leading,
            spaceBefore=6,
            spaceAfter=2
        )
    
    def _safe_paragraph(self, text: str, style=None, max_length: int = 500) -> Paragraph:
        if style is None:
            style = self.body_style
        
        if not text:
            text = ''
        
        text = str(text)
        
        if len(text) > max_length:
            text = text[:max_length] + '...'
        
        escaped_text = self._escape_html(text)
        
        try:
            return Paragraph(escaped_text, style)
        except Exception as e:
            self._log(f"Paragraph error: {str(e)}")
            return Paragraph(self._escape_html(f"[文本解析错误: {str(e)[:50]}]"), style)
    
    def _create_simple_table(self, data: List[List], col_widths: List[float] = None):
        if col_widths is None:
            col_widths = [2*inch, 4*inch]
        
        table = Table(data, colWidths=col_widths)
        
        table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), self.font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f7fafc')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        return table
    
    def generate_report(
        self,
        pdf1_name: str,
        pdf2_name: str,
        diff_result: List[Dict],
        stats: Dict,
        output_filename: Optional[str] = None
    ) -> Optional[str]:
        self._log("=" * 50)
        self._log("Generating PDF report...")
        self._log(f"pdf1_name: {pdf1_name}")
        self._log(f"pdf2_name: {pdf2_name}")
        self._log(f"diff_result count: {len(diff_result) if diff_result else 0}")
        self._log(f"stats: {stats}")
        
        if not output_filename:
            output_filename = f'diff_report_{uuid.uuid4().hex[:8]}.pdf'
        
        output_path = os.path.join(self.output_folder, output_filename)
        self._log(f"Output path: {output_path}")
        
        try:
            if not os.path.exists(self.output_folder):
                os.makedirs(self.output_folder)
                self._log(f"Created output folder: {self.output_folder}")
            
            self._log("Creating document...")
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=2*cm,
                leftMargin=2*cm,
                topMargin=2*cm,
                bottomMargin=2*cm
            )
            
            story = []
            
            self._log("Building title section...")
            story.extend(self._create_title_section(pdf1_name, pdf2_name))
            
            self._log("Building summary section...")
            story.extend(self._create_summary_section(stats))
            
            self._log("Building diff section...")
            story.extend(self._create_detailed_diff_section(diff_result))
            
            story.extend(self._create_footer_section())
            
            self._log(f"Building PDF with {len(story)} elements...")
            doc.build(story)
            
            self._log(f"Report generated successfully: {output_path}")
            self._log("=" * 50)
            
            return output_path
            
        except Exception as e:
            self._log(f"Error generating report: {str(e)}")
            self._log(traceback.format_exc())
            return None
    
    def _create_title_section(self, pdf1_name: str, pdf2_name: str) -> List:
        elements = []
        
        title = self._safe_paragraph('PDF 差异对比报告', self.title_style)
        elements.append(title)
        
        time_text = f'生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'
        elements.append(self._safe_paragraph(time_text, self.body_style))
        
        elements.append(Spacer(1, 0.2*inch))
        
        file_info_data = [
            ['原始文件:', pdf1_name],
            ['修改文件:', pdf2_name]
        ]
        
        file_info = self._create_simple_table(file_info_data, [2*inch, 4*inch])
        elements.append(file_info)
        
        elements.append(Spacer(1, 0.3*inch))
        
        return elements
    
    def _create_summary_section(self, stats: Dict) -> List:
        elements = []
        
        elements.append(self._safe_paragraph('一、对比概览', self.heading1_style))
        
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
        ratio_text = f'<b>变更比例:</b> {change_ratio:.1f}%'
        elements.append(self._safe_paragraph(ratio_text, self.body_style))
        
        word_text = (
            f'<b>新增字数:</b> {stats.get("added_words", 0)} 字 | '
            f'<b>删除字数:</b> {stats.get("deleted_words", 0)} 字 | '
            f'<b>修改字数:</b> {stats.get("changed_words", 0)} 字'
        )
        elements.append(self._safe_paragraph(word_text, self.body_style))
        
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
        
        elements.append(self._safe_paragraph('二、详细差异', self.heading1_style))
        elements.append(Spacer(1, 0.1*inch))
        
        if not diff_result or len(diff_result) == 0:
            elements.append(self._safe_paragraph('未检测到差异', self.body_style))
            return elements
        
        max_segments = 100
        if len(diff_result) > max_segments:
            warning = self._safe_paragraph(
                f'注意: 共 {len(diff_result)} 个差异段落，仅显示前 {max_segments} 个',
                self.body_style
            )
            elements.append(warning)
            diff_result = diff_result[:max_segments]
        
        for idx, segment in enumerate(diff_result, 1):
            seg_type = segment.get('type', 'unchanged')
            
            section_elements = []
            
            title_text = f'2.{idx} 段落 {idx}'
            section_elements.append(self._safe_paragraph(title_text, self.heading2_style))
            
            if seg_type == 'unchanged':
                content = segment.get('content', '')
                if content:
                    section_elements.append(self._safe_paragraph(content, self.body_style))
            
            elif seg_type == 'added':
                content = segment.get('content', '')
                if content:
                    section_elements.append(self._safe_paragraph('<b>[新增]</b>', self.label_style))
                    section_elements.append(self._safe_paragraph(content, self.added_style))
            
            elif seg_type == 'deleted':
                content = segment.get('content', '')
                if content:
                    section_elements.append(self._safe_paragraph('<b>[删除]</b>', self.label_style))
                    section_elements.append(self._safe_paragraph(content, self.deleted_style))
            
            elif seg_type == 'modified':
                old_content = segment.get('old_content', '')
                new_content = segment.get('new_content', '')
                
                section_elements.append(self._safe_paragraph('<b>[修改]</b>', self.label_style))
                
                if old_content:
                    section_elements.append(self._safe_paragraph('<i>修改前:</i>', self.body_style))
                    section_elements.append(self._safe_paragraph(old_content, self.deleted_style))
                
                if new_content:
                    section_elements.append(self._safe_paragraph('<i>修改后:</i>', self.body_style))
                    section_elements.append(self._safe_paragraph(new_content, self.added_style))
            
            section_elements.append(Spacer(1, 0.15*inch))
            
            elements.extend(section_elements)
        
        return elements
    
    def _create_footer_section(self) -> List:
        elements = []
        elements.append(Spacer(1, 0.5*inch))
        
        footer_text = '<i>本报告由 PDF 差异对比系统自动生成</i>'
        elements.append(self._safe_paragraph(footer_text, self.body_style))
        
        return elements
    
    def _escape_html(self, text: str) -> str:
        if not text:
            return ''
        
        text = str(text)
        
        html_escape_map = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&apos;',
        }
        
        for char, escaped in html_escape_map.items():
            text = text.replace(char, escaped)
        
        text = text.replace('\n', '<br/>')
        
        return text
