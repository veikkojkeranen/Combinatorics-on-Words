import json
d = open('page_data.json', encoding='utf-8').read()
t = open('template.html', encoding='utf-8').read()
out = t.replace('/*DATA*/', d)
open('../../EnhancedCarpiTest_WhereLongAbelianSquaresHideInShortImageWords.html', 'w', encoding='utf-8').write(out)
print(len(out))
