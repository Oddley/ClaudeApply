"""PDF file operations (pypdf)."""

from pathlib import Path


def _pypdf():
    try:
        import pypdf
    except ImportError as err:
        raise RuntimeError("pypdf is not installed. Run: python -m pip install -r requirements.txt") from err
    return pypdf


def page_texts(path) -> tuple:
    reader = _pypdf().PdfReader(str(path))
    return tuple(page.extract_text() or "" for page in reader.pages)


def drop_last_pages(path, count: int) -> None:
    if count <= 0:
        return
    pypdf = _pypdf()
    reader = pypdf.PdfReader(str(path))
    writer = pypdf.PdfWriter()
    for page in reader.pages[: len(reader.pages) - count]:
        writer.add_page(page)
    with open(path, "wb") as fh:
        writer.write(fh)


def merge(paths, out_path) -> None:
    writer = _pypdf().PdfWriter()
    for path in paths:
        writer.append(str(path))
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "wb") as fh:
        writer.write(fh)
