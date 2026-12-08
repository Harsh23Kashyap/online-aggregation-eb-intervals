# Data and licenses

## Data

- All tables are synthetic, generated with numpy inside src/oagg.py from fixed seeds. They follow the row counts the paper states (1,547,606 rows, 16 groups, group L 925,596 rows, group S 15,619 rows). The grade spread (a = 0, b = 4, standard deviation 0.6 for the low-variance table, grades 0 or 4 only for the maximum-variance table) is our recorded choice, not taken from the paper.
- The paper's University of Wisconsin enrollment table was not released and is not used.
- No personal data is used.

## Paper

- Hellerstein, Haas and Wang, Online Aggregation, SIGMOD 1997, DOI 10.1145/253260.253291. Read from the author PDF at https://dsf.berkeley.edu/papers/sigmod97-online.pdf. Copyright belongs to ACM and the authors; the PDF is not redistributed here.
- Empirical Bernstein bound: Maurer and Pontil (2009), Theorem 4, used as a formula only.

## Code

- Code written for this project (src/, scripts/, tests/, validate/, website/) is under the MIT license in LICENSE.
- Python dependencies: numpy 2.3.5 (BSD 3-Clause) and pytest 8.4.2 (MIT), pinned in environment/uv.lock.
- Website build tools: Vite and TypeScript (MIT), pinned in website/package-lock.json. See THIRD_PARTY_NOTICES.md.
- No third-party source code is copied into the package.
