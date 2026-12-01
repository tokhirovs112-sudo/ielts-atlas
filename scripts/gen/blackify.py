"""Turn the green dark theme into a black one: inside every CSS rule whose selector is for
html[data-theme="dark"], dark green surfaces/borders become neutral greys and pale green-grey
text becomes off-white. Saturated greens (buttons, accents, links) are kept."""
import re,sys,colorsys
def hsl(r,g,b):
    h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255); return h,s,l
def newrgb(r,g,b,prop):
    h,s,l=hsl(r,g,b)
    if l<0.34:
        if s>0.42 and l>=0.2 and 'background' in prop: return None
        v=round(255*l*0.85); return (v,v,v)
    if l>0.7:
        if s<0.35: v=round(255*l); return (v,v,v)
        return None
    if s<0.2: v=round(255*l); return (v,v,v)
    return None
HEX=re.compile(r'#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b')
RGB=re.compile(r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(,\s*[\d.]+\s*)?\)')
def conv_decl(decl):
    if ':' not in decl: return decl
    prop,val=decl.split(':',1); p=prop.strip().lower()
    if p.startswith('--') and not p.startswith('--ink'): pass
    def hx(m):
        x=m.group(1)
        if len(x)==3: x=''.join(c*2 for c in x)
        r,g,b=int(x[0:2],16),int(x[2:4],16),int(x[4:6],16); a=x[6:8] if len(x)==8 else ''
        n=newrgb(r,g,b,p)
        return m.group(0) if n is None else '#%02x%02x%02x%s'%(n+(a,)) if False else ('#%02x%02x%02x'%n)+a
    def rg(m):
        r,g,b=int(m.group(1)),int(m.group(2)),int(m.group(3)); a=m.group(4)
        n=newrgb(r,g,b,p)
        if n is None: return m.group(0)
        return ('rgba(%d,%d,%d%s)'%(n+(a,))) if a else 'rgb(%d,%d,%d)'%n
    return prop+':'+RGB.sub(rg,HEX.sub(hx,val))
RULE=re.compile(r'([^{}]+)\{([^{}]*)\}')
def conv_css(css):
    def rule(m):
        sel,body=m.group(1),m.group(2)
        if not re.search(r'data-theme\s*=\s*\\?["\']?dark',sel): return m.group(0)
        return sel+'{'+';'.join(conv_decl(d) for d in body.split(';'))+'}'
    return RULE.sub(rule,css)
def conv_file(path):
    s=open(path,encoding='utf-8').read(); o=s
    if path.endswith('.css'): s=conv_css(s)
    else:
        # only inside <style> blocks or CSS-looking strings; RULE limited to dark selectors anyway
        s=conv_css(s)
    if s!=o: open(path,'w',encoding='utf-8').write(s); return True
    return False
if __name__=='__main__':
    n=0
    for f in sys.argv[1:]:
        if conv_file(f): n+=1; print('changed',f)
    print(n,'files')
