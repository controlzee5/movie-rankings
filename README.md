# movie-rankings

Chris's ranked 4★+ films (Letterboxd: control_zee), kept in step with his 65 ranked lists and diary.

## Daily check (GitHub Actions)

Every morning `.github/workflows/daily.yml` runs `data/scripts/daily.py`, which:

1. pulls live edits to the 65 ranked lists (`lists_live.py --apply`)
2. looks for list contradictions (`check_lists.py`) and lists that now disagree with the ranking (`order_check.py`)
3. compares the public "Chris's Top 250" list with `data/top-250.csv` (`top250_live.py`)
4. reads the diary RSS for new or re-rated films (`diary.py`), and for each new 4★+ film prints its possible window (`place.py`)

Changed data is committed back. If anything needs a decision, it opens an issue (GitHub notifies you).
Run it by hand from the Actions tab: Daily movie check > Run workflow.

## Placing a film (needs a person)

`place.py "Name" Year Rating [--rerate]` gives the window. Compare the film against the middle film of the window, halve, repeat.
Then `insert_after.py "Name" Year Rating URI "AfterName"` (URI exactly as in ratings.csv) and commit.
For a rewatch re-rate, `relist.py "Name" Year` lists the list edits.

## Files

- `data/top-580.csv`: full 4★+ order; `top-250.csv` is its first 250; `four-star-order.csv` the 4★ part
- `data/ratings.csv`, `data/lists/*.csv`: Letterboxd export copies; `data/excluded.csv`: TV/shorts left out
