__version__ = "1.0.0"
__author__ = "Your Team"

def get_app():
    """Ленивая загрузка приложения FastAPI"""
    from app.main import app
    return app

__all__ = ["get_app", "__version__", "__author__"]