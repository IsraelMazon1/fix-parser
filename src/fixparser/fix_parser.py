from __future__ import annotations
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional

SOH = b"\x01"

def _norm_delim(raw: bytes) -> bytes:
    return raw.replace(b'|', SOH)

@dataclass
class FixMessage:
    fields: List[Tuple[int, str]]  # ordered (tag, value)
    raw: bytes                     # cannonical SOH-delimited bytes

    def to_dict(self) -> Dict[str, str]:
        return {str(k): v for k, v in self.fields}
    
    def get(self, tag: int) -> Optional[str]:
        for k, v in self.fields:
            if k == tag: return v
        return None


class FixParseError(Exception):...
class FixValidationError(Exception):...

def parse_fix_bytes(raw: bytes, validate: bool = True) -> FixMessage:
    raw = _norm_delim(raw)
    if b"10=" not in raw or not raw.endswith(SOH):
        raise FixParseError("Message must contain trailer 10= and end with SOH")

    parts = [p for p in raw.split(SOH) if p]
    fields: List[Tuple[int, str]] = []
    for p in parts:
        if b'=' not in p:
            raise FixParseError(f"Field missing '=': {p!r}")
        tag_b, val_b = p.split(b'=', 1)
        try:
            tag = int(tag_b)
        except ValueError:
            raise FixParseError(f"Non-numeric tag: {tag_b!r}")
        fields.append((tag, val_b.decode("ascii", errors="strict")))

    msg = FixMessage(fields=fields, raw=raw)
    if validate:
        _validate_required(msg)
        _validate_bodylength(msg.raw)
        _validate_checksum(msg.raw)
    return msg

def _validate_required(msg: FixMessage) -> None:
    required = {8, 9, 35, 49, 56, 34, 52, 10}
    have = {t for t, _ in msg.fields}
    missing = sorted(required - have)
    if missing:
        raise FixValidationError(f"Missing required tags: {missing}")

def _validate_bodylength(raw: bytes) -> None:
    if not raw.startswith(b"8="):
        raise FixValidationError("BeginString (8) must be first")
    SOH = b"\x01"
    first_soh = raw.find(SOH)
    if first_soh == -1:
        raise FixValidationError("Malformed header; no SOH after 8=")
    if raw[first_soh+1:first_soh+3] != b"9=":
        raise FixValidationError("BodyLength (9) must be second field")
    nine_start = first_soh + 1
    nine_end = raw.find(SOH, nine_start)
    if nine_end == -1:
        raise FixValidationError("Unterminated BodyLength field")

    body_start = nine_end + 1
    ten_pos = raw.rfind(b"\x0110=")
    if ten_pos == -1:
        raise FixValidationError("Missing trailer 10=")

    body_end_inclusive_soh = ten_pos
    try:
        reported_len = int(raw[nine_start+2:nine_end])
    except ValueError:
        raise FixValidationError("Non-integer BodyLength")

    actual_len = body_end_inclusive_soh - body_start + 1
    if reported_len != actual_len:
        raise FixValidationError(f"BodyLength mismatch: reported={reported_len} actual={actual_len}")

def _validate_checksum(raw: bytes) -> None:
    ten_pos = raw.rfind(b"\x0110=")
    if ten_pos == -1:
        raise FixValidationError("Missing trailer 10=")
    payload = raw[:ten_pos+1]  # include SOH before 10=
    csum = sum(payload) % 256
    expected = f"{csum:03d}".encode("ascii")

    val_start = ten_pos + 4  # SOH + '10='
    val_end = raw.find(SOH, val_start)
    if val_end == -1:
        raise FixValidationError("Unterminated 10= field")
    provided = raw[val_start:val_end]
    if provided != expected:
        raise FixValidationError(f"CheckSum mismatch: provided={provided!r} expected={expected!r}")

def loads(s: str) -> FixMessage:
    return parse_fix_bytes(s.encode("ascii", errors="strict"))

def dumps(fields: List[Tuple[int, str]]) -> bytes:
    if not fields or fields[0][0] != 8:
        raise ValueError("First field must be (8, BeginString)")
    chunks = [f"{fields[0][0]}={fields[0][1]}".encode(), SOH, b"9=000", SOH]
    for tag, val in fields[1:]:
        if tag in (9, 10): continue
        chunks += [f"{tag}={val}".encode(), SOH]
    pre = b"".join(chunks)
    first_soh = pre.find(SOH)
    nine_start = first_soh + 1
    nine_end = pre.find(SOH, nine_start)
    body_start = nine_end + 1
    body_end_inclusive_soh = len(pre) - 1
    body_len = body_end_inclusive_soh - body_start + 1
    pre = pre.replace(b"9=000", f"9={body_len}".encode(), 1)
    csum = sum(pre) % 256
    return pre + f"10={csum:03d}".encode() + SOH


