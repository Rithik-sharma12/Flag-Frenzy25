# Hidden in Metadata

**Category:** Forensics  
**Difficulty:** Easy  
**Points:** 50  

## Description

A suspicious image file was found on a compromised system. The image appears normal, but intelligence suggests that secret information has been hidden within its metadata.

Your task is to analyze the image metadata and extract the hidden flag.

## Files

- `suspicious_photo.jpg` - Image file with hidden metadata

## Instructions

1. Download the provided image file
2. Examine the file's metadata using appropriate tools
3. Look for any unusual or suspicious metadata fields
4. Extract the hidden flag

## Flag Format

`flag{your_answer_here}`

## Tools Needed

- exiftool
- identify (ImageMagick)
- file command
- strings

## Hints

1. Metadata can contain more than just camera information
2. Look for custom fields or comments
3. The flag might be in an unexpected metadata field