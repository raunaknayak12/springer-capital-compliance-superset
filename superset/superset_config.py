# Superset Configuration for Pod Initiative Compliance Analytics
import os

ROW_LIMIT = 50000
SUPERSET_WEBSERVER_PORT = 8088

# Feature flags
FEATURE_FLAGS = {
    "DASHBOARD_CROSS_FILTERS": True,
    "DASHBOARD_NATIVE_FILTERS": True,
    "ENABLE_EXPLORE_JSON_CSRF_PROTECTION": False,
    "HORIZONTAL_FILTER_BAR": True,
}

# Strong alphanumeric secret key
SECRET_KEY = "c3ByaW5nZXJfY29tcGxpYW5jZV9zZWNyZXRfa2V5XzIwMjZfZGx5bmFjX2FpX3N1cGVyc2V0X2FudGlncmF2aXR5X3Byb2Q="

# Local database file
DATA_DIR = os.path.abspath(os.path.dirname(__file__))
SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(DATA_DIR, 'superset.db').replace(os.sep, '/')}"

# CSV Upload settings
CSV_EXTENSIONS = {"csv", "tsv", "txt"}
UPLOAD_FOLDER = os.path.join(DATA_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
ENABLE_PROXY_FIX = True

# Patch Superset UI bug where frontend sends literal string "undefined" for SQLite/schemaless databases
def FLASK_APP_MUTATOR(app):
    try:
        from superset.commands.database.uploaders.base import UploadCommand
        _orig_upload_init = UploadCommand.__init__
        def _patched_upload_init(self, model_id, table_name, file, schema, reader):
            if schema in ("undefined", "null", ""):
                schema = None
            _orig_upload_init(self, model_id, table_name, file, schema, reader)
        UploadCommand.__init__ = _patched_upload_init
    except Exception:
        pass



