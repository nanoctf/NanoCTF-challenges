#!/usr/bin/env python3
"""Extract the maintenance chunks from the generated Ethernet PCAP."""
import json
import struct
import sys

PCAP = sys.argv[1] if len(sys.argv) > 1 else "dist/device_traffic.pcap"
TOPIC = "building/floor2/maintenance/chunk"

def decode_remaining(data, pos):
    multiplier = 1
    value = 0
    while True:
        digit = data[pos]
        pos += 1
        value += (digit & 0x7f) * multiplier
        if not digit & 0x80:
            return value, pos
        multiplier *= 128

def extract_publish(payload):
    if not payload or payload[0] >> 4 != 3:
        return None
    remaining, pos = decode_remaining(payload, 1)
    end = pos + remaining
    topic_len = struct.unpack_from("!H", payload, pos)[0]
    pos += 2
    topic = payload[pos:pos + topic_len].decode()
    pos += topic_len
    if topic != TOPIC:
        return None
    return json.loads(payload[pos:end].decode())

chunks = {}
with open(PCAP, "rb") as f:
    header = f.read(24)
    if len(header) != 24:
        raise SystemExit("Not a valid PCAP")
    while True:
        record = f.read(16)
        if not record:
            break
        if len(record) != 16:
            raise SystemExit("Truncated PCAP record header")
        _, _, incl_len, _ = struct.unpack("<IIII", record)
        frame = f.read(incl_len)
        if len(frame) != incl_len or len(frame) < 14 + 20 + 20:
            continue
        if frame[12:14] != b"\x08\x00":
            continue
        ip = frame[14:]
        if ip[9] != 6:
            continue
        ihl = (ip[0] & 0x0f) * 4
        tcp = ip[ihl:]
        src_port, dst_port = struct.unpack_from("!HH", tcp)
        if src_port != 49152 or dst_port != 1883:
            continue
        tcp_hlen = (tcp[12] >> 4) * 4
        mqtt = tcp[tcp_hlen:]
        item = extract_publish(mqtt)
        if item and isinstance(item.get("seq"), int):
            chunks[item["seq"]] = bytes.fromhex(item["data"])

if not chunks:
    raise SystemExit("No maintenance chunks found")
assembled = b"".join(chunks[i] for i in sorted(chunks))
print(assembled.decode())
