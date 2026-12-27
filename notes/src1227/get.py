import sys,re,html,subprocess
url,out=sys.argv[1],sys.argv[2]
r=subprocess.run(["curl","-sL","--max-time","30","-A","Mozilla/5.0",url],capture_output=True)
s=r.stdout.decode('utf8','ignore')
m=re.search(r'(?is)<main.*?</main>',s) or re.search(r'(?is)<article.*?</article>',s)
t=m.group(0) if m else s
t=re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>',' ',t)
t=re.sub(r'(?i)</(p|li|h[1-6]|tr|div)>','\n',t)
t=re.sub(r'<[^>]+>',' ',t); t=html.unescape(t)
t=re.sub(r'[ \t]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
open(out,'w').write(t); print(out,len(t))
