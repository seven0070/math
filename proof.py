"""Only a bundled constant is passed to Lean. Never execute generated proofs."""
import subprocess,tempfile,shutil
from pathlib import Path
SOURCE="""theorem triangle_not_two_colorable (a b c : Bool)
    (ab : a ≠ b) (bc : b ≠ c) (ca : c ≠ a) : False := by
  cases a <;> cases b <;> cases c <;> simp_all
"""
def check():
    binary=shutil.which('lean')
    if not binary: return 'Unchecked • Lean executable unavailable'
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'Triangle.lean'
        p.write_text(SOURCE,encoding='utf8')
        try:
            r=subprocess.run([binary,p.name],cwd=d,capture_output=True,timeout=40)
            return 'Lean accepted the Boolean triangle theorem only.' if r.returncode==0 else 'Unchecked • '+(r.stdout+r.stderr).decode(errors='replace')[:700]
        except (OSError,subprocess.TimeoutExpired) as e: return 'Unchecked • '+str(e)
if __name__=='__main__': print(SOURCE,check())
