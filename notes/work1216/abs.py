import sys,urllib.request,re,html,time
ids=sys.argv[1:]
u="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id="+",".join(ids)
x=urllib.request.urlopen(u,timeout=60).read().decode()
for art in re.findall(r'<PubmedArticle>.*?</PubmedArticle>',x,re.S):
    pm=re.search(r'<PMID[^>]*>(\d+)',art).group(1)
    ti=re.sub('<[^>]+>','',re.search(r'<ArticleTitle>(.*?)</ArticleTitle>',art,re.S).group(1))
    ab=" ".join((m[0]+": " if m[0] else "")+re.sub('<[^>]+>','',m[1]) for m in re.findall(r'<AbstractText(?:[^>]*Label="([^"]*)")?[^>]*>(.*?)</AbstractText>',art,re.S))
    print(f"### {pm} | {html.unescape(ti)}\n{html.unescape(ab)}\n")
