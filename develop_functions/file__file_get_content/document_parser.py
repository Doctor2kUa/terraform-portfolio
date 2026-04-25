import io
from collections import OrderedDict
from typing import Literal, TypeAlias

import markdown_to_json  # type: ignore[import-untyped]
from consts import AVAILABLE_FILES_EXTENSIONS
from docx import Document
from pdf2docx import Converter  # type: ignore[import-untyped]
from slugify import slugify

FileConversionType: TypeAlias = Literal["string", "dictionary"]


class DocumentParser:

    def parse(
        self,
        file_name: str,
        content_bytes: bytes,
        upload_format: FileConversionType = "string",
    ) -> str | dict[str, str]:
        """
        Extracts the text from document:
        - dict splitted by titles
        or
        - str of whole document, if titles are not provided
        """
        if len(file_name.split(".")) == 1:
            raise ValueError("Please provide file name with extension")
        match upload_format:
            case "string":
                return self.get_text_from_document_raw(file_name, content_bytes)
            case "dictionary":
                return self.get_text_from_document_by_titles(file_name, content_bytes)

    @staticmethod
    def text_md_to_dict(md: str, slugify_keys: bool = True) -> dict:
        """
        Turns md text to json.
        Ex:
            # About you
            You're Assistant
            ->
            slugify_keys:
                {"about_you": "You're Assistant"}
            not slugify_keys:
                {"About you": "You're Assistant"}
        """
        dictified = markdown_to_json.dictify(md)
        if not slugify_keys:
            return dictified
        return {slugify(k).replace("-", "_"): v for k, v in dictified.items()}

    @staticmethod
    async def docx_to_pdf(file_bytes: bytes) -> bytes:
        raise NotImplementedError

    @staticmethod
    def get_text_from_docx(
        doc: Document,
        upload_format: FileConversionType = "string",
    ) -> str | dict:  # type: ignore[valid-type]
        match upload_format:
            case "string":
                return "\n".join(paragraph.text for paragraph in doc.paragraphs)  # type: ignore[attr-defined]
            case "string":
                final_dict = OrderedDict()
                # if no titles, return whole text
                if not any(
                    paragraph.style.name.startswith("Heading")
                    for paragraph in doc.paragraphs  # type: ignore[attr-defined]
                ):
                    return "\n".join(paragraph.text for paragraph in doc.paragraphs)  # type: ignore[attr-defined]

                for paragraph in doc.paragraphs:  # type: ignore[attr-defined]
                    if paragraph.style.name.startswith("Heading"):
                        final_dict[paragraph.text] = ""
                    elif len(list(final_dict.keys())):
                        key = list(final_dict.keys())[-1]
                        final_dict[key] += paragraph.text + "\n"
                return dict(final_dict)

    def get_text_from_document_by_titles(
        self,
        file_name: str,
        content_bytes: bytes,
    ) -> dict:
        """
        Extract text from the document, splitted by titles
        Args:
            :param str file_name: name of the file
            :param bytes content_bytes: content of the file in bytes
        Returns:
            str: full document text in case you didn't provide titles
            dict: A dictionary with the title as the key and the extracted text as the value
            Optional - you may not provide titles in the document

                Ex:
                - str: <entire doc content> - in case if we didn't make any titles in document
                - {"<title 1>": "<content of title 1>", "<title 2>": "<content of title 2>"}

                NOTE: we don't support multiple nested titles. Only:
                - H1 title (docx, pdf)
                - # (md)
        """
        if file_name.endswith((".txt", ".md")):
            text = content_bytes.decode("utf-8")
            if "# " in text:
                return dict(markdown_to_json.dictify(text))
            return {"": text}
        elif file_name.endswith((".doc", ".docx")):
            document = Document(io.BytesIO(content_bytes))
            return self.get_text_from_docx(document, "dictionary")
        elif file_name.endswith(".pdf"):
            # PDF is mainly an electronic print format. The Headings notion does not exist.
            # Even if we convert it to docx, we won't have headings
            # So we have to convert it to docx first, because other libs were harder to implement
            # and they're not doing that good
            # so, if you want to keep the headings, load docx files
            conv = Converter(stream=content_bytes)
            out_stream = io.BytesIO()
            conv.convert(out_stream)
            document = Document(out_stream)
            return self.get_text_from_docx(document, "dictionary")
        else:
            raise NotImplementedError(
                f'This file extension - {file_name.split(".")[-1]} is not supported yet',
            )

    def get_text_from_document_raw(self, file_name: str, content_bytes: bytes) -> str:
        """
        Extract raw text from the document
        Args:
            :param str file_name: name of the file
            :param bytes content_bytes: content of the file in bytes
        Returns:
            str: full document text
        """
        if (ext := file_name.split(".")[-1]) not in AVAILABLE_FILES_EXTENSIONS:
            raise NotImplementedError(
                f"This file extension - {ext} is not supported yet",
            )

        if file_name.endswith((".txt", ".md")):
            return content_bytes.decode("utf-8")
        elif file_name.endswith((".doc", ".docx")):
            document = Document(io.BytesIO(content_bytes))
            return self.get_text_from_docx(document, "string")
        elif file_name.endswith(".pdf"):
            # PDF is mainly an electronic print format. The Headings notion does not exist.
            # Even if we convert it to docx, we won't have headings
            # So we have to convert it to docx first, because other libs were harder to implement
            # and they're not doing that good
            # so, if you want to keep the headings, load docx files
            conv = Converter(stream=content_bytes)
            out_stream = io.BytesIO()
            conv.convert(out_stream)
            document = Document(out_stream)
            return self.get_text_from_docx(document, "string")
        else:
            raise NotImplementedError(
                f'This file extension - {file_name.split(".")[-1]} is not supported yet',
            )
