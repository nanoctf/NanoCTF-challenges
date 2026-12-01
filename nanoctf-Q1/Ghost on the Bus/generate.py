#!/usr/bin/env python3
"""Generate a deterministic Ethernet PCAP containing a small MQTT conversation."""
from __future__ import annotations

import json
import os
import struct
import time
import zipfile
from pathlib import Path

OUT = Path("dist")
OUT.mkdir(exist_ok=True)

CLIENT_MAC = bytes.fromhex("020000001042")
BROKER_MAC = bytes.fromhex("020000001010")
CLIENT_IP = "192.168.10.42"
BROKER_IP = "192.168.10.10"
CLIENT_PORT = 49152
BROKER_PORT = 1883

def checksum(data: bytes) -> int:
    if len(data) & 1:
        data += b"\0"
    words = struct.unpack("!%dH" % (len(data) // 2), data)
    total = sum(words)
    while total >> 16:
        total = (total & 0xffff) + (total >> 16)
    return (~total) & 0xffff

def mqtt_remaining(n: int) -> bytes:
    out = bytearray()
    while True:
        digit = n % 128
        n //= 128
        if n:
            digit |= 0x80
        out.append(digit)
        if not n:
            return bytes(out)

def mqtt_string(value: str) -> bytes:
    raw = value.encode()
    return struct.pack("!H", len(raw)) + raw

def mqtt_connect(client_id: str) -> bytes:
    body = mqtt_string("MQTT") + bytes([4, 2]) + struct.pack("!H", 30) + mqtt_string(client_id)
    return bytes([0x10]) + mqtt_remaining(len(body)) + body

def mqtt_publish(topic: str, payload: bytes) -> bytes:
    body = mqtt_string(topic) + payload
    return bytes([0x30]) + mqtt_remaining(len(body)) + body

def ipv4_tcp(src_ip: str, dst_ip: str, src_port: int, dst_port: int,
             seq: int, ack: int, flags: int, payload: bytes) -> bytes:
    src = bytes(map(int, src_ip.split(".")))
    dst = bytes(map(int, dst_ip.split(".")))
    tcp_offset = 5
    tcp0 = struct.pack("!HHLLBBHHH", src_port, dst_port, seq, ack,
                       tcp_offset << 4, flags, 65535, 0, 0)
    pseudo = src + dst + b"\0" + bytes([6]) + struct.pack("!H", len(tcp0) + len(payload))
    tcp_sum = checksum(pseudo + tcp0 + payload)
    tcp = struct.pack("!HHLLBBHHH", src_port, dst_port, seq, ack,
                      tcp_offset << 4, flags, 65535, tcp_sum, 0) + payload
    total_len = 20 + len(tcp)
    ip0 = struct.pack("!BBHHHBBH4s4s", 0x45, 0, total_len, 0x4242, 0x4000,
                      64, 6, 0, src, dst)
    ip_sum = checksum(ip0)
    ip = struct.pack("!BBHHHBBH4s4s", 0x45, 0, total_len, 0x4242, 0x4000,
                     64, 6, ip_sum, src, dst)
    return ip + tcp

packets = []
clock = 1_700_000_000

def emit(src_mac: bytes, dst_mac: bytes, src_ip: str, dst_ip: str,
         src_port: int, dst_port: int, seq: int, ack: int, flags: int,
         payload: bytes = b"") -> None:
    global clock
    frame = dst_mac + src_mac + b"\x08\x00" + ipv4_tcp(
        src_ip, dst_ip, src_port, dst_port, seq, ack, flags, payload
    )
    packets.append((clock, frame))
    clock += 250_000

cseq, sseq = 1000, 7000
# TCP handshake
emit(CLIENT_MAC, BROKER_MAC, CLIENT_IP, BROKER_IP, CLIENT_PORT, BROKER_PORT, cseq, 0, 0x02)
cseq += 1
emit(BROKER_MAC, CLIENT_MAC, BROKER_IP, CLIENT_IP, BROKER_PORT, CLIENT_PORT, sseq, cseq, 0x12)
sseq += 1
emit(CLIENT_MAC, BROKER_MAC, CLIENT_IP, BROKER_IP, CLIENT_PORT, BROKER_PORT, cseq, sseq, 0x10)

# MQTT CONNECT / CONNACK
connect = mqtt_connect("sensor-hub-07")
emit(CLIENT_MAC, BROKER_MAC, CLIENT_IP, BROKER_IP, CLIENT_PORT, BROKER_PORT,
     cseq, sseq, 0x18, connect)
cseq += len(connect)
connack = b"\x20\x02\x00\x00"
emit(BROKER_MAC, CLIENT_MAC, BROKER_IP, CLIENT_IP, BROKER_PORT, CLIENT_PORT,
     sseq, cseq, 0x18, connack)
sseq += len(connack)

def publish(topic: str, obj: dict) -> None:
    global cseq
    packet = mqtt_publish(topic, json.dumps(obj, separators=(",", ":")).encode())
    emit(CLIENT_MAC, BROKER_MAC, CLIENT_IP, BROKER_IP, CLIENT_PORT, BROKER_PORT,
         cseq, sseq, 0x18, packet)
    cseq += len(packet)

publish("building/floor2/temperature", {"value": 23.4, "unit": "C"})
publish("building/floor2/humidity", {"value": 48, "unit": "%"})
publish("building/floor2/status", {"online": True, "battery": 91})

# Deliberately transmitted out of order. The seq field is the reconstruction order.
flag = b"nanoCTF{ghost_on_the_bus}"
pieces = [flag[:9], flag[9:18], flag[18:]]
for seq_no in (3, 1, 2):
    publish("building/floor2/maintenance/chunk", {
        "seq": seq_no,
        "data": pieces[seq_no - 1].hex()
    })

# Graceful MQTT DISCONNECT and TCP close
disconnect = b"\xe0\x00"
emit(CLIENT_MAC, BROKER_MAC, CLIENT_IP, BROKER_IP, CLIENT_PORT, BROKER_PORT,
     cseq, sseq, 0x18, disconnect)
cseq += len(disconnect)
emit(CLIENT_MAC, BROKER_MAC, CLIENT_IP, CLIENT_IP, CLIENT_PORT, BROKER_PORT,
     cseq, sseq, 0x11)

pcap_path = OUT / "device_traffic.pcap"
with pcap_path.open("wb") as f:
    # Classic PCAP, little-endian, Ethernet link type.
    f.write(struct.pack("<IHHIIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1))
    for timestamp_us, frame in packets:
        sec, usec = divmod(timestamp_us, 1_000_000)
        f.write(struct.pack("<IIII", sec, usec, len(frame), len(frame)))
        f.write(frame)

inventory = Path("device_inventory.txt").read_bytes()
(OUT / "device_inventory.txt").write_bytes(inventory)
print(f"Wrote {pcap_path} ({len(packets)} frames, {pcap_path.stat().st_size} bytes)")
