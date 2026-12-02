import sys,re,html,subprocess
url,out=sys.argv[1],sys.argv[2]
r=subprocess.run(["curl","-sL","--max-time","25","-A","Mozilla/5.0 (X11; Linux x86_64) Chrome/120",url],capture_output=True)
t=r.stdout.decode('utf8','ignore')
t=re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>',' ',t)
t=re.sub(r'<[^>]+>',' ',t); t=html.unescape(re.sub(r'\s+',' ',t))
open(out,'w').write(t); print(out,len(t))
