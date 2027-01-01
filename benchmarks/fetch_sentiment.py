"""Download the three German sentiment test sets used by ``sentiment.py``.

* **SB10k** (tweets), in the split and three-class form of the XLM-T
  repository: test 870, training and validation 2,163 tweets.
* **GermEval 2017**, task B (document sentiment of posts about Deutsche Bahn):
  the development file of 15 September 2017, 2,369 posts.
* **PotTS** (tweets): the test part, 1,514 different tweets.

The files are data for measuring. They are *not* part of this repository or of
the package and keep the licences of their sources: they go to
``benchmarks/data/sentiment`` (ignored by git), or to the directory named in
the environment variable ``SENTIMENT_DIR``. Nothing from them is copied into
the bundled data.

    python benchmarks/fetch_sentiment.py
"""

import os
import urllib.request
from pathlib import Path

XLM_T = "https://raw.githubusercontent.com/cardiffnlp/xlm-t/main/data/sentiment/german"
GERMEVAL = "http://ltdata1.informatik.uni-hamburg.de/germeval2017"
POTTS = (
    "https://raw.githubusercontent.com/oliverguhr/german-sentiment/master/"
    "source-data/PotTS/not-preprocessed/test"
)
POTTS_FILES = (
    "addition",
    "federal_election",
    "federal_election_addition",
    "general",
    "politics",
    "politics_addition",
    "pope_election",
    "pope_election_addition",
)

FILES = [
    *(
        (f"sb10k/{part}_{kind}.txt", f"{XLM_T}/{part}_{kind}.txt")
        for part in ("test", "train", "val")
        for kind in ("text", "labels")
    ),
    ("germeval2017/dev-2017-09-15.tsv", f"{GERMEVAL}/dev-2017-09-15.tsv"),
    *(
        (f"potts/test/{number}.{name}.tsv", f"{POTTS}/{number}.{name}.tsv")
        for number in (8, 9)
        for name in POTTS_FILES
    ),
]


def main() -> int:
    default = Path(__file__).resolve().parent / "data" / "sentiment"
    target = Path(os.environ.get("SENTIMENT_DIR", default))
    for name, url in FILES:
        destination = target / name
        if destination.is_file():
            print(f"present  {name}")
            continue
        print(f"fetching {name}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url) as response:  # noqa: S310
            destination.write_bytes(response.read())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
