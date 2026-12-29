"""District-level offices of ministries and departments.

data/research/units/lists/*.jsonl  one line per office, copied from the parent body's own official list
data/research/units/read/*.jsonl   the same offices (same key), read on their own website
An office is "live" only when its own site was read; otherwise it is "listed" with the parent's list as source.
"""
import glob, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
UNITS = os.path.join(os.path.dirname(HERE), "data", "research", "units")
DEV = str.maketrans("०१२३४५६७८९", "0123456789")
READ_DAY = "2026-12-29"
OLDEST = "2026-12-22"  # an older stored copy of a page does not count as read

KIND_NE = {
    "Customs Office": "भन्सार कार्यालय",
    "Inland Revenue Office": "आन्तरिक राजस्व कार्यालय",
    "Large Taxpayers Office": "ठूला करदाता कार्यालय",
    "Medium Level Taxpayers Office": "मध्यमस्तरीय करदाता कार्यालय",
    "District Treasury and Controller Office": "कोष तथा लेखा नियन्त्रक कार्यालय",
    "Office under the Financial Comptroller General Office": "महालेखा नियन्त्रक कार्यालय मातहतको कार्यालय",
}
KIND_NOTE = {
    "Customs Office": "Customs offices at the borders, airports and dry port, from the Department of Customs.",
    "Inland Revenue Office": "Tax and taxpayer service offices, from the Inland Revenue Department. Each has a page of its own on the department's site.",
    "District Treasury and Controller Office": "They pay out government money in each district, from the Financial Comptroller General Office.",
}
# one heading for kinds that hold a single office
GROUP_OF = {"Large Taxpayers Office": "Inland Revenue Office", "Medium Level Taxpayers Office": "Inland Revenue Office"}
SEARCH = {
    "Customs Office": "customs bhansar भन्सार",
    "Inland Revenue Office": "inland revenue tax taxpayer service kar iro tso pan vat आन्तरिक राजस्व करदाता सेवा कर",
    "District Treasury and Controller Office": "treasury dtco kolenika कोलेनिका कोष लेखा",
}
NAME_EN = {
    "iro-large-taxpayers": "Large Taxpayers Office", "iro-medium-taxpayers": "Medium Level Taxpayers Office",
    "cus-tia": "Customs Office, Tribhuvan International Airport", "cus-pca": "Customs Post Clearance Audit Office",
    "cus-gautambuddha": "Customs Office, Gautam Buddha International Airport", "cus-pokhara": "Customs Office, Pokhara International Airport",
    "cus-chobhar": "Customs Office, Chobhar Dry Port",
    "fcgo-pension": "Pension Management Office", "fcgo-kumarichowk": "Kumarichowk and Central Recovery Office",
}
# the parent's newer list wins where the office's own page is plainly older: the officer it names already heads another office
KEEP_LISTED_HEAD = {"cus-mustang"}
DISTRICT = {"fcgo-pension": "Kathmandu", "fcgo-kumarichowk": "Kathmandu"}  # from the address on the office's own page
DROP_NAME_EN = {"iro-battisputali", "iro-baglung"}


def digits(s):
    return re.sub(r"\D", "", (s or "").translate(DEV))


def load(sub):
    out = {}
    for p in sorted(glob.glob(os.path.join(UNITS, sub, "*.jsonl"))):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                if sub == "read" and r["key"] in out and out[r["key"]]["opened"] and not r["opened"]:
                    continue
                out[r["key"]] = r
    return out


def role_of(post):
    roles = []
    t = post.lower()
    if "सूचना अधिकारी" in post or "सुचना अधिकारी" in post or "information officer" in t:
        roles.append("information_officer")
    if "प्रवक्ता" in post or "spokes" in t:
        roles.append("spokesperson")
    if "गुनासो" in post or "नोडल" in post or "grievance" in t or "complaint" in t:
        roles.append("grievance_officer")
    if re.search(r"कार्यालय प्रमुख|^(का\.?मु\.?|कामू|निमित्त|नि\.?)? ?प्रमुख|प्रमुख प्रशासकीय|प्रमुख प्रशासकिय|प्र\.भ\.|chief|office head", post) and "उप" not in post[:3]:
        roles.append("office_head")
    return roles


def person(p, extra=""):
    name, post, phone, email = [(x or "").strip() for x in p]
    if not re.sub(r"[.\-\s]", "", name) and not digits(phone):
        return []
    return [{"role": r, "role_as_written": post or extra, "name": name if re.sub(r"[.\-\s]", "", name) else "", "title": "", "phone": "" if phone in ("-", "—") else phone, "email": email}
            for r in role_of(post) or ([extra] if extra else [])]


def split_numbers(pairs):
    out = []
    for label, number in pairs:
        parts = re.split(r"\s*[/,#|]\s*(?=\+?[\d०-९(][\d०-९() -]{5,})", number or "")
        first = digits(parts[0])
        for i, n in enumerate(parts):
            d = digits(n)
            if i and len(d) in (6, 7) and re.match(r"^\+?[\d०-९]{2,3}[- ]", parts[0]):
                n = re.match(r"^(\+?[\d०-९]{2,3}[- ])", parts[0]).group(1) + n.strip()  # "021-512588/512717": the second number takes the same area code
            if d:
                out.append((label, n.strip()))
    return out


def raw(l, r, live):
    """One record in the shape base() reads, from the list row and the office's own page."""
    people, phones, emails, notes = [], [], [], []
    info = "सूचना अधिकारी"
    if live:
        for p in r["staff"]:
            people += person(p)
        phones = split_numbers(r["phones"])
        emails = list(r["emails"])
    from_list = []
    lh, li = l.get("listed_head"), l.get("listed_info")
    roles = {p["role"] for p in people}
    if lh and any(lh) and ("office_head" not in roles or l["key"] in KEEP_LISTED_HEAD):
        people = [p for p in people if p["role"] != "office_head"] + person(lh, "office_head")[:0]
        q = [(x or "").strip() for x in lh]
        people.append({"role": "office_head", "role_as_written": q[1] or "कार्यालय प्रमुख", "name": q[0], "title": "", "phone": q[2], "email": q[3]})
        from_list.append("office head")
    if li and any(li) and "information_officer" not in roles:
        q = [(x or "").strip() for x in li]
        if digits(q[2]) or re.sub(r"[.\-\s]", "", q[0]):
            people.append({"role": "information_officer", "role_as_written": info, "name": "" if q[0] in ("-", "") else q[0], "title": "", "phone": "" if q[2] == "-" else q[2].replace(" / -", ""), "email": q[3]})
            from_list.append("information officer")
    if not phones:
        phones = [(("" if "मो.नं" not in a else "मोबाइल"), b) for a, b in split_numbers(l.get("listed_phones") or [])]
        if phones and live:
            from_list.append("phone")
    if not emails:
        emails = [e.strip(" ,") for e in l.get("listed_emails") or []]
        if emails and live:
            from_list.append("email")
    seen, ph = set(), []
    good = [x for x in phones if len(digits(x[1])) != 9 or digits(x[1]).startswith("0")]
    if live and phones and not good and l.get("listed_phones"):  # the site writes its number one digit short: the parent's list has it whole
        phones, note_short = split_numbers(l["listed_phones"]), True
        from_list.append("phone")
    for a, b in phones:
        a = "" if re.fullmatch(r"(सम्पर्क जानकारी|सम्पर्क|सम्पर्क ठेगाना|फोन|फोन नं\.?|कार्यालय|कार्यालयको फोन|टेलिफोन|टेलिफोन नं\.?|Phone|PHONE|Telephone|Office|Contact|Phone Number)\s*:?", a or "") else a
        k = digits(b).lstrip("0")
        if k and k not in seen:
            seen.add(k)
            ph.append({"label": a, "number": b})
    toll = []
    if live:
        for a, b in r["toll_free"]:
            d = digits(b)
            if d.startswith(("1660", "1800", "1810")) or len(d) in (3, 4):
                toll.append({"label": a, "number": b})
    note = (r.get("note") or "").strip() if live else ""
    if live and from_list:
        s = " and ".join([", ".join(from_list[:-1]), from_list[-1]] if len(from_list) > 1 else from_list)
        note = (note + f" The {s} on this card {'comes' if len(from_list) == 1 else 'come'} from the parent office's list.").strip()
    return {
        "key": l["key"], "opened": True, "name_ne": l["name_ne"], "name_en": "", "province": "", "website": (r.get("final_url") or r["url"]) if live else l.get("website", ""),
        "address": (r["address"] if live else "") or l.get("address", ""), "phones": ph, "fax": r["fax"] if live else "", "toll_free": toll,
        "emails": [{"email": e} for e in dict.fromkeys(emails)], "people": people,
        "complaints": [{"label": a, "url": u} for a, u in (r["complaint_links"] if live else []) if re.match(r"https?://", u or "") and "gunaso.opmcm" not in u and "carousel-detail" not in u],
        "whatsapp": r["whatsapp"] if live else "", "viber": "",
        "social": {k: r[k] for k in ("facebook", "x", "youtube", "instagram", "tiktok") if r.get(k)} if live else {},
        "latest_date_seen": r["newest_date"] if live else "", "read_on": ((r.get("retrieved_at") or READ_DAY)[:10] if live else (l.get("retrieved_at") or READ_DAY)[:10]),
        "pages_read": [(r.get("final_url") or r["url"])] if live else [l["source"]],
    }, note


def english(key, kind, district):
    if key in NAME_EN:
        return NAME_EN[key]
    place = " ".join(w.capitalize() for w in key.split("-", 1)[1].split("-"))
    return f"{kind}, {place}"


def add_units(offices, changes, base, province_of):
    lists, reads = load("lists"), load("read")
    have = {o["id"] for o in offices}
    added = 0
    logos = []
    for key, l in lists.items():
        assert key not in have, key
        r = reads.get(key) or {}
        when = (r.get("retrieved_at") or READ_DAY)[:10]
        live = bool(r.get("opened")) and when >= OLDEST
        kind = l["kind"]
        group = GROUP_OF.get(kind, kind)
        rec, note = raw(l, r, live)
        o = base(rec, "district", group, english(key, kind, l.get("district", "")))
        o["name_en_source"] = "translation"
        site_en = (r.get("name_en") or "").strip() if live else ""
        if site_en and key not in DROP_NAME_EN and re.search(r"office", site_en, re.I) and len(site_en) < 90 and key not in NAME_EN:
            o["name_en"], o["name_en_source"] = site_en, "site"
        o["district"] = l.get("district", "") or DISTRICT.get(key, "")
        o["province"] = province_of.get(o["district"], "") or l.get("province", "")
        o["status"] = "live" if live else "listed"
        o["found_via"] = "listed on " + l["source"]
        o["note"] = (o["note"] + " " + note).strip()
        o["keywords"] = " ".join(x for x in (SEARCH.get(group, ""), l.get("parent", ""), (r.get("name_ne") or "") if live else "") if x)
        offices.append(o)
        added += 1
        if live and l.get("listed_head") and any(l["listed_head"]):
            pass
        if r.get("opened") and r.get("logo"):
            logos.append({"id": key, "logo": r["logo"], "page": r.get("final_url") or r["url"]})
    return added, logos


def group_names():
    return {k: [k, v] for k, v in KIND_NE.items() if k not in GROUP_OF}


def group_notes():
    return KIND_NOTE
