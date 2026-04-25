import io
from io import BytesIO

# import pandas as pd
from docx import Document as DocxDocument
from file_reader import FileReader
from fpdf import FPDF
from htmldocx import HtmlToDocx

# from openpyxl.styles import Font, PatternFill
from schemas import DocumentSettings


# TODO: make doc settings generic
class DocumentGenerator:
    def __init__(self, doc_data: DocumentSettings) -> None:
        self._doc_data = doc_data
        self.file_name = doc_data.name
        self.file_content = doc_data.content
        self.font_name = doc_data.pdf_font_name
        self.font_size = doc_data.pdf_font_size

    def generate_pdf(self) -> bytes:
        if self._doc_data.text_type == "html":
            self._process_html()

            # quick solution. Use existing func for docx files, then convert it to pdf
            docx_bytes = self.generate_docx()
            return FileReader.convert_docx_to_pdf(docx_bytes)
        elif self._doc_data.text_type == "plain":
            pdf = FPDF()
            pdf.add_page()
            self._add_font_to_pdf(pdf)

            pdf.multi_cell(0, 10, self.file_content)
            buffer = BytesIO()
            pdf.output(buffer)
            return buffer.getvalue()
        else:
            raise NotImplementedError("Text type not supported")

    # def generate_xlsx(self) -> bytes:
    #     if not isinstance(self.file_content, list):
    #         raise TypeError("File content must be a list of dictionary")

    #     df = pd.DataFrame(self.file_content)  # noqa: PD901
    #     buffer = BytesIO()

    #     # Write the DataFrame to the buffer as an Excel file
    #     with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
    #         df.to_excel(writer, index=False, sheet_name=self._doc_data.xlsx_sheet_name)
    #         worksheet = writer.sheets[self._doc_data.xlsx_sheet_name]

    #         # Style the header
    #         header_fill = PatternFill(
    #             start_color=self._doc_data.xlsx_headers_color,
    #             end_color=self._doc_data.xlsx_headers_color,
    #             fill_type="solid",
    #         )
    #         header_font = Font(color="000000", bold=True)

    #         for col_idx, column in enumerate(df.columns, start=1):
    #             cell = worksheet.cell(row=1, column=col_idx)
    #             cell.value = column.title()
    #             cell.fill = header_fill
    #             cell.font = header_font

    #         # set auto column widths
    #         for col_idx, column in enumerate(df.columns, start=1):
    #             # get max width by of header + content of each cell
    #             max_length = max(
    #                 [len(str(cell)) for cell in df[column].fillna("").astype(str)]
    #                 + [len(column)],
    #             )
    #             # + 2 to ensure the column is slightly wider than the content
    #             worksheet.column_dimensions[
    #                 worksheet.cell(1, col_idx).column_letter
    #             ].width = (max_length + 2)

    #             # Return the buffer value
    #     return buffer.getvalue()

    def generate_docx(self) -> bytes:
        """
        Generate a docx file from a string or HTML.
        NOTE: you MUST use simple html (no classes, ids, nested tables).
        Examples are presented in common/utils_gt/file_generator/examples/html_to_docx.html file
        """
        if self._doc_data.text_type == "html":
            self._process_html()

            document = DocxDocument()
            style = document.styles["Normal"]
            font = style.font
            font.name = "Arial"

            with io.BytesIO() as buffer:
                new_parser = HtmlToDocx()
                new_parser.table_style = "TableGrid"
                new_parser.add_html_to_document(self.file_content, document)
                document.save(buffer)
                return buffer.getvalue()
        elif self._doc_data.text_type == "plain":
            document = DocxDocument()
            document.add_paragraph(self.file_content)
            with io.BytesIO() as buffer:
                document.save(buffer)
                return buffer.getvalue()
        else:
            raise NotImplementedError("Text type not supported")

    def generate_txt(self) -> bytes:
        return self.file_content.encode()

    def _add_font_to_pdf(self, pdf: FPDF) -> None:
        if self.font_name == "DejaVu":
            pdf.add_font(
                "DejaVu",
                "",
                "fonts/DejaVuSansCondensed.ttf",
            )
        pdf.set_font(self.font_name, size=self.font_size)

    def _process_html(self) -> None:
        """Adds breaklines to file_content for hmtldocx lib (lib bug)"""
        if self._doc_data.text_type == "html":
            self.file_content = "\n" + self.file_content.strip() + "\n"  # type: ignore[union-attr]
