#!/bin/bash
# Flag Frenzy CTF Setup Script

echo "🏁 Setting up Flag Frenzy CTF Challenges"
echo "========================================"

# Create necessary directories
echo "📁 Creating challenge directories..."

# Set base directory
BASE_DIR="$(pwd)/challenges"

# Create all challenge directories
mkdir -p "$BASE_DIR"/{general-skills,network-analysis,forensics,web-exploitation,reverse-engineering}

# Create subdirectories for each challenge
for category in general-skills network-analysis forensics web-exploitation reverse-engineering; do
    echo "Creating $category challenges..."
    case $category in
        "general-skills")
            mkdir -p "$BASE_DIR/$category"/{01-welcome-to-ctf,02-basic-encoding,03-file-inspector,04-command-master,05-hidden-in-plain-sight,06-string-detective,07-permission-puzzle,08-advanced-scripting}/{files,solution}
            ;;
        "network-analysis")
            mkdir -p "$BASE_DIR/$category"/{01-first-packet,02-http-hunt,03-dns-detective,04-tcp-stream-analysis,05-protocol-puzzle,06-network-forensics,07-advanced-packet-analysis}/{files,solution}
            ;;
        "forensics")
            mkdir -p "$BASE_DIR/$category"/{01-hidden-in-metadata,02-steganography-basics,03-file-recovery,04-memory-dump-analysis,05-disk-image-investigation,06-timeline-analysis,07-advanced-memory-forensics}/{files,solution}
            ;;
        "web-exploitation")
            mkdir -p "$BASE_DIR/$category"/{01-inspect-the-source,02-cookie-monster,03-simple-sql-injection,04-xss-playground,05-authentication-bypass,06-command-injection,07-advanced-sql-injection}/{files,solution}
            ;;
        "reverse-engineering")
            mkdir -p "$BASE_DIR/$category"/{01-string-analysis,02-simple-keygen,03-basic-binary,04-assembly-analysis,05-algorithm-reversal,06-anti-debug-bypass,07-advanced-malware-analysis}/{files,solution}
            ;;
    esac
done

echo "✅ Directory structure created successfully!"

# Set permissions
echo "🔒 Setting permissions..."
chmod +x setup.sh
find "$BASE_DIR" -type d -exec chmod 755 {} \;
find "$BASE_DIR" -type f -exec chmod 644 {} \;

echo "🚀 Flag Frenzy CTF is ready for deployment!"
echo ""
echo "Next steps:"
echo "1. Add your challenge files to the respective directories"
echo "2. Deploy CTFd using the Railway guide"
echo "3. Import challenges using the CTFd admin panel"
echo "4. Configure team settings and scoring"
echo ""
echo "Good luck with your CTF! 🎯"