import re
from typing import Any, Dict, List, Optional

from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod
from utils import extract_office_xml_text

GOOGLE_DRIVE_API = "https://www.googleapis.com/drive/v3"
GOOGLE_DOCS_API = "https://docs.googleapis.com/v1"


class GoogleDocsClient:
    """
    Adapter for working with Google Docs/Drive API with explicit access tokens.
    All requests include Authorization headers with Bearer tokens.
    """

    def __init__(self, google_access_token: str):
        if not google_access_token:
            raise ValueError("Missing google_access_token")
        self.headers = {
            "Authorization": f"Bearer {google_access_token}",
            "Accept": "application/json",
        }

    # Search for Google Docs by name using Drive API
    async def search_docs(
        self, query: str, page_size: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search for Google Docs files via Google Drive API.
        """
        escaped_query = query.replace("'", "\\'")
        params = {
            "q": f"name contains '{escaped_query}' and mimeType='application/vnd.google-apps.document' and trashed=false",
            "pageSize": page_size,
            "fields": "files(id, name, createdTime, modifiedTime, webViewLink)",
        }
        rsp = await httpx_manager.async_request(
            url=f"{GOOGLE_DRIVE_API}/files",
            method=HTTPMethod.GET,
            params=params,
            headers=self.headers,
        )
        rsp.raise_for_status()
        files = rsp.json().get("files", [])
        return files

    # List Google Docs in a Drive folder
    async def list_docs_in_folder(
        self, folder_id: str = "root", page_size: int = 100
    ) -> List[Dict[str, Any]]:
        """
        List all Google Docs in a folder using Drive API.
        """
        params = {
            "q": f"'{folder_id}' in parents and mimeType='application/vnd.google-apps.document' and trashed=false",
            "pageSize": page_size,
            "fields": "files(id, name, modifiedTime, webViewLink)",
        }
        rsp = await httpx_manager.async_request(
            url=f"{GOOGLE_DRIVE_API}/files",
            method=HTTPMethod.GET,
            params=params,
            headers=self.headers,
        )
        rsp.raise_for_status()
        return rsp.json().get("files", [])

    # Get Google Doc content (detect if Google Doc or .docx/office file)
    async def get_doc_content(self, document_id: str) -> Dict[str, Any]:
        """
        Get the content and metadata of a file given a file/document ID.
        (Handles both native Google Doc and office files)
        """
        # Get file metadata
        rsp = await httpx_manager.async_request(
            url=f"{GOOGLE_DRIVE_API}/files/{document_id}",
            method=HTTPMethod.GET,
            # params={"fields": "id,name,mimeType,webViewLink"},
            headers=self.headers,
        )
        rsp.raise_for_status()
        metadata = rsp.json()
        mime_type = metadata.get("mimeType", "")
        file_name = metadata.get("name", "")
        web_view_link = metadata.get("webViewLink", "")

        # Native Google Doc
        if mime_type == "application/vnd.google-apps.document":
            doc_rsp = await httpx_manager.async_request(
                url=f"{GOOGLE_DOCS_API}/documents/{document_id}",
                method=HTTPMethod.GET,
                headers=self.headers,
                params={"includeTabsContent": "true"},
            )
            doc_rsp.raise_for_status()
            doc_data = doc_rsp.json()
            content = extract_gdoc_text(doc_data)
        else:
            # For non-native docs, download file
            export_mime = None  # For further extensions
            if export_mime:
                url = f"{GOOGLE_DRIVE_API}/files/{document_id}/export"
                params = {"mimeType": export_mime}
            else:
                url = f"{GOOGLE_DRIVE_API}/files/{document_id}?alt=media"
                params = None

            file_rsp = await httpx_manager.async_request(
                url=url, method=HTTPMethod.GET, headers=self.headers, params=params
            )
            file_rsp.raise_for_status()
            file_bytes = file_rsp.content
            # Try extracting text from Office XML (Word/Excel/PPTX)
            content = extract_office_xml_text(
                file_bytes, mime_type
            ) or file_bytes.decode("utf-8", errors="ignore")
        return {
            "id": metadata.get("id"),
            "name": file_name,
            "mimeType": mime_type,
            "webViewLink": web_view_link,
            "content": content,
        }

    # Create a new Google Doc with optional text content
    async def create_doc(self, title: str, content: str = "") -> Dict[str, Any]:
        """
        Creates a new Google Doc, and optionally inserts initial content.
        """
        doc_rsp = await httpx_manager.async_request(
            url=f"{GOOGLE_DOCS_API}/documents",
            method=HTTPMethod.POST,
            headers=self.headers,
            data_for_json={"title": title},
        )
        doc_rsp.raise_for_status()
        doc = doc_rsp.json()
        doc_id = doc.get("documentId")
        # Insert content if provided
        if content:
            await httpx_manager.async_request(
                url=f"{GOOGLE_DOCS_API}/documents/{doc_id}:batchUpdate",
                method=HTTPMethod.POST,
                headers=self.headers,
                data_for_json={
                    "requests": [
                        {"insertText": {"location": {"index": 1}, "text": content}}
                    ]
                },
            )
        return {
            "documentId": doc_id,
            "title": title,
            "webViewLink": f"https://docs.google.com/document/d/{doc_id}/edit",
        }

    async def delete_text_by_index(
        self, document_id: str, start_idx: int, end_idx: int
    ) -> dict:
        """
        Delete text in the doc in range [start_idx, end_idx). Indices are inclusive-exclusive.
        """
        # Docs API: https://developers.google.com/docs/api/reference/rest/v1/documents/batchUpdate
        req = {
            "requests": [
                {
                    "deleteContentRange": {
                        "range": {"startIndex": start_idx, "endIndex": end_idx}
                    }
                }
            ]
        }
        rsp = await httpx_manager.async_request(
            url=f"{GOOGLE_DOCS_API}/documents/{document_id}:batchUpdate",
            method=HTTPMethod.POST,
            headers=self.headers,
            data_for_json=req,
        )
        rsp.raise_for_status()
        return {"status": "ok"}

    async def delete_text_by_phrase(self, document_id: str, phrase: str) -> dict:
        """
        Delete all occurrences of the phrase in the document.
        """
        # 1. Download text & map phrase offsets
        doc_data = await self.get_doc_content(document_id)
        content_text = doc_data.get("content", "")

        # Find all occurrences of the phrase
        matches = [m for m in re.finditer(re.escape(phrase), content_text)]
        if not matches:
            return {"deleted": 0, "status": "not_found"}

        # Each delete must be from end to start, to keep indices valid
        batch_requests = []
        for m in reversed(matches):
            batch_requests.append(
                {
                    "deleteContentRange": {
                        "range": {"startIndex": m.start(), "endIndex": m.end()}
                    }
                }
            )

        req = {"requests": batch_requests}
        rsp = await httpx_manager.async_request(
            url=f"{GOOGLE_DOCS_API}/documents/{document_id}:batchUpdate",
            method=HTTPMethod.POST,
            headers=self.headers,
            data_for_json=req,
        )
        rsp.raise_for_status()
        return {"status": "ok", "deleted": len(matches)}

    async def get_document_end_index(self, document_id: str) -> int:
        # Get doc to find last valid content index
        doc_rsp = await httpx_manager.async_request(
            url=f"{GOOGLE_DOCS_API}/documents/{document_id}",
            method=HTTPMethod.GET,
            headers=self.headers,
            params={},
        )
        doc_rsp.raise_for_status()
        doc_data = doc_rsp.json()
        # Find the last index in the content
        content = doc_data.get("body", {}).get("content", [])
        # The last element's endIndex is the end of the doc
        last_para = content[-1] if content else None
        index = (
            last_para.get("endIndex", 2) - 1
            if last_para and "endIndex" in last_para
            else 1
        )
        return index

    async def get_document_specific_text_start_n_end_index(
        self, document_id: str, text: str
    ) -> tuple[int, int]:
        # Get doc to find last valid content index
        doc_rsp = await httpx_manager.async_request(
            url=f"{GOOGLE_DOCS_API}/documents/{document_id}",
            method=HTTPMethod.GET,
            headers=self.headers,
            params={},
        )
        doc_rsp.raise_for_status()
        doc_data = doc_rsp.json()
        # Find the last index in the content
        content = doc_data.get("body", {}).get("content", [])
        text_lower = text.strip().lower()

        appropriate_content_chunk = next(
            (
                c
                for c in content
                if text_lower
                in (
                    c.get("paragraph", {})
                    .get("elements", [{}])[0]
                    .get("textRun", {})
                    .get("content", "__no_content_for_mcp__")
                    .strip()
                    .lower()
                )
            ),
            None,
        )

        if appropriate_content_chunk:
            element = (
                appropriate_content_chunk.get("paragraph", {})
                .get("elements", [{}])[0]
                .get("textRun", {})
            )
            content_text = element.get("content", "")
            paragraph_start = appropriate_content_chunk.get("startIndex", 1)

            # Looking for the offset of the text
            relative_offset = content_text.lower().find(text_lower)

            if relative_offset != -1:
                start_index = paragraph_start + relative_offset
                end_index = start_index + len(text)
            else:
                start_index = None
                end_index = None
        else:
            start_index = None
            end_index = None
        return start_index, end_index

    async def insert_text(
        self, document_id: str, text: str, index: Optional[int] = None
    ) -> dict:
        """
        Insert text into the document at given index, or at end if None.
        """
        if index is None:
            index = await self.get_document_end_index(document_id)
        req = {
            "requests": [{"insertText": {"location": {"index": index}, "text": text}}]
        }
        rsp = await httpx_manager.async_request(
            url=f"{GOOGLE_DOCS_API}/documents/{document_id}:batchUpdate",
            method=HTTPMethod.POST,
            headers=self.headers,
            data_for_json=req,
        )
        rsp.raise_for_status()
        return {"status": "ok", "index": index}


def extract_gdoc_text(doc_data: dict) -> str:
    """Extract plain text from Google Docs API response (with support for tabs)."""

    def extract_elements(elements, depth=0):
        lines = []
        for elem in elements or []:
            if "paragraph" in elem:
                for pe in elem.get("paragraph", {}).get("elements", []):
                    text_run = pe.get("textRun", {})
                    if "content" in text_run:
                        lines.append(text_run["content"])
            elif "table" in elem:
                for row in elem.get("table", {}).get("tableRows", []):
                    for cell in row.get("tableCells", []):
                        lines.append(
                            extract_elements(cell.get("content", []), depth + 1)
                        )
        return "".join(lines)

    output = []
    # Main body
    output.append(extract_elements(doc_data.get("body", {}).get("content", [])))
    # Tabs (if present)
    for tab in doc_data.get("tabs", []):
        tab_title = tab.get("documentTab", {}).get("title", "Untitled Tab")
        output.append(f"\n--- TAB: {tab_title} ---\n")
        output.append(
            extract_elements(
                tab.get("documentTab", {}).get("body", {}).get("content", [])
            )
        )
    return "".join(output)
