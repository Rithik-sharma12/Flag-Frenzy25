# First Packet

**Category:** Network Traffic Analysis  
**Difficulty:** Easy  
**Points:** 50  

## Description

You've been given a network capture file from a suspicious communication. Your job is to analyze the first few packets and find the hidden flag.

The flag is contained within the packet data of one of the first few packets in the capture.

## Files

- `first_packet.pcap` - Network capture file to analyze

## Instructions

1. Open the packet capture file in Wireshark or use command-line tools
2. Examine the first few packets in the capture  
3. Look for any readable text or suspicious data
4. Find and extract the flag

## Flag Format

`flag{your_answer_here}`

## Tools Needed

- Wireshark (GUI)
- tshark (command-line)
- tcpdump
- strings

## Hints

1. The flag is in plain text within packet data
2. Look at the payload/data section of packets
3. Try using strings command on the capture file