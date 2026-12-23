import io

p = 'index.html'
s = open(p, encoding='utf-8').read()
orig_len = len(s)

# 1) importmap: jsDelivr CDN -> local vendor files (WeChat webview cannot reliably load fastly.jsdelivr.net)
s = s.replace('https://fastly.jsdelivr.net/npm/three@0.160.0/build/three.module.js', './vendor/three.module.min.js')
s = s.replace('https://fastly.jsdelivr.net/npm/three@0.160.0/examples/jsm/', './vendor/')

# 2) WeChat default share thumbnail = first visible body image >= 300x300
if 'id="wxshare"' not in s:
    anchor = '<body>\n<div id="stage"></div>'
    block = ('<body>\n'
             '<div id="wxshare" aria-hidden="true" style="position:fixed; left:0; top:0; width:1px; height:1px; overflow:hidden; opacity:0.01; pointer-events:none; z-index:-1;">\n'
             '  <img src="cover.png" alt="" width="320" height="320" style="display:block; width:320px; height:320px;">\n'
             '</div>\n'
             '<div id="stage"></div>')
    s = s.replace(anchor, block, 1)

# 3) extra share metadata (itemprop / image size)
if 'itemprop="name"' not in s:
    meta = ('<meta itemprop="name" content="广营大厦 A-803 · 可旋转 3D 户型">\n'
            '<meta itemprop="description" content="拖动旋转、滚轮缩放，查看衣帽间、岛台、厨房与生活阳台的三维户型。">\n'
            '<meta itemprop="image" content="https://fanfan-cc.github.io/a803-3d/cover.png">\n'
            '<meta property="og:site_name" content="广营大厦 A-803">\n'
            '<meta property="og:image:width" content="1200">\n'
            '<meta property="og:image:height" content="630">\n')
    s = s.replace('<meta property="og:type" content="website">', meta + '<meta property="og:type" content="website">', 1)

assert './vendor/three.module.min.js' in s, 'importmap replace failed'
assert 'id="wxshare"' in s, 'wxshare insert failed'
assert 'itemprop="name"' in s, 'itemprop insert failed'

open(p, 'w', encoding='utf-8').write(s)
print('patched index.html:', orig_len, '->', len(s))
