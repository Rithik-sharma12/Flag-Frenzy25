# String Analysis

**Category:** Reverse Engineering  
**Difficulty:** Easy  
**Points:** 50  

## Description

You've obtained a binary executable from a suspicious source. Initial analysis suggests that the flag might be embedded as a string within the binary.

Your task is to analyze the binary and extract the hidden flag without executing the potentially malicious code.

## Files

- `suspicious_binary` - The binary file to analyze
- `source.c` - Source code for educational reference (normally not available)

## Instructions

1. Download the provided binary file
2. Use string analysis tools to examine the binary
3. Look for flag patterns or encoded strings
4. Extract and decode the flag if necessary

## Flag Format

`flag{your_answer_here}`

## Tools Needed

- strings
- hexdump
- objdump
- Ghidra (optional)
- radare2 (optional)

## Hints

1. The flag might be stored as a plain string
2. Look for base64 encoded content
3. Sometimes strings are obfuscated or split