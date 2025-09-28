#include <stdio.h>
#include <string.h>

int main() {
    char secret[] = "flag{str1ng_4n4lys1s_3xp3rt}";
    char encoded[] = "ZmxhZ3tzdHIxbmdfNG40bHlzMXNfM3hwM3J0fQ==";
    char hidden[] = {'f','l','a','g','{','h','1','d','d','3','n','_','1','n','_','c','h','4','r','_','4','r','r','4','y','}'};
    
    printf("Welcome to the secret program!\n");
    printf("Nothing to see here, move along...\n");
    
    // The flag is right here in the strings!
    // secret contains: flag{str1ng_4n4lys1s_3xp3rt}
    // encoded contains the base64 version
    // hidden contains a character array version
    
    return 0;
}

// Compile with: gcc -o suspicious_binary source.c