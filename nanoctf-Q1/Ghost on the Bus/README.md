# Ghost on the Bus

**Category:** Misc / IoT Forensics  
**Suggested difficulty:** Easy–Medium  
**Flag format:** `nanoCTF{...}`

## Player handout

A facilities team recovered a packet capture from a small MQTT-based building sensor network after an unexplained maintenance event.

The device inventory is included for context. Inspect the MQTT traffic and determine what the sensor hub transmitted through its maintenance channel.

**Files:** `device_traffic.pcap`, `device_inventory.txt`

No credentials, brute force, or external services are required. The flag is present in the captured traffic, but its fragments must be interpreted correctly.

## Build the downloadable capture

The GitHub Actions workflow **Build challenge artifact** generates the PCAP and publishes it as an Actions artifact named `ghost-on-the-bus`.

1. Open the private repository's **Actions** tab.
2. Run **Build challenge artifact** (or use the latest successful workflow run).
3. Download the `ghost-on-the-bus` artifact and extract the two player files.

The capture is generated deterministically using only the Python standard library.
