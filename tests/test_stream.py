from fixparser import parse_stream, dumps

def test_stream_reassembly():
    # Build two valid Heartbeat messages (35=0) with all required headers
    fields1 = [
        (8, "FIX.4.2"),
        (35, "0"),
        (49, "A"),
        (56, "B"),
        (34, "1"),
        (52, "20250101-00:00:00.000"),
    ]
    fields2 = [
        (8, "FIX.4.2"),
        (35, "0"),
        (49, "A"),
        (56, "B"),
        (34, "2"),
        (52, "20250101-00:00:00.000"),
    ]

    a = dumps(fields1)  # bytes with correct 9 & 10
    b = dumps(fields2)
    blob = a + b

    buf = bytearray()
    msgs = []

    # simulate two arbitrary reads/splits in the middle of the stream
    half = len(blob) // 2
    buf.extend(blob[:half])
    msgs += parse_stream(buf)
    buf.extend(blob[half:])
    msgs += parse_stream(buf)

    assert len(msgs) == 2
    assert msgs[0].get(35) == "0"
    assert msgs[0].get(34) == "1"
    assert msgs[1].get(34) == "2"
