import os
import sys
from pathlib import Path

print('=' * 60)
print('PROJECT ANALYSIS REPORT')
print('=' * 60)
print()

# Count files and lines
total_lines = 0
file_count = 0
modules = {}
git_commits = 0

# Analyze code
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if not d.startswith('.') and d != 'venv' and d != '__pycache__' and d != 'htmlcov']
    
    for file in files:
        if file.endswith('.py'):
            filepath = os.path.join(root, file)
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = len(f.readlines())
                    total_lines += lines
                    file_count += 1
                    
                    if 'test' in filepath:
                        cat = 'Tests'
                    elif 'server' in filepath:
                        cat = 'Server'
                    elif 'network' in filepath:
                        cat = 'Network'
                    elif 'media' in filepath:
                        cat = 'Media'
                    elif 'utils' in filepath:
                        cat = 'Utils'
                    elif 'core' in filepath:
                        cat = 'Core'
                    else:
                        cat = 'Other'
                    
                    if cat not in modules:
                        modules[cat] = {'files': 0, 'lines': 0}
                    modules[cat]['files'] += 1
                    modules[cat]['lines'] += lines
            except:
                pass

print('CODEBASE STATISTICS')
print('-' * 60)
print(f'Total Python Files: {file_count}')
print(f'Total Lines of Code: {total_lines:,}')
print()
print('Breakdown by Module:')
print('-' * 60)
for cat in sorted(modules.keys()):
    files = modules[cat]['files']
    lines = modules[cat]['lines']
    pct = (lines / total_lines * 100) if total_lines > 0 else 0
    print(f'{cat:15} {files:3} files  {lines:6,} lines  ({pct:5.1f}%)')

print()
print('=' * 60)
print('METRICS SUMMARY')
print('=' * 60)

# Calculate code density
avg_lines_per_file = total_lines / file_count if file_count > 0 else 0
test_lines = modules.get('Tests', {}).get('lines', 0)
code_lines = total_lines - test_lines
test_ratio = test_lines / total_lines * 100 if total_lines > 0 else 0

print(f'Average Lines per File: {avg_lines_per_file:.1f}')
print(f'Code vs Tests Ratio: {code_lines:,} code, {test_lines:,} tests')
print(f'Test Coverage Ratio: {test_ratio:.1f}%')
