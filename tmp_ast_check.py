import ast
import re
from pathlib import Path
text = Path('mecanique_fluides.py').read_text(encoding='utf-8')
module = ast.parse(text)
ambiguous = []
for node in ast.walk(module):
    if isinstance(node, ast.If):
        src = ast.get_source_segment(text, node.test)
        if src and re.search(r'\b(np\.|np\.any|np\.all|any\(|all\(|\w+\[|\w+\.shape|\w+\.ndim|\w+\.size)', src):
            ambiguous.append((node.lineno, src))
for ln, src in ambiguous:
    print(f'{ln}: {src}')
