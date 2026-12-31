# GovTech Nepal

Open-source technology for public service in Nepal, built by the GovTech Nepal community. GovTech Nepal is an independent, open-source community project and is not affiliated with the Government of Nepal.

## In this repository

- `index.html`: the landing page, in the GovTech Nepal design. It presents the directory and the poll.
- [`directory/`](directory/): the **Nepal Government Directory**. Websites, phone numbers, spokespersons, information officers, complaint channels and social media of 3,317 government offices, copied from the offices' own sites and from official lists. See [`directory/README.md`](directory/README.md) for what is covered and how it was checked.
- `directory/data/poll.json`: the poll "Which government digital service helped you the most in 2026?". Votes go into a Google Form that the pages link to. The pages show no count.

## Build

```
python3 directory/scripts/merge.py     # research -> data
python3 directory/scripts/build.py     # directory/index.html
python3 scripts/build_landing.py       # index.html
python3 -m http.server 8000            # preview at http://localhost:8000
```

More at [govtechnepal.org](https://govtechnepal.org).
