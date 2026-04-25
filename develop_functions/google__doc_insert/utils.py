import functools
import io
import ssl
import xml.etree.ElementTree as ET
import zipfile
from typing import Callable, List, Optional


# --- Office files text extractor ---
def extract_office_xml_text(file_bytes: bytes, mime_type: str) -> Optional[str]:
    shared_strings: List[str] = []
    ns_excel_main = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    try:
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
            targets: List[str] = []
            if (
                mime_type
                == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            ):
                targets = ["word/document.xml"]
            elif (
                mime_type
                == "application/vnd.openxmlformats-officedocument.presentationml.presentation"
            ):
                targets = [n for n in zf.namelist() if n.startswith("ppt/slides/slide")]
            elif (
                mime_type
                == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            ):
                targets = [
                    n
                    for n in zf.namelist()
                    if n.startswith("xl/worksheets/sheet") and "drawing" not in n
                ]
                # Try reading sharedStrings for Excel
                try:
                    shared_strings_xml = zf.read("xl/sharedStrings.xml")
                    root = ET.fromstring(shared_strings_xml)
                    for si in root.findall(f"{{{ns_excel_main}}}si"):
                        text_parts = []
                        for t in si.findall(f".//{{{ns_excel_main}}}t"):
                            if t.text:
                                text_parts.append(t.text)
                        shared_strings.append("".join(text_parts))
                except KeyError:
                    pass
                except ET.ParseError:
                    pass
            else:
                return None
            pieces: List[str] = []
            for member in targets:
                try:
                    xml_content = zf.read(member)
                    xml_root = ET.fromstring(xml_content)
                    member_texts: List[str] = []
                    if (
                        mime_type
                        == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    ):
                        for cell in xml_root.findall(f".//{{{ns_excel_main}}}c"):
                            value = cell.find(f"{{{ns_excel_main}}}v")
                            if value is None or value.text is None:
                                continue
                            cell_type = cell.get("t")
                            if cell_type == "s":
                                try:
                                    idx = int(value.text)
                                    if 0 <= idx < len(shared_strings):
                                        member_texts.append(shared_strings[idx])
                                except Exception:
                                    pass
                            else:
                                member_texts.append(value.text)
                    else:
                        for elem in xml_root.iter():
                            if elem.tag.endswith("}t") and elem.text:
                                cleaned_text = elem.text.strip()
                                if cleaned_text:
                                    member_texts.append(cleaned_text)
                    if member_texts:
                        pieces.append(" ".join(member_texts))
                except Exception:
                    pass
            if not pieces:
                return None
            return "\n\n".join(pieces).strip()
    except Exception:
        return None


# --- Network error standardization wrapper ---


def handle_network_errors(tool_name: str):
    """
    Decorator for standardizing error handling in MCP API tools.
    Catches transient network, HTTP, and SSL errors.
    """

    def decorator(func: Callable):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except ssl.SSLError as e:
                raise Exception(f"Network SSL error in {tool_name}: {str(e)}")
            except Exception as e:
                raise Exception(f"Error in {tool_name}: {str(e)}")

        return wrapper

    return decorator
