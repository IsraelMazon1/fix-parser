from fixparser import loads

# A sample FIX message (| instead of SOH for readability)
sample = "8=FIX.4.2|9=50|35=0|49=BUY|56=SELL|34=2|52=20250101-00:00:00.000|10=203|"

msg = loads(sample)
print("Parsed fields:")
print(msg.to_dict())

print("\nSpecific field access:")
print("MsgType (35):", msg.get(35))
print("SenderCompID (49):", msg.get(49))
print("TargetCompID (56):", msg.get(56))
