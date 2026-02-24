import re

# Test the UPDATED item number regex pattern (now includes non-breaking hyphen)
pattern = r'\b[A-Z]{2,3}\d{6}[-‑][A-Z0-9]{2,3}\b'  # Accepts both - and ‑
test_texts = [
    'Item Number KF001723-D2',  # Regular hyphen
    'KF001723-D2',  # Regular hyphen
    'Could you clarify the on‑hand inventory status for Item Number KF001723‑D2',  # Non-breaking hyphen
    'KF001723‑D2'  # Non-breaking hyphen alone
]

for text in test_texts:
    match = re.search(pattern, text)
    if match:
        print(f'✅ MATCH in "{text[:60]}..."')
        print(f'   Found: {match.group()}')
    else:
        print(f'❌ NO MATCH in "{text[:60]}..."')
        
# Check for special hyphen character
query = 'Could you clarify the on‑hand inventory status for Item Number KF001723‑D2'
print(f'\n🔍 Checking characters in query:')
for i, char in enumerate(query):
    if char in ['-', '‑']:
        print(f'   Position {i}: "{char}" (ord={ord(char)})')
