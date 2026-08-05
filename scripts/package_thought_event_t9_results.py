#!/usr/bin/env python3
"""Create a deterministic T9 result archive from a declared analysis root."""
from __future__ import annotations
import argparse
from pathlib import Path
import zipfile


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project',default='.')
    parser.add_argument('--analysis-root',required=True)
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    project=Path(args.project).resolve()
    root=(project/args.analysis_root).resolve() if not Path(args.analysis_root).is_absolute() else Path(args.analysis_root).resolve()
    output=Path(args.output).resolve()
    if not root.is_dir(): raise FileNotFoundError(root)
    files=sorted(p for p in root.rglob('*') if p.is_file())
    if not files: raise ValueError('T9 analysis root is empty')
    output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as zf:
        for path in files:
            info=zipfile.ZipInfo(path.relative_to(root).as_posix(),date_time=(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o100644<<16
            zf.writestr(info,path.read_bytes())

if __name__=='__main__': main()
