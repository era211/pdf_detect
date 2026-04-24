import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'pdf-diff-secret-key-2024'
    
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
    REPORTS_FOLDER = os.path.join(os.path.dirname(__file__), 'reports')
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max file size
    
    ALLOWED_EXTENSIONS = {'pdf'}
    
    @staticmethod
    def init_app(app):
        # Create required folders if they don't exist
        for folder in [Config.UPLOAD_FOLDER, Config.REPORTS_FOLDER]:
            if not os.path.exists(folder):
                os.makedirs(folder)
