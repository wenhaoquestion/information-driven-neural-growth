from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[2]
for name in ['main.tex','theory.tex','findings.tex']:
    shutil.copy2(root/'phase4/code/evidence_final_templates'/name,root/'phase4/publication/evidence/manuscript'/name)
