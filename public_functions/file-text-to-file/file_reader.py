import io
import os
import re
import subprocess
import sys
import tempfile
import zipfile

import pypdfium2 as pdfium


class LibreOfficeError(Exception):
    def __init__(self, output: str) -> None:
        self.output = output


class FileReader:
    def __init__(self, file_data: bytes) -> None:
        self._file_data = file_data

    @staticmethod
    def get_file_extension_from_bytes(file_bytes: bytes) -> str:
        # Dictionary of magic numbers mapped to file extensions
        magic_numbers = {
            b"\xff\xd8\xff": "jpg",  # JPEG
            b"\x89PNG\r\n\x1a\n": "png",  # PNG
            b"%PDF": "pdf",  # PDF
            b"PK\x03\x04": "zip",  # ZIP (also DOCX, XLSX, PPTX)
            b"GIF87a": "gif",  # GIF87a
            b"GIF89a": "gif",  # GIF89a
        }

        for signature, extension in magic_numbers.items():
            if file_bytes.startswith(signature) and extension != "zip":
                return extension
            # else it's office formats
            else:
                return FileReader.get_office_file_type(file_bytes)

        return "unknown"

    @staticmethod
    def get_office_file_type(file_bytes: bytes) -> str:
        if file_bytes.startswith(b"PK\x03\x04"):  # Check for ZIP magic number
            with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
                # Check for specific internal files
                if "[Content_Types].xml" in zf.namelist():
                    for name in zf.namelist():
                        if "word/" in name:
                            return "docx"
                        elif "xl/" in name:
                            return "xlsx"
                        elif "ppt/" in name:
                            return "pptx"
        elif file_bytes.startswith(b"\xd0\xcf\x11\xe0"):  # Check for OLE magic number
            return "doc/xls/ppt (legacy format)"
        return "unknown"

    @staticmethod
    async def convert_pdf_to_image(file_bytes: bytes) -> list[bytes] | None:
        """Returns list of bytes of images (image of every file page)"""
        pdf = pdfium.PdfDocument(io.BytesIO(file_bytes))
        images = []
        for i in range(len(pdf)):
            page = pdf[i]
            image = page.render(scale=4).to_pil()
            buffered = io.BytesIO()
            image.save(buffered, format="JPEG")
            img_byte = buffered.getvalue()
            images.append(img_byte)
        return images

    @staticmethod
    async def convert_docx_to_image(file_bytes: bytes) -> list[bytes] | None:
        """Returns list of bytes of images (image of every file page)"""
        # convert to pdf first, then extract images
        pdf_content = FileReader.convert_docx_to_pdf(file_bytes)
        return await FileReader.convert_pdf_to_image(pdf_content)

    @staticmethod
    def convert_docx_to_pdf(docx_content: bytes) -> bytes:
        def libreoffice_exec() -> str:
            # TODO: Provide support for more platforms
            if sys.platform == "darwin":
                return "/Applications/LibreOffice.app/Contents/MacOS/soffice"
            return "libreoffice"

        # Create temporary files for input and output
        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as temp_input:
            temp_input.write(docx_content)
            temp_input_path = temp_input.name

        with tempfile.TemporaryDirectory() as temp_output_dir:
            # Call LibreOffice to convert to PDF
            args = [
                libreoffice_exec(),
                "--headless",
                "--nodefault",
                "--convert-to",
                "pdf",
                "--outdir",
                temp_output_dir,
                temp_input_path,
            ]

            process = subprocess.run(  # noqa: UP022
                args,  # noqa: S603
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )

            if process.returncode != 0:
                raise LibreOfficeError(process.stderr.decode())

            # Find the output PDF file name
            pdf_filename_match = re.search(
                r"-> (.*?) using filter",
                process.stdout.decode(),
            )
            if not pdf_filename_match:
                raise LibreOfficeError("Conversion failed: " + process.stdout.decode())

            pdf_filename = pdf_filename_match.group(1)
            pdf_path = os.path.join(  # noqa: PTH118
                temp_output_dir,
                os.path.basename(pdf_filename),  # noqa: PTH119
            )

            # Read the PDF into memory
            with open(pdf_path, "rb") as pdf_file:  # noqa: PTH123
                pdf_content = pdf_file.read()

        # Clean up the input temporary file
        os.remove(temp_input_path)  # noqa: PTH107

        return pdf_content

    @staticmethod
    async def convert_file(file_bytes: bytes, extension: str) -> list[bytes] | None:
        if extension == "pdf":
            return await FileReader.convert_pdf_to_image(file_bytes)
        elif extension in ["doc", "docx"]:
            return await FileReader.convert_docx_to_image(file_bytes)
        # supported by OpenAI
        elif extension in ["png", "jpeg", "jpg", "gif", "webp"]:
            return [file_bytes]
        else:
            raise ValueError(f"Unsupported file type: {extension}")

    @staticmethod
    async def convert_file_to_image(
        file_name: str, file_bytes: bytes  # ex: "test.pdf"
    ) -> list[bytes] | None:
        """
        Works with pdf, doc, docx, image formats
        Returns list of bytes of images (image of every file page)
        """
        extension = file_name or None
        if extension is not None:
            extension = extension.split(".")[-1]
        return await FileReader.convert_file(
            file_bytes,
            extension,
        )

    @staticmethod
    async def convert_file_bytes_to_image(file_bytes: bytes) -> list[bytes] | None:
        """
        Works with bytes representation of pdf, doc, docx, image formats
        Returns list of bytes of images (image of every file page)
        """
        extension = FileReader.get_file_extension_from_bytes(file_bytes)
        return await FileReader.convert_file(file_bytes, extension)
