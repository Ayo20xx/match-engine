import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import requests

bronze = Path("/Users/user/projects/match-engine/bronze/E0")

bronze.mkdir(parents=True, exist_ok=True)

file_path = bronze / "E0_2526.csv"


class RequestError (Exception):
    pass
class EmptyFileError(Exception):
    pass

url = "https://football-data.co.uk/mmz4281/2526/E0.csv"
try:
    r = requests.get(url,timeout=(15,30))
    r.raise_for_status()
except requests.ConnectTimeout:
    raise TimeoutError("Failed to establish a connection in time.")  
except requests.ReadTimeout:
    raise TimeoutError("Server took too long to send data.")  
except requests.Timeout:
    raise TimeoutError("The request timed out.")  
except requests.RequestException as e :
    raise RequestError(f"The request failed{e}")

content_type=r.headers.get("Content-Type","").lower()

preview = r.content.lstrip()[:100].lower()

is_html = (
    "text/html" in content_type or preview.startswith((b"<!doctype html", b"<html"))
)

if is_html:
    raise ValueError(f"Expected CSV, but received HTML (Content-Type: {content_type})")


required = {"Date","HomeTeam", "AwayTeam"}


temp_file_path = None
try:
    with NamedTemporaryFile(
        mode="wb",
        dir=bronze,
        prefix=".E0_2526_",
        suffix= ".tmp",
        delete= False


    ) as f:
        temp_file_path = Path(f.name)
        f.write(r.content)
        f.flush()
        os.fsync(f.fileno())

        if len(r.content )== 0 or temp_file_path.stat().st_size == 0:
            raise EmptyFileError("this file is empty")
        with open(temp_file_path, "rb") as reader :
            first_line_bytes = reader.readline()


        first_line = first_line_bytes.decode("utf-8-sig", errors="ignore")

 
        columns = {col.strip() for col in first_line.strip().split(",")}

        if not required.issubset(columns):
            raise ValueError("Wrong file format")


    os.replace(temp_file_path, file_path)

except (OSError,EmptyFileError,ValueError):
    if temp_file_path and temp_file_path.exists():
        temp_file_path.unlink(missing_ok=True)
    raise


    