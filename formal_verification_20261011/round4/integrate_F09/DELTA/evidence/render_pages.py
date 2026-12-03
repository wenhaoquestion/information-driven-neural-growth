from pathlib import Path
import subprocess,json
B=Path.cwd()/'formal_verification_20261011';W=B/'round4/integrate_F09';pdf=B/'output/unified_research_paper.pdf'
for lo,hi in [(2,2),(10,11),(158,162),(167,167)]:
 subprocess.run(['pdftoppm','-f',str(lo),'-l',str(hi),'-r','100','-png',str(pdf),str(W/'render/page')],check=True,timeout=12)
print(json.dumps({'rendered_pages':[2,10,11,158,159,160,161,162,167],'dpi':100}))
