# 🏁 Flag Frenzy - CTFd Challenge Import

This file contains all challenges ready to be imported into CTFd.

## Import Instructions

1. **Login to CTFd Admin Panel**
2. **Go to Admin → Import**
3. **Upload the challenge files**
4. **Configure point values and categories**

---

## 🔧 GENERAL SKILLS CHALLENGES

### Challenge 1: Welcome to CTF
- **Category:** General Skills
- **Points:** 50
- **Type:** Standard
- **Flag:** `FRE{w3lc0m3_t0_cTF_chall3ng3}`
- **Description:** Welcome to Flag Frenzy CTF! The flag is hidden in this very description. Sometimes the most obvious place is where secrets hide. Look carefully at what you're reading right now.
- **Hint:** The flag might be encoded or hidden in a creative way within this text. Try different approaches to reveal it. Hidden message: ZmxhZ3t3M2xjMG0zX3QwX2NURl9jaGFsbDNuZzN9

### Challenge 2: Basic Encoding
- **Category:** General Skills
- **Points:** 75
- **Type:** Standard
- **Flag:** `FRE{3nc0d1ng_1s_4_b4s1c_sk1ll}`
- **Description:** You've intercepted an encoded message: SYNT{3QP0Q1AT_1F_4_O4F1P_FX1YY}
- **Hint:** This is one of the most famous substitution ciphers in history. It's named after a Roman emperor.

### Challenge 3: File Inspector
- **Category:** General Skills
- **Points:** 100
- **Type:** Standard
- **Flag:** `CTF{f1l3_1nsp3ct10n_m4st3r}`
- **Description:** You've been given a suspicious file that claims to be an image, but something seems off about it.
- **Files:** mysterious_image.jpg
- **Hint:** File extensions can be deceiving. Try examining the file headers and metadata.

---

## 🌐 NETWORK ANALYSIS CHALLENGES

### Challenge 4: First Packet
- **Category:** Network Analysis
- **Points:** 50
- **Type:** Standard
- **Flag:** `FRE{f1rst_p4ck3t_4n4lys1s}`
- **Description:** You've been given a network capture file from a suspicious communication. The flag is contained within the packet data.
- **Files:** first_packet.pcap
- **Hint:** The flag is in plain text within packet data. Try using strings command on the capture file.

### Challenge 5: HTTP Hunt
- **Category:** Network Analysis
- **Points:** 75
- **Type:** Standard
- **Flag:** `CTF{http_tr4ff1c_4n4lyst}`
- **Description:** Analyze the HTTP traffic in this capture file to find the hidden flag.
- **Files:** http_traffic.pcap
- **Hint:** Look at HTTP POST requests and responses.

---

## 🔍 FORENSICS CHALLENGES

### Challenge 6: Hidden in Metadata
- **Category:** Forensics
- **Points:** 50
- **Type:** Standard
- **Flag:** `CTF{m3t4d4t4_f0r3ns1cs_m4st3r}`
- **Description:** A suspicious image file was found with secret information hidden in its metadata.
- **Files:** suspicious_photo.jpg
- **Hint:** Metadata can contain more than just camera information. Look for custom fields or comments.

### Challenge 7: Steganography Basics
- **Category:** Forensics
- **Points:** 75
- **Type:** Standard
- **Flag:** `CTF{st3g4n0gr4phy_3xp3rt}`
- **Description:** There's more to this image than meets the eye. A secret message is hidden within.
- **Files:** hidden_message.png
- **Hint:** Sometimes images contain hidden data that can be extracted with the right tools.

---

## 🕸️ WEB EXPLOITATION CHALLENGES

### Challenge 8: Inspect the Source
- **Category:** Web Exploitation
- **Points:** 50
- **Type:** Standard
- **Flag:** `CTF{1nsp3ct_3l3m3nt_m4st3r}`
- **Description:** A suspicious website claims to have no secrets. Examine it carefully to find the hidden flag.
- **Files:** index.html
- **Hint:** Not everything visible on a webpage is shown to users. HTML comments can contain interesting information.

### Challenge 9: Cookie Monster
- **Category:** Web Exploitation
- **Points:** 75
- **Type:** Standard
- **Flag:** `CTF{c00k13_m0nst3r_4tt4ck}`
- **Description:** This website uses cookies for authentication. Can you manipulate them to gain access?
- **Hint:** Check what information is stored in cookies and try modifying them.

### Challenge 10: Simple SQL Injection
- **Category:** Web Exploitation
- **Points:** 100
- **Type:** Standard
- **Flag:** `CTF{sql_1nj3ct10n_b4s1cs}`
- **Description:** This login form looks vulnerable to SQL injection. Can you bypass it?
- **Hint:** Try common SQL injection payloads in the login form.

---

## ⚙️ REVERSE ENGINEERING CHALLENGES

### Challenge 11: String Analysis
- **Category:** Reverse Engineering
- **Points:** 50
- **Type:** Standard
- **Flag:** `CTF{str1ng_4n4lys1s_3xp3rt}`
- **Description:** A binary executable contains a hidden flag. Extract it without running the potentially malicious code.
- **Files:** suspicious_binary
- **Hint:** The flag might be stored as a plain string. Look for base64 encoded content.

### Challenge 12: Simple Keygen
- **Category:** Reverse Engineering
- **Points:** 75
- **Type:** Standard
- **Flag:** `CTF{k3yg3n_cr4ck3r_pr0}`
- **Description:** This program requires a license key. Can you reverse engineer the key generation algorithm?
- **Files:** keygen_challenge
- **Hint:** Analyze the key validation function to understand the algorithm.

---

## MEDIUM DIFFICULTY CHALLENGES

### Challenge 13: XSS Playground
- **Category:** Web Exploitation
- **Points:** 150
- **Type:** Standard
- **Flag:** `FRE{xss_m4st3r_h4ck3r}`
- **Description:** This comment system is vulnerable to XSS. Exploit it to steal the admin's session.
- **Hint:** Try different XSS payloads and see what gets filtered.

### Challenge 14: Memory Dump Analysis
- **Category:** Forensics
- **Points:** 150
- **Type:** Standard
- **Flag:** `FRE{m3m0ry_f0r3ns1cs_3xp3rt}`
- **Description:** Analyze this memory dump to find evidence of malicious activity.
- **Files:** memory_dump.raw
- **Hint:** Use Volatility framework for memory analysis.

### Challenge 15: TCP Stream Analysis
- **Category:** Network Analysis
- **Points:** 150
- **Type:** Standard
- **Flag:** `FRE{tcp_str34m_4n4lyst}`
- **Description:** Follow the TCP streams in this capture to reconstruct the communication.
- **Files:** tcp_streams.pcap
- **Hint:** Use Wireshark's "Follow TCP Stream" feature.

---

## HARD DIFFICULTY CHALLENGES

### Challenge 16: Advanced SQL Injection
- **Category:** Web Exploitation
- **Points:** 400
- **Type:** Standard
- **Flag:** `FRE{4dv4nc3d_sql1_m4st3r}`
- **Description:** This application has advanced SQL injection protections. Can you bypass them?
- **Hint:** Consider blind SQL injection techniques and time-based attacks.

### Challenge 17: Advanced Memory Forensics
- **Category:** Forensics
- **Points:** 400
- **Type:** Standard
- **Flag:** `FRE{4dv4nc3d_m3m0ry_4n4lyst}`
- **Description:** This memory dump contains evidence of advanced malware. Find the C&C server.
- **Files:** advanced_memory.raw
- **Hint:** Look for network connections and suspicious processes.

### Challenge 18: Advanced Packet Analysis
- **Category:** Network Analysis
- **Points:** 400
- **Type:** Standard
- **Flag:** `FRE{4dv4nc3d_p4ck3t_m4st3r}`
- **Description:** This traffic contains evidence of data exfiltration. Can you find what was stolen?
- **Files:** advanced_traffic.pcap
- **Hint:** Look for unusual protocols and encrypted channels.

---

## BONUS CHALLENGES

### Challenge 19: Cryptography Master
- **Category:** Cryptography
- **Points:** 300
- **Type:** Standard
- **Flag:** `FRE{crypt0_m4st3r_ch4mp}`
- **Description:** Decrypt this message encrypted with a custom algorithm.
- **Hint:** Analyze the encryption pattern and key generation.

### Challenge 20: Social Engineering
- **Category:** OSINT
- **Points:** 200
- **Type:** Standard
- **Flag:** `FRE{0s1nt_1nv3st1g4t0r}`
- **Description:** Find information about this target using only public sources.
- **Hint:** Social media and public records contain valuable information.