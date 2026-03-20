"""Application configuration and environment settings."""
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).parent.parent
UPLOADS_DIR = ROOT_DIR / "uploads"
UPLOADS_DIR.mkdir(exist_ok=True)
load_dotenv(ROOT_DIR / '.env')

# JWT Configuration
JWT_SECRET = os.getenv("JWT_SECRET", "product-builder-secret-key-2026")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# Program/Tab mappings
PROGRAM_TABS = {
    "Program A": ["Region 1", "Region 2", "Region 3", "Region 4", "Region 5"],
    "Program B": ["Region 1", "Region 2", "Region 3", "Region 4", "Region 5"],
    "Program C": ["Region 1", "Region 3", "Region 4", "Region 5"],
}

# Default mapping columns
DEFAULT_COLUMNS = [
    {"id": "col_section", "name": "Section", "key": "section", "order": 0, "width": "w-[12%]", "editable": True, "deletable": False},
    {"id": "col_source_label", "name": "Source Label", "key": "cas_label", "order": 1, "width": "w-[15%]", "editable": True, "deletable": True},
    {"id": "col_source_field", "name": "Source Field", "key": "cas_api_field", "order": 2, "width": "w-[15%]", "editable": True, "deletable": True},
    {"id": "col_sf_object", "name": "SF Object", "key": "sf_object", "order": 3, "width": "w-[12%]", "editable": True, "deletable": True},
    {"id": "col_sf_field", "name": "SF Field", "key": "sf_field", "order": 4, "width": "w-[15%]", "editable": True, "deletable": True},
]

# Chunk size for file uploads
CHUNK_SIZE = 1024 * 1024  # 1MB chunks
