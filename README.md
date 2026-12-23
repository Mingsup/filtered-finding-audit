# When Does a Filtered Finding Count as a Miss?

Source and ancillary files for:

> Mingrui Li. *When Does a Filtered Finding Count as a Miss? A Case Study of AI-Assisted Smart Contract Auditing.* arXiv:2612.37242, 2026. https://arxiv.org/abs/2612.37242

The contents match the files submitted to arXiv as v1.

**Data availability.** The original data archive was lost in December 2026. This repository contains no data from it. The scripts recheck the arithmetic that can still be checked; they do not reproduce the original runs. Appendix B of the paper lists which numbers can be recomputed, which are derived, and which are only reported.

## Contents

- `main.tex`, `figures/`: paper source
- `anc/`: recomputation scripts, the number-provenance register (`provenance.csv`), and transcriptions of the surviving answer sheets. See `anc/README.txt`.

## Build

```
pdflatex main.tex
pdflatex main.tex
```

## Run the checks

Python 3.10+; only `make_figures.py` needs matplotlib.

```
cd anc
python stats.py
python consistency.py
python build_provenance.py
python make_figures.py
```

## Citation

```bibtex
@misc{li2026filtered,
  title         = {When Does a Filtered Finding Count as a Miss? A Case Study of AI-Assisted Smart Contract Auditing},
  author        = {Mingrui Li},
  year          = {2026},
  eprint        = {2612.37242},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CR}
}
```

## License

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), the same license as the arXiv version.
