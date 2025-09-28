# Solution: Basic Encoding

## Flag
`flag{3nc0d1ng_1s_4_b4s1c_sk1ll}`

## Solution Steps

1. The hint mentions a Roman emperor - this points to Caesar Cipher (ROT13)

2. Apply ROT13 decoding to: `SYNT{3QP0Q1AT_1F_4_O4F1P_FX1YY}`

3. ROT13 transformation:
   ```
   S -> F
   Y -> L  
   N -> A
   T -> G
   ```

4. Full decoding: `flag{3nc0d1ng_1s_4_b4s1c_sk1ll}`

## Tools Used

- Online ROT13 decoder
- Or command line: `echo "SYNT{3QP0Q1AT_1F_4_O4F1P_FX1YY}" | tr 'A-Za-z' 'N-ZA-Mn-za-m'`

## Learning Points

- ROT13 is a simple letter substitution cipher
- Each letter is replaced by the letter 13 positions after it in the alphabet
- ROT13 is its own inverse (applying it twice returns original text)