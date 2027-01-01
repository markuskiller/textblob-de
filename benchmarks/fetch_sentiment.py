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

The two GitHub sources are fetched at a fixed commit, and every file is
compared with the SHA-256 value below (see ``_download.py``), so that the
figures in ``benchmarks/results`` always belong to the same text.

    python benchmarks/fetch_sentiment.py
"""

import os
from pathlib import Path

from _download import fetch

XLM_T = (
    "https://raw.githubusercontent.com/cardiffnlp/xlm-t/"
    "874214d64d96599eb869a033c22ec2cc57d19256/data/sentiment/german"
)
GERMEVAL = "http://ltdata1.informatik.uni-hamburg.de/germeval2017"
POTTS = (
    "https://raw.githubusercontent.com/oliverguhr/german-sentiment/"
    "7057d46cc173cfd93023955306cd1bd56e60b225/source-data/PotTS/not-preprocessed/test"
)

# (name in the target directory, address, SHA-256)
FILES = [
    (
        "germeval2017/dev-2017-09-15.tsv",
        f"{GERMEVAL}/dev-2017-09-15.tsv",
        "2441f78f79af4a1e4dcda0375d8e2ad47b74902a8106070f3ad278b585f2ae39",
    ),
    (
        "potts/test/8.addition.tsv",
        f"{POTTS}/8.addition.tsv",
        "c2d4e42bea74bbd6def2d0cf0fe55210a0e7f7907d84a14ba64f9206d279dcfb",
    ),
    (
        "potts/test/8.federal_election.tsv",
        f"{POTTS}/8.federal_election.tsv",
        "0134bb77156ed15fe0fcb19e84c2c394ff1e42746e016183e3b268a74de5aec7",
    ),
    (
        "potts/test/8.federal_election_addition.tsv",
        f"{POTTS}/8.federal_election_addition.tsv",
        "0e89f16a0e32c0d4583e855e3fcf62a3eeb5ab563f19a004312a8bdc0307bb8e",
    ),
    (
        "potts/test/8.general.tsv",
        f"{POTTS}/8.general.tsv",
        "dd37dc2566e7f52154d7a46e55eb3d0e4d80c1655a18960fec3a66cac1bb5b94",
    ),
    (
        "potts/test/8.politics.tsv",
        f"{POTTS}/8.politics.tsv",
        "727ef2399973d010c0d5234f533c52367de6fd49cf51712d5f3596bd68346520",
    ),
    (
        "potts/test/8.politics_addition.tsv",
        f"{POTTS}/8.politics_addition.tsv",
        "240fcbcce911f42120de80e95c6a095f61841fff6e588627f5b2bd48ae2244f8",
    ),
    (
        "potts/test/8.pope_election.tsv",
        f"{POTTS}/8.pope_election.tsv",
        "e3f9760022e524bf5147c82956203bb74c1f00dc216151f8a97e8606df4feb12",
    ),
    (
        "potts/test/8.pope_election_addition.tsv",
        f"{POTTS}/8.pope_election_addition.tsv",
        "185e9a8e17193328e827ce8c9642a3dc69262ae76c68ae27183c7e076880b9df",
    ),
    (
        "potts/test/9.addition.tsv",
        f"{POTTS}/9.addition.tsv",
        "cf40130d983334b9f20ffeed784b76e3e12809326ebd585cbec80e0b58aebe1a",
    ),
    (
        "potts/test/9.federal_election.tsv",
        f"{POTTS}/9.federal_election.tsv",
        "1bca438fa2d9082e679c844bea737436e1d45dcd373cb451cfe2c7aa66000770",
    ),
    (
        "potts/test/9.federal_election_addition.tsv",
        f"{POTTS}/9.federal_election_addition.tsv",
        "500b9ef5a021480676389f598c03f29fb7e2f8e8096c6577bb3343ca744aea63",
    ),
    (
        "potts/test/9.general.tsv",
        f"{POTTS}/9.general.tsv",
        "c1eed809fbc17af2c43c9756a82c5e13173f09614f483a26bfae37846080267b",
    ),
    (
        "potts/test/9.politics.tsv",
        f"{POTTS}/9.politics.tsv",
        "073af61a60af80991aefad07bbba28dbda1e860635e1ef5ade53faca771cf479",
    ),
    (
        "potts/test/9.politics_addition.tsv",
        f"{POTTS}/9.politics_addition.tsv",
        "51774b97e97b7af06a7ea413db3365819fd6b11ff0ac549e3fbcc6441391577e",
    ),
    (
        "potts/test/9.pope_election.tsv",
        f"{POTTS}/9.pope_election.tsv",
        "e6ad0cace1ae305a5acad294abcece5e00b0491489e5afd20a07e8785c366417",
    ),
    (
        "potts/test/9.pope_election_addition.tsv",
        f"{POTTS}/9.pope_election_addition.tsv",
        "219ee139df1d0582280f2fd656cb81dbe1ad3231d58e79c5a69d642d977d6464",
    ),
    (
        "sb10k/test_labels.txt",
        f"{XLM_T}/test_labels.txt",
        "7977cc5b0346f7ddab596fa6655ee7d2fe9f36c77129bfc14f3307d607a91761",
    ),
    (
        "sb10k/test_text.txt",
        f"{XLM_T}/test_text.txt",
        "2a02cdee0a147beebc5d401978d539055451cf0647b5592e274a8e9a0d60cf7f",
    ),
    (
        "sb10k/train_labels.txt",
        f"{XLM_T}/train_labels.txt",
        "1225a2d319fe4831e1dcb859a51e21c6a8a40c627f4a18c4e872554c385d23f5",
    ),
    (
        "sb10k/train_text.txt",
        f"{XLM_T}/train_text.txt",
        "d2dbc3acbb9a71ebe209490794ef88be232a8e0f045cf8db0b713762f14c6098",
    ),
    (
        "sb10k/val_labels.txt",
        f"{XLM_T}/val_labels.txt",
        "2728c5af0a67fdb89dfbab4663e5df365c529bb7c513192e829771ebe16aef65",
    ),
    (
        "sb10k/val_text.txt",
        f"{XLM_T}/val_text.txt",
        "26f75c207b0a3478f5290bb2968c36821350c6326e962bf3551f928b57bde775",
    ),
]


def main() -> int:
    default = Path(__file__).resolve().parent / "data" / "sentiment"
    return fetch(FILES, Path(os.environ.get("SENTIMENT_DIR", default)))


if __name__ == "__main__":
    raise SystemExit(main())
