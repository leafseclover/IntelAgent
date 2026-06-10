"""File parsers for importing threat intelligence."""
import csv
import json
import io
from datetime import datetime
from typing import List, Dict


def parse_csv(file) -> List[Dict]:
    """Parse CSV file content into dict list."""
    content = file.read().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(content))
    return [row for row in reader]


def parse_json(file) -> List[Dict]:
    """Parse JSON file content into dict list."""
    content = file.read().decode("utf-8")
    data = json.loads(content)
    if isinstance(data, dict):
        data = data.get("data", data.get("results", [data]))
    return data


def parse_excel(file) -> List[Dict]:
    """Parse Excel file content into dict list."""
    import openpyxl
    wb = openpyxl.load_workbook(file, read_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [str(h) if h else f"col_{i}" for i, h in enumerate(rows[0])]
    return [dict(zip(headers, row)) for row in rows[1:] if any(row)]


def get_parser(file_type: str):
    parsers = {"csv": parse_csv, "json": parse_json, "xlsx": parse_excel}
    return parsers.get(file_type)
