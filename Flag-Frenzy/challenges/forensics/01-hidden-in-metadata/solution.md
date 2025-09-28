# Solution: Hidden in Metadata

## Flag
`flag{m3t4d4t4_f0r3ns1cs_m4st3r}`

## Solution Steps

### Method 1: Using exiftool
```bash
exiftool suspicious_photo.jpg
```

Look for unusual fields like:
- Comment
- User Comment  
- Description
- Keywords
- Subject

### Method 2: Using strings
```bash
strings suspicious_photo.jpg | grep flag
```

### Method 3: Using ImageMagick identify
```bash
identify -verbose suspicious_photo.jpg
```

### Method 4: Manual inspection
```bash
hexdump -C suspicious_photo.jpg | grep -i flag
```

## Expected Output

The flag should appear in one of the metadata fields, such as:
```
Comment: flag{m3t4d4t4_f0r3ns1cs_m4st3r}
```

## Tools Used

- **exiftool** - Read and write metadata in files
- **strings** - Extract printable strings from files
- **identify** - ImageMagick tool for image information
- **hexdump** - Display file content in hexadecimal

## Learning Points

- Image files contain extensive metadata (EXIF data)
- Metadata can be easily modified to hide information
- Always check metadata when analyzing image files
- Multiple tools provide different views of metadata
- Metadata is often overlooked in investigations