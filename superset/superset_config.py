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

# Allow CSV upload if needed
CSV_EXTENSIONS = {"csv", "tsv", "txt"}
ENABLE_PROXY_FIX = True
SECRET_KEY = os.environ.get("SUPERSET_SECRET_KEY", "compliance_superset_secret_key_springer_2026")
