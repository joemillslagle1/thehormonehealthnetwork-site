import sys,urllib.request,urllib.parse,json
q=sys.argv[1]
u="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=8&term="+urllib.parse.quote(q)
ids=json.load(urllib.request.urlopen(u))['esearchresult']['idlist']
if ids:
  s=json.load(urllib.request.urlopen("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id="+",".join(ids)))['result']
  for i in ids: print(i, s[i].get('pubdate','')[:4], s[i].get('source'), '|', s[i].get('title')[:150])
