from fastapi.templating import Jinja2Templates

from app.config import BASE_DIR

templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")


def static_version() -> int:
    css_path = BASE_DIR / "app" / "static" / "css" / "style.css"
    return int(css_path.stat().st_mtime)


templates.env.globals["static_version"] = static_version
