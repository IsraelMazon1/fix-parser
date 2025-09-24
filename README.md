# FIX Parser

A Python parser for the **Financial Information eXchange (FIX)** protocol.

## Features
- Parse SOH-delimited FIX messages into structured fields
- Validate required headers, `BodyLength (9)`, and `CheckSum (10)` per FIX spec
- Reassemble fragmented TCP streams with `parse_stream`
- Generate valid messages with `dumps(fields)`
- Command-line tool: `fixcli`

## Install (dev)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
```

## Usage
Parse a file:
```powershell
type samples\valid_heartbeat.fix | fixcli
```

Example output:
```json
{"8":"FIX.4.2","9":"50","35":"0","49":"BUY","56":"SELL","34":"2","52":"20250101-00:00:00.000","10":"203"}
```

## Library Example
```python
from fixparser import loads

msg = loads("8=FIX.4.2|9=50|35=0|49=BUY|56=SELL|34=2|52=20250101-00:00:00.000|10=203|")
print(msg.to_dict())
```

## Requirements
- Python 3.10+
- `pytest` for testing

## License
MIT