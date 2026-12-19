# Equal-perimeter rectangle tilings: counts and aspect ratios

Köksal Berkay Denktaş · [ORCID 0009-0008-9261-1007](https://orcid.org/0009-0008-9261-1007)

[Read the paper (PDF)](paper/Denktas%20-%20Equal-perimeter%20rectangle%20tilings%20-%20counts%20and%20aspect%20ratios.pdf)

## What the paper proves

Cut a rectangle into smaller rectangles so that all pieces have the same perimeter and each has a different area. Which numbers of pieces are possible, and which outer rectangles can be cut this way?

- **Piece counts.** Every integer count from seven onward occurs in some rectangle. Counts two through six are impossible.
- **Outer shape.** Every rectangle admits such a tiling. If its side lengths are rational, the tile coordinates can be rational. For a long rectangle, the minimum number of pieces grows linearly with its aspect ratio.
- **The two assertions have separate quantifiers.** Seven pieces suffice for some rectangles. A square needs at least nine, as established by Jandhyala.

The constructions grow a strip two pieces at a time and end it with a four-piece closing step. Six explicit families cover the bounded range of aspect ratios. Two start from the seven-piece layout of R. Nandakumar and the nine-piece square layout of Vamshi Jandhyala. His square-dissection paper also gives the corner-count identity used in the lower-bound argument. [Nandakumar's open questions](https://arxiv.org/abs/1307.3472) · [Jandhyala's square result](https://vamshij.com/research/equal-perimeter-rectangles/)

## Reproduce the checks

Run `./check.sh` with Python 3 and Lean 4.36.0. Elan uses the version in `lean-toolchain`. Set `LEAN=/path/to/lean` to use an existing Lean 4.36.0 binary.

- `EqualPerimeter.lean` checks arithmetic and explicit integer tilings for counts 7 through 21.
- `verify.py` checks all 999 small rank grids for counts two through six, the finite strip examples, and exact coverage of the bounded aspect interval.
- The [manuscript](paper/paper.tex) proves the small-count obstruction and the general constructions and bounds. To build the PDF, run `pdflatex paper.tex` twice from `paper/`.

## License

[Creative Commons Attribution 4.0 International](LICENSE).
