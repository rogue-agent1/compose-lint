#!/usr/bin/env python3
"""compose_lint - Basic docker-compose.yml linter (YAML subset parser)."""
import sys, re

def lint(path):
    issues = []
    lines = open(path).readlines()
    has_version = False
    has_services = False
    in_services = False
    service_indent = 0
    
    for i, line in enumerate(lines, 1):
        stripped = line.rstrip()
        if not stripped or stripped.startswith('#'): continue
        
        if re.match(r'^version:', stripped): has_version = True
        if re.match(r'^services:', stripped): has_services = True; in_services = True; continue
        
        # Check for tabs
        if '\t' in line:
            issues.append((i, 'error', 'Tab character (use spaces)'))
        
        # Trailing whitespace
        if line.rstrip() != line.rstrip('\n').rstrip():
            issues.append((i, 'warn', 'Trailing whitespace'))
        
        # Common mistakes
        if re.search(r'ports:\s*$', stripped):
            pass  # ports section header is fine
        elif re.search(r'- \d+$', stripped) and in_services:
            issues.append((i, 'warn', f'Port without quotes — use "PORT:PORT" format'))
        
        if 'latest' in stripped and 'image:' in stripped:
            issues.append((i, 'warn', 'Using :latest tag — pin to specific version'))
        
        if re.search(r'privileged:\s*true', stripped):
            issues.append((i, 'warn', 'privileged: true is a security risk'))
        
        if re.search(r'restart:\s*no', stripped):
            issues.append((i, 'info', 'restart: no — container won\'t restart on failure'))
    
    if not has_services:
        issues.append((0, 'error', 'Missing "services:" section'))
    
    return issues

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    if not args:
        print("Usage: compose_lint.py docker-compose.yml"); return
    for path in args:
        issues = lint(path)
        for line, level, msg in issues:
            prefix = {'error':'❌','warn':'⚠️','info':'ℹ️'}.get(level,'?')
            loc = f":{line}" if line else ''
            print(f"  {prefix} {path}{loc}: {msg}")
        if not issues:
            print(f"  ✅ {path}: no issues found")

if __name__ == '__main__': main()
