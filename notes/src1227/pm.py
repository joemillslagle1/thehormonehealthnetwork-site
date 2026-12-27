import sys,json,urllib.request,urllib.parse,time
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read().decode()
mode=sys.argv[1]
if mode=='s':
    for q in sys.argv[2:]:
        d=json.loads(get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=6&term='+urllib.parse.quote(q)))
        ids=d['esearchresult']['idlist']
        print('##',q,ids)
        if ids:
            s=json.loads(get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id='+','.join(ids)))['result']
            for i in ids:
                x=s[i]; print('  ',i,'|',(x.get('authors') or [{'name':'?'}])[0]['name'],'|',x.get('source'),'|',x.get('pubdate'),'|',x.get('title'))
        time.sleep(0.4)
else:
    print(get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id='+sys.argv[2]))
