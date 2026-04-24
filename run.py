import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import uuid
from datetime import datetime

from config import Config

print("Importing backend modules...")
from backend.pdf_parser import PDFParser
print("  - PDFParser loaded")
from backend.diff_engine import DiffEngine
print("  - DiffEngine loaded")
from backend.report_generator import ReportGenerator
print("  - ReportGenerator loaded")

app = Flask(__name__)
app.config.from_object(Config)
Config.init_app(app)
CORS(app)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def save_uploaded_file(file_obj, folder):
    if file_obj and allowed_file(file_obj.filename):
        filename = str(uuid.uuid4()) + '_' + file_obj.filename
        filepath = os.path.join(folder, filename)
        file_obj.save(filepath)
        return filepath
    return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/compare', methods=['POST'])
def compare_pdfs():
    try:
        if 'pdf1' not in request.files or 'pdf2' not in request.files:
            return jsonify({'error': '请上传两个 PDF 文件'}), 400
        
        pdf1 = request.files['pdf1']
        pdf2 = request.files['pdf2']
        
        if pdf1.filename == '' or pdf2.filename == '':
            return jsonify({'error': '请选择有效的 PDF 文件'}), 400
        
        pdf1_path = save_uploaded_file(pdf1, app.config['UPLOAD_FOLDER'])
        pdf2_path = save_uploaded_file(pdf2, app.config['UPLOAD_FOLDER'])
        
        if not pdf1_path or not pdf2_path:
            return jsonify({'error': '文件保存失败'}), 500
        
        print(f"Parsing PDF1: {pdf1_path}")
        parser = PDFParser()
        pdf1_content = parser.parse(pdf1_path)
        print(f"Parsing PDF2: {pdf2_path}")
        pdf2_content = parser.parse(pdf2_path)
        
        if not pdf1_content or not pdf2_content:
            return jsonify({'error': 'PDF 解析失败，请确保文件格式正确'}), 400
        
        print("Comparing PDFs...")
        diff_engine = DiffEngine()
        
        paragraph_diff = diff_engine.compare_paragraphs(
            pdf1_content.get('full_text', ''),
            pdf2_content.get('full_text', '')
        )
        
        sentence_diff = diff_engine.compare_sentences(
            pdf1_content.get('full_text', ''),
            pdf2_content.get('full_text', '')
        )
        
        stats = diff_engine.get_statistics(paragraph_diff)
        print(f"Stats: {stats}")
        
        result = {
            'success': True,
            'stats': stats,
            'paragraph_diff': paragraph_diff,
            'sentence_diff': sentence_diff,
            'pdf1_info': {
                'filename': pdf1.filename,
                'page_count': pdf1_content.get('page_count', 0),
                'word_count': len(pdf1_content.get('full_text', '').split())
            },
            'pdf2_info': {
                'filename': pdf2.filename,
                'page_count': pdf2_content.get('page_count', 0),
                'word_count': len(pdf2_content.get('full_text', '').split())
            },
            'timestamp': datetime.now().isoformat()
        }
        
        result_id = str(uuid.uuid4())
        result['result_id'] = result_id
        
        print("Generating report...")
        report_generator = ReportGenerator(app.config['REPORTS_FOLDER'])
        report_path = report_generator.generate_report(
            pdf1.filename,
            pdf2.filename,
            paragraph_diff,
            stats
        )
        
        if report_path:
            result['report_download_url'] = f'/api/download/{os.path.basename(report_path)}'
            print(f"Report generated: {report_path}")
        
        return jsonify(result)
        
    except Exception as e:
        print(f'Error in compare_pdfs: {str(e)}')
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'处理过程中发生错误: {str(e)}'}), 500

@app.route('/api/download/<filename>', methods=['GET'])
def download_report(filename):
    try:
        report_path = os.path.join(app.config['REPORTS_FOLDER'], filename)
        if os.path.exists(report_path):
            return send_file(
                report_path,
                as_attachment=True,
                download_name=f'diff_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
            )
        return jsonify({'error': '报告不存在'}), 404
    except Exception as e:
        return jsonify({'error': f'下载失败: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("=" * 50)
    print("PDF 差异对比工具")
    print("=" * 50)
    print(f"上传文件夹: {app.config['UPLOAD_FOLDER']}")
    print(f"报告文件夹: {app.config['REPORTS_FOLDER']}")
    print("=" * 50)
    print("服务器启动中...")
    print("请在浏览器中访问: http://localhost:5000")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
