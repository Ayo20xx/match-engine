import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import requests

bronze = Path("/Users/user/projects/match-engine/bronze/E0")

bronze.mkdir(parents=True, exist_ok=True)

file_path = bronze / "E0_2627.csv"



url = "https://football-data.co.uk/mmz4281/2627/E0.csv"
try:
    r = requests.get(url,timeout=(10,30))
    r.raise_for_status()
except requests.ConnectTimeout:
    raise TimeoutError("Failed to establish a connection in time.")  
except requests.ReadTimeout:
    raise TimeoutError("Server took too long to send data.")  
except requests.Timeout:
    raise TimeoutError("The request timed out.")  


content_type=r.headers.get("Content-Type","").lower()

preview = r.content.lstrip()[:100].lower()

is_html = (
    "text/html" in content_type or preview.startswith((b"<!doctype html", b"<html"))
)

if is_html:
    raise ValueError(f"Expected CSV, but received HTML (Content-Type: {content_type})")





temp_file_path = None
try:
    with NamedTemporaryFile(
        mode="wb",
        dir=bronze,
        prefix=".E0_2627_",
        suffix= ".tmp",
        delete= False


    ) as f:
        temp_file_path = Path(f.name)
        f.write(r.content)
        f.flush()
        os.fsync(f.fileno())

    os.replace(temp_file_path, file_path)

except OSError:
    if temp_file_path and temp_file_path.exists():
        temp_file_path.unlink()
    raise


    