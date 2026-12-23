Ancillary files for "When Does a Filtered Finding Count as a Miss?"

The original archive of this study was lost in December 2026 (see Appendix B of the paper).
These files were written afterwards to rebuild and check the paper. They contain no data from
the lost archive.

paper_values.json      Values transcribed from earlier versions of the paper (not the archive).
stats.py               Recomputes the exact interval, McNemar probabilities, positive specific
                       agreement and the Figure 3 curves (Python 3 standard library).
consistency.py         Internal arithmetic checks of the reported numbers; writes
                       consistency_report.tsv.
build_provenance.py    Writes provenance.csv: every number in the paper classified as
                       recomputed, derived or reported_only, with its basis.
make_figures.py        Redraws Figures 1-3 into ../figures/ (needs matplotlib).
adjudication/          Transcriptions of Reader 2's handwritten answer sheets (Task A draft and
                       final, Task B, notes) and of the AI format-trial answer. Transcribed text
                       is in Chinese, as written. [illegible] marks unreadable text; [?x] marks an
                       uncertain reading x.

Run from this folder (Python 3.10+):
  python stats.py ; python consistency.py ; python build_provenance.py ; python make_figures.py
