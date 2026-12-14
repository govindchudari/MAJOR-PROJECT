from typing import List, Dict, Any

class FileCarver:
    """Header/Footer-based file carver for extracting deleted files from unallocated disk space."""

    FILE_SIGNATURES = {
        "JPEG": {"header": b"\xFF\xD8\xFF", "footer": b"\xFF\xD9"},
        "PNG": {"header": b"\x89PNG\x0D\x0A\x1A\x0A", "footer": b"\x49END\xAE\x42\x60\x82"},
        "PDF": {"header": b"%PDF-", "footer": b"%%EOF"},
        "SQLite": {"header": b"SQLite format 3\x00", "footer": None}
    }

    def carve_buffer(self, raw_data: bytes) -> List[Dict[str, Any]]:
        results = []
        for file_type, sigs in self.FILE_SIGNATURES.items():
            header = sigs["header"]
            footer = sigs["footer"]
            offset = 0

            while True:
                start_idx = raw_data.find(header, offset)
                if start_idx == -1:
                    break

                end_idx = -1
                if footer:
                    end_idx = raw_data.find(footer, start_idx + len(header))
                    if end_idx != -1:
                        end_idx += len(footer)
                else:
                    # Fixed length chunk estimate for SQLite header match
                    end_idx = min(start_idx + 4096, len(raw_data))

                if end_idx != -1 and end_idx > start_idx:
                    carved_bytes = raw_data[start_idx:end_idx]
                    results.append({
                        "file_type": file_type,
                        "start_offset": start_idx,
                        "length_bytes": len(carved_bytes),
                        "carved_bytes": carved_bytes,
                        "confidence": 0.95 if footer else 0.80
                    })
                    offset = end_idx
                else:
                    offset = start_idx + len(header)

        return results
