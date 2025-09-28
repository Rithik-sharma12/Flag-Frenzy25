# Solution: File Inspector

## Flag
`flag{f1l3_1nsp3ct10n_m4st3r}`

## Solution Steps

1. **Check file type:**
   ```bash
   file mysterious_image.jpg
   ```
   Output: `mysterious_image.jpg: ASCII text`

2. **Extract readable strings:**
   ```bash
   strings mysterious_image.jpg
   ```
   This reveals the flag: `flag{f1l3_1nsp3ct10n_m4st3r}`

3. **Alternative methods:**
   ```bash
   # View file contents directly
   cat mysterious_image.jpg
   
   # Examine hex dump
   hexdump -C mysterious_image.jpg
   ```

## Tools Used

- `file` - Determine file type
- `strings` - Extract printable strings
- `hexdump` - View file in hexadecimal
- `cat` - Display file contents

## Learning Points

- Don't trust file extensions - always verify file types
- The `file` command uses magic numbers to identify file types
- `strings` is invaluable for finding readable text in binary files
- Always examine files thoroughly when they seem suspicious