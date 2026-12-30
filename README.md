# GovTech Nepal

[![Build](https://github.com/nirajbhusal/GovTech/actions/workflows/build.yml/badge.svg)](https://github.com/nirajbhusal/GovTech/actions/workflows/build.yml)

Open-source technology for public service in Nepal, built by the GovTech Nepal community. GovTech Nepal is an independent, open-source community project and is not affiliated with the Government of Nepal.

Live site: https://govtechnepal.com

## In this repository

- `index.html`: the landing page, in the GovTech Nepal design. It presents the directory and, once voting is set up, the poll.
- [`directory/`](directory/): the **Nepal Government Directory**. Websites, phone numbers, spokespersons, information officers, complaint channels and social media of 3,317 government offices, copied from the offices' own sites and from official lists. See [`directory/README.md`](directory/README.md) for what is covered and how it was checked.
- `directory/data/poll.json`: the poll "Which government digital service helped you the most in 2026?". The pages show it only when every option has a real place to vote, so no count is ever made up.
- [`extension/privacy/`](extension/privacy/): privacy policy of the browser extension.

## Build

Needs Python 3.10 or newer.

```
python3 directory/scripts/merge.py     # research -> data
python3 directory/scripts/build.py     # directory/index.html and district-offices.html
python3 scripts/build_landing.py       # index.html
python3 -m http.server 8000            # preview at http://localhost:8000
```

Optional, for the extension privacy page: `pip install fonttools brotli`.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Data corrections are welcome; see `directory/README.md` "Corrections".

## License

Code is released under the [MIT License](LICENSE). Data and fonts keep their own terms (fonts are SIL Open Font License; see `directory/assets/fonts`).

## Security

See [SECURITY.md](SECURITY.md).
" instructions">
Improved root README for general users.