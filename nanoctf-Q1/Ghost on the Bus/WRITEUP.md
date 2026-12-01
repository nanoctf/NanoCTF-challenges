# Ghost on the Bus — Organizer Write-up

1. Open `device_traffic.pcap` in Wireshark.
2. Filter with `mqtt` (or `tcp.port == 1883`) and inspect the MQTT PUBLISH packets.
3. Identify the unusual topic `building/floor2/maintenance/chunk`.
4. Read the JSON payloads. Each has a `seq` field and a hex-encoded `data` field.
5. The packets arrive in the order 3, 1, 2. Sort by `seq`, concatenate the decoded bytes, and obtain:

`nanoCTF{ghost_on_the_bus}`

A standard-library reference solver is provided as `solve.py`.
