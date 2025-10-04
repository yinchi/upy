from binascii import b2a_base64 as b2a
from umqtt.robust import MQTTClient

from collections import OrderedDict
import hmac
import json
import random
import signal
import sys
import time

print("\n")  # Separate from mip-generated output
print("==== HMAC SHA-256 SIGN/VERIFY DEMO ====\n")

KEY = b"example-hmac-message-signing-key"  # Shared secret key
SERVER = "mosquitto"  # MQTT broker address
TOPIC = b"test/hmac"  # MQTT topic
INTERVAL = 5  # Seconds between messages

y = 0.5
LO = 0.0
HI = 1.0
SCALE = 0.1


c = MQTTClient(
    client_id=b"upy_test",
    server=SERVER,
    keepalive=5*INTERVAL,
    port=1883,
    ssl=None
)
c.connect()

connected = True

def disconnect_handler(sig):
    global connected
    if connected:
        print(f"\nReceived signal: {sig}, disconnecting...")
        c.disconnect()
        connected = False
    print("Disconnected")
    sys.exit(0)

# Micropython's json module does not support sort_keys, so we use OrderedDict to
# ensure key order, see https://github.com/orgs/micropython/discussions/13235
JSON_OPTS = {"separators": (",", ":")}

signal.signal(signal.SIGINT, disconnect_handler)
signal.signal(signal.SIGTERM, disconnect_handler)

# Create payload as JSON-encoded string
try:
    while True:
        ts = int(time.time_ns())
        ts, ts_ns = divmod(ts, 1_000_000_000)

        # Update y with random walk
        y += random.uniform(-SCALE, SCALE)
        y = max(LO, min(HI, y))

        payload = {"ts": ts, "ts_ns": ts_ns, "rand_val": y}
        payload = OrderedDict(sorted(payload.items()))
        payload_bytes = json.dumps(payload, **JSON_OPTS).encode()
        payload_str = payload_bytes.decode()

        # Sign payload and create packet
        dig = hmac.new(KEY, msg=payload_bytes, digestmod="sha256").digest()
        dig_str = b2a(dig, newline=False).decode()
        packet = {"digest": dig_str, "payload": payload}
        packet = json.dumps(packet, **JSON_OPTS).encode()
        print(packet.decode())  # Canonical JSON

        c.publish(TOPIC, packet)
        time.sleep(INTERVAL)
finally:
    if connected:
        print("\nDisconnecting (finally block)...")
        c.disconnect()
        connected = False
        print("Disconnected")
