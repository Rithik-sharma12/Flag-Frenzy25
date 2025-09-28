# Solution: Welcome to CTF

## Flag
`flag{w3lc0m3_t0_cTF_chall3ng3}`

## Solution Steps

1. Notice the base64 encoded string at the bottom: `ZmxhZ3t3M2xjMG0zX3QwX2NURl9jaGFsbDNuZzN9`

2. Decode the base64 string:
   ```bash
   echo "ZmxhZ3t3M2xjMG0zX3QwX2NURl9jaGFsbDNuZzN9" | base64 -d
   ```

3. Result: `flag{w3lc0m3_t0_cTF_chall3ng3}`

## Learning Points

- Always examine challenge descriptions thoroughly
- Base64 is a common encoding method in CTFs
- Flags can be hidden in plain sight