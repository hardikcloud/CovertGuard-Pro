"""Office document steganography using metadata and hidden XML parts."""

import struct
import zipfile
import os
import xml.etree.ElementTree as ET


class OfficeStego:
    """Steganography for DOCX/XLSX files using metadata injection."""

    HIDDEN_RELATIONSHIP = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hiddenData"
    HIDDEN_CONTENT_TYPE = "application/vnd.covertguard-hidden"

    def __init__(self, file_path: str):
        self.file_path = file_path

    def _data_to_hex(self, data: bytes) -> str:
        return data.hex()

    def _hex_to_data(self, hex_str: str) -> bytes:
        return bytes.fromhex(hex_str)

    def _get_capacity(self) -> int:
        with zipfile.ZipFile(self.file_path, "r") as z:
            total_size = sum(info.file_size for info in z.infolist())
        return total_size // 4

    def embed(self, data: bytes, output_path: str) -> None:
        capacity = self._get_capacity()
        if len(data) > capacity:
            raise ValueError(
                f"Data too large: {len(data)} bytes needed, {capacity} available"
            )

        header = struct.pack(">I", len(data))
        payload = header + data
        hex_data = self._data_to_hex(payload)

        hidden_xml = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<covertguard hidden="true">{hex_data}</covertguard>'

        with zipfile.ZipFile(self.file_path, "r") as zin:
            with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zout:
                for item in zin.infolist():
                    content = zin.read(item.filename)
                    zout.writestr(item, content)

                zout.writestr("xl/hidden/covertguard.xml", hidden_xml)

                content_types_path = "[Content_Types].xml"
                if content_types_path in zin.namelist():
                    ct_content = zin.read(content_types_path).decode("utf-8")
                    if "covertguard" not in ct_content:
                        ct_content = ct_content.replace(
                            "</Types>",
                            f'<Override PartName="/xl/hidden/covertguard.xml" ContentType="{self.HIDDEN_CONTENT_TYPE}"/></Types>',
                        )
                        zout.writestr(content_types_path, ct_content)

    def extract(self) -> bytes:
        with zipfile.ZipFile(self.file_path, "r") as z:
            hidden_path = None
            for name in z.namelist():
                if "covertguard" in name.lower():
                    hidden_path = name
                    break

            if hidden_path is None:
                raise ValueError("No hidden data found")

            content = z.read(hidden_path).decode("utf-8")

            start = content.find("<covertguard")
            end = content.find("</covertguard>")
            if start == -1 or end == -1:
                raise ValueError("Invalid hidden data format")

            hex_data = content[start:end].split(">", 1)[1]
            payload = self._hex_to_data(hex_data)

            data_length = struct.unpack(">I", payload[:4])[0]
            return payload[4 : 4 + data_length]


def hide_in_docx(docx_path: str, message: bytes, output_path: str) -> None:
    stego = OfficeStego(docx_path)
    stego.embed(message, output_path)


def extract_from_docx(docx_path: str) -> bytes:
    stego = OfficeStego(docx_path)
    return stego.extract()


def hide_in_xlsx(xlsx_path: str, message: bytes, output_path: str) -> None:
    stego = OfficeStego(xlsx_path)
    stego.embed(message, output_path)


def extract_from_xlsx(xlsx_path: str) -> bytes:
    stego = OfficeStego(xlsx_path)
    return stego.extract()
