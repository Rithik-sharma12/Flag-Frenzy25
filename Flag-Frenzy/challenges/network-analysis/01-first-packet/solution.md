# Solution: First Packet

## Flag
`flag{f1rst_p4ck3t_4n4lys1s}`

## Solution Steps

### Method 1: Using strings command
```bash
strings first_packet.pcap | grep flag
```

### Method 2: Using Wireshark
1. Open `first_packet.pcap` in Wireshark
2. Look at the first few packets
3. Examine packet details, especially the Data/Payload section
4. Find the flag in readable text

### Method 3: Using tshark
```bash
# Search for packets containing "flag"
tshark -r first_packet.pcap -Y "data contains flag"

# Extract all data and search
tshark -r first_packet.pcap -T fields -e data | xxd -r -p | grep flag
```

### Method 4: Using tcpdump
```bash
tcpdump -r first_packet.pcap -A | grep flag
```

## Tools Used

- **strings** - Extract readable text from binary files
- **Wireshark** - GUI packet analyzer
- **tshark** - Command-line Wireshark
- **tcpdump** - Packet capture and analysis tool

## Learning Points

- Packet captures often contain readable text data
- Multiple tools can be used to analyze network traffic
- Always check packet payloads for hidden information
- Command-line tools can be faster for simple searches