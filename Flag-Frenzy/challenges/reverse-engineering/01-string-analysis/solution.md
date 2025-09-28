# Solution: String Analysis

## Flag
`flag{str1ng_4n4lys1s_3xp3rt}`

## Solution Steps

### Method 1: Using strings command
```bash
strings suspicious_binary
```

This will output all printable strings in the binary, including:
```
Welcome to the secret program!
Nothing to see here, move along...
flag{str1ng_4n4lys1s_3xp3rt}
ZmxhZ3tzdHIxbmdfNG40bHlzMXNfM3hwM3J0fQ==
```

### Method 2: Using grep with strings
```bash
strings suspicious_binary | grep flag
```

### Method 3: Using hexdump
```bash
hexdump -C suspicious_binary | grep -i flag
```

### Method 4: Using radare2
```bash
r2 suspicious_binary
[0x00000000]> iz    # List strings
[0x00000000]> q     # Quit
```

### Method 5: Using objdump
```bash
objdump -s suspicious_binary | grep flag
```

## Additional Findings

The binary also contains:
- Base64 encoded flag: `ZmxhZ3tzdHIxbmdfNG40bHlzMXNfM3hwM3J0fQ==`
- Decodes to the same flag: `flag{str1ng_4n4lys1s_3xp3rt}`

## Tools Used

- **strings** - Extract printable strings from binary files
- **grep** - Search for patterns in text
- **hexdump** - Display file contents in hexadecimal
- **radare2** - Reverse engineering framework
- **objdump** - Display information from object files

## Learning Points

- Most binaries contain readable strings
- The `strings` command is the first tool to use in binary analysis
- Flags in easy challenges are often stored as plain text
- Always check for multiple representations (plain text, base64, etc.)
- Combine tools for more effective analysis
- Never run unknown binaries - analyze them statically first