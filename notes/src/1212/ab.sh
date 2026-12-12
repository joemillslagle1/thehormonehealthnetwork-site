for p in "$@"; do curl -s "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=$p&rettype=abstract&retmode=text" > $p.txt; sleep 0.5; done
