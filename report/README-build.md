# Rebuild the UCUG2603 report

- Edit the English text and inline CSS in `report.html`.
- Each `.page` is one fixed A4 portrait page. Keep its footer number in sync.
- Keep `fig/` beside the HTML. Image paths are relative; no assets are fetched to print.
- Use Google Chrome on Linux. Install Inter and Noto Serif/CJK fonts for matching typography.
- From the project directory, run `./submission/build.sh`. It writes `submission/report.pdf`.
- The script uses an isolated Chrome profile and checks for eight pages if `pdfinfo` is available.
- If pagination is intentionally changed, update the footer denominators and the page-count check.
- Verify in Poppler: `pdfinfo submission/report.pdf` and
  `pdftoppm -r 100 -png submission/report.pdf /tmp/ucug-report`.
- Inspect all pages for missing figures, clipped text, and correct footer numbering.
- The static landscape deck is a separate appendix; append it after page 8 in the submission copy.
