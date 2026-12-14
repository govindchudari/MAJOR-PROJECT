import struct
from typing import List, Dict, Any

class SQLiteRecoveryEngine:
    """Parses SQLite database files, freelist pages, and Write-Ahead Logs (WAL)."""

    def parse_freelist_pages(self, db_bytes: bytes) -> List[Dict[str, Any]]:
        """Parses freelist trunk and leaf pages from SQLite header."""
        recovered_fragments = []
        if len(db_bytes) < 100 or not db_bytes.startswith(b"SQLite format 3\x00"):
            return recovered_fragments

        page_size = struct.unpack(">H", db_bytes[16:18])[0]
        if page_size == 1:
            page_size = 65536

        freelist_trunk = struct.unpack(">I", db_bytes[32:36])[0]
        total_freelist_pages = struct.unpack(">I", db_bytes[36:40])[0]

        if total_freelist_pages > 0 and freelist_trunk > 0:
            trunk_offset = (freelist_trunk - 1) * page_size
            if trunk_offset + page_size <= len(db_bytes):
                page_data = db_bytes[trunk_offset:trunk_offset + page_size]
                recovered_fragments.append({
                    "source": "FREELIST",
                    "page_number": freelist_trunk,
                    "raw_bytes": page_data,
                    "offset": trunk_offset
                })

        return recovered_fragments

    def parse_wal_file(self, wal_bytes: bytes) -> List[Dict[str, Any]]:
        """Parses Write-Ahead Log frames for committed but non-checkpointed transactions."""
        recovered_fragments = []
        if len(wal_bytes) < 32 or not (wal_bytes.startswith(b"\x37\x7f\x06\x82") or wal_bytes.startswith(b"\x37\x7f\x06\x83")):
            return recovered_fragments

        page_size = struct.unpack(">I", wal_bytes[8:12])[0]
        offset = 32
        frame_idx = 0

        while offset + 24 + page_size <= len(wal_bytes):
            header = wal_bytes[offset:offset+24]
            page_num = struct.unpack(">I", header[0:4])[0]
            frame_payload = wal_bytes[offset+24 : offset+24+page_size]

            recovered_fragments.append({
                "source": "WAL",
                "frame_index": frame_idx,
                "page_number": page_num,
                "raw_bytes": frame_payload,
                "offset": offset + 24
            })

            offset += (24 + page_size)
            frame_idx += 1

        return recovered_fragments
