from __future__ import annotations
from typing import List
from .fix_parser import parse_fix_bytes

SOH = b"\x01"

def parse_stream(buffer: bytearray) -> List:
    out = []
    view = memoryview(buffer)
    start = 0
    while True:
        ten_pos_rel = view[start:].tobytes().find(b"\x0110=")
        if ten_pos_rel == -1:
            break
        ten_pos = start + ten_pos_rel

        end_soh_rel = view[ten_pos + 4:].tobytes().find(SOH)
        if end_soh_rel == -1:
            break

        end_idx = ten_pos + 4 + end_soh_rel + 1
        raw_msg = bytes(view[start:end_idx])
        out.append(parse_fix_bytes(raw_msg, validate=True))
        start = end_idx

    # 👇 Release the memoryview before resizing the bytearray
    if start:
        try:
            view.release()      # Python 3.11+
        except AttributeError:
            pass                 # fallback if release() isn't available
        del buffer[:start]

    return out
