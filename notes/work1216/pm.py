import sys,urllib.request,time
ids=sys.argv[1:]
for i in ids:
    u=f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={i}&rettype=abstract&retmode=text"
    for k in range(3):
        try:
            t=urllib.request.urlopen(u,timeout=30).read().decode(); break
        except Exception as e: time.sleep(2); t=str(e)
    open(f"pm_{i}.txt","w").write(t); print("=====",i); print(t)
    time.sleep(0.4)
