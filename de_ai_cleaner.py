import os
import re

def clean_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Remove multiple decorative comments
        content = re.sub(r'#\s*[-=]{8,}', '', content)
        # Remove AI step numbers
        content = re.sub(r'#\s*\d+\.\s+.*?\n', '\n', content)
        # Remove prints with only separators
        content = re.sub(r'print\(f?[\'"][=-]{10,}[\'"]\)\n', '', content)
        # Remove prints declaring verbose success messages commonly from AI
        content = re.sub(r'print\(f?[\'"](\[.*?\])?\s*(成功|处理完成|正在|开始).*?[\'"]\)\n', '', content)
        # Remove blank lines > 2
        content = re.sub(r'\n{3,}', '\n\n', content)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content.strip() + '\n')
            
    except Exception as e:
        pass

dirs = ['/home/arichi_masaomi_ciallo/证券投资学/HW1/说明2/1 - 副本', '/home/arichi_masaomi_ciallo/证券投资学/HW1/说明3/code']
for d in dirs:
    if os.path.exists(d):
        for root, _, files in os.walk(d):
            for file in files:
                if file.endswith('.py'):
                    clean_file(os.path.join(root, file))
print("Advanced cleanup done.")
