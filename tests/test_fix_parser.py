import pytest
from fixparser import loads, dumps, FixValidationError

def test_heartbeat_ok():
    hb = "8=FIX.4.2|9=50|35=0|49=BUY|56=SELL|34=2|52=20250101-00:00:00.000|10=203|"
    msg = loads(hb)
    assert msg.get(35) == "0"
    assert msg.get(49) == "BUY"

def test_roundtrip_new_order_single():
    fields = [
        (8,"FIX.4.2"), (35,"D"), (49,"BUYFIRM"), (56,"EXCHANGE"),
        (34,"2"), (52,"20250115-19:41:57.316"),
        (11,"ORD-13346"), (21,"1"), (55,"IBM"), (54,"1"),
        (38,"100"), (40,"2"), (44,"127.50"), (59,"0"),
    ]
    wire = dumps(fields)
    msg = loads(wire.decode("ascii"))
    assert msg.get(35) == "D"
    assert msg.get(55) == "IBM"

def test_checksum_detects_change():
    bad = "8=FIX.4.2|9=50|35=0|49=BUY|56=SELL|34=2|52=20250101-00:00:00.001|10=203|"
    with pytest.raises(FixValidationError):
        loads(bad)
