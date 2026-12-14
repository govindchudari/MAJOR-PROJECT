from typing import List, Dict, Any

class SlackSpaceScanner:
    """Scans unallocated gap regions (slack space) inside SQLite database pages."""

    def scan_page_slack_space(self, page_bytes: bytes, page_size: int = 4096) -> List[Dict[str, Any]]:
        slack_fragments = []
        if len(page_bytes) < 8:
            return slack_fragments

        page_type = page_bytes[0]
        # Leaf B-tree page types in SQLite: 0x0D (Table Leaf), 0x0A (Index Leaf)
        if page_type in (0x0D, 0x0A):
            num_cells = (page_bytes[3] << 8) | page_bytes[4]
            content_start = (page_bytes[5] << 8) | page_bytes[6]
            if content_start == 0:
                content_start = 65536

            cell_pointer_end = 8 + (num_cells * 2)

            if content_start > cell_pointer_end and content_start <= len(page_bytes):
                # Unallocated gap between cell pointers and cell content start is slack space
                slack_bytes = page_bytes[cell_pointer_end:content_start]
                if len(slack_bytes) > 16:  # Only evaluate non-trivial slack regions
                    slack_fragments.append({
                        "slack_start": cell_pointer_end,
                        "slack_end": content_start,
                        "length": len(slack_bytes),
                        "raw_bytes": slack_bytes
                    })

        return slack_fragments
