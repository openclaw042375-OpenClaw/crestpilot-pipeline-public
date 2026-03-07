#!/usr/bin/env python3
import re
import sys

def clean_vtt(vtt_file):
    """Extract clean text from VTT subtitle file"""
    with open(vtt_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Remove WEBVTT header
    content = re.sub(r'^WEBVTT.*?\n\n', '', content, flags=re.MULTILINE)
    
    # Split into cue blocks
    blocks = content.split('\n\n')
    
    text_lines = []
    seen = set()
    
    for block in blocks:
        lines = block.strip().split('\n')
        for line in lines:
            # Skip timestamp lines and metadata
            if '-->' in line or line.startswith('Kind:') or line.startswith('Language:'):
                continue
            # Skip alignment tags
            if 'align:' in line or 'position:' in line:
                continue
            
            # Remove inline timing tags like <00:00:00.719>
            clean = re.sub(r'<\d+:\d+:\d+\.\d+>', ' ', line)
            # Remove HTML-like tags
            clean = re.sub(r'<[^>]+>', '', clean)
            clean = clean.strip()
            
            if clean and clean not in seen:
                text_lines.append(clean)
                seen.add(clean)
    
    return ' '.join(text_lines)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: extract_vtt.py <vtt_file>")
        sys.exit(1)
    
    clean_text = clean_vtt(sys.argv[1])
    print(clean_text)
