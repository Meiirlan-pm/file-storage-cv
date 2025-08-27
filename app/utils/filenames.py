import re, unicodedata, os
def safe_filename(name: str) -> str:
    # normalize unicode, replace spaces, strip bad chars
    name = unicodedata.normalize("NFKD", name)
    name = name.replace(" ", "_")
    name = re.sub(r"[^\w\.\-]", "", name)
    # avoid empty
    if not name or name in {".", ".."}:
        name = "file"
    return name[:200]
def ext(name: str) -> str:
    return os.path.splitext(name)[1].lower()
