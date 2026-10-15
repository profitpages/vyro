"""Vyro step 3 (idempotent): the product-page layer at the end of assets/component-product.css comes from
_design-source/tools/product-layer.css (everything from the "Vyro product page (Canva page 2):" banner to the end)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.join(HERE, '..', '..'))
p = 'assets/component-product.css'
t = open(p, encoding='utf-8').read()
mark = t.find('Vyro product page (Canva page 2):')
assert mark > 0, 'product layer banner not found'
start = t.rfind('/* ====', 0, mark)
layer = open(os.path.join(HERE, 'product-layer.css'), encoding='utf-8').read()
t = t[:start] + layer.strip() + '\n'
open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('product layer:', layer.count('\n'), 'lines')
