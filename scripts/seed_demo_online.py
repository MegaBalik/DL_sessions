"""Create a separate fictional account through the application's normal forms.

No server credentials are needed. A private state file records completed writes;
an uncertain interrupted POST must be checked manually before continuing.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from html.parser import HTMLParser
from http.cookiejar import CookieJar
import json
from pathlib import Path
import re
import secrets
import urllib.error
import urllib.parse
import urllib.request
import uuid
from zoneinfo import ZoneInfo


STUDENTS = [
    ("Anna Novotná", "anna", "B1", 650, 60, 0, [2, 9, 16, 23], "Domluvit se během třítýdenní cesty po Andalusii.", "Cestování, objednávání a spontánní rozhovory."),
    ("Petr Dvořák", "petr", "A2", 700, 60, 0, [3, 10, 24], "Připravit se na pracovní pobyt v Madridu.", "Pracovní telefonáty a praktické situace na úřadech."),
    ("Klára Veselá", "klara", "B2", 850, 90, 1, [2, 9, 16, 23], "Složit zkoušku DELE B2 na jaře příštího roku.", "Argumentace, struktura eseje a poslech delších rozhovorů."),
    ("Martin Černý", "martin", "A1", 500, 45, 3, [4, 11, 18, 25], "Zvládnout základy pro první samostatnou cestu do Španělska.", "Výslovnost, přítomný čas a slovní zásoba na cestách."),
    ("Lucie Malá", "lucie", "B1", 650, 60, 0, [5, 19], "Udržet plynulou konverzaci a rozšířit slovní zásobu.", "Vyprávění zážitků a porozumění podcastům."),
    ("David Svoboda", "david", "A2", 600, 60, 0, [4, 11, 25], "Mluvit španělsky s rodinou při pravidelných návštěvách.", "Rodina, běžné situace a základní minulé časy."),
    ("Eva Králová", "eva", "C1", 900, 90, 2, [6, 20], "Zpřesnit profesionální španělštinu pro jednání s klienty.", "Formální styl, vyjednávání a přirozené idiomy."),
    ("Jakub Beneš", "jakub", "A0", 450, 45, 4, [3, 10, 17, 24], "Začít od nuly a zvládnout jednoduché představení.", "Abeceda, výslovnost a nejčastější každodenní fráze."),
    ("Tereza Holá", "tereza", "A2", 550, 60, 0, [7, 21], "Dokončit letní konverzační kurz před cestou do Valencie.", "Orientace ve městě a rozhovory v restauraci."),
]

TOPICS = {
    "A0": ["¡Hola! Pozdravy a představení", "Abeceda, hláskování a výslovnost", "Čísla a základní osobní údaje", "Ser: odkud jsem a co dělám", "Mi familia: rodina a přivlastňování", "Un café, por favor: první objednávka"],
    "A1": ["Přítomný čas pravidelných sloves", "Mi día: denní rutina", "Gustar: co mě baví", "Hay a estar: orientace ve městě", "En el mercado: nakupování", "Ir a + infinitiv: plány na víkend"],
    "A2": ["Pretérito perfecto: moje zkušenosti", "Pretérito indefinido: minulý víkend", "En el hotel: rezervace a požadavky", "Telefonický rozhovor a domluvení termínu", "Comparativos: porovnávání možností", "Imperfecto: dříve a dnes"],
    "B1": ["Vyprávění: indefinido a imperfecto", "Por a para v cestovatelských situacích", "Subjuntivo: přání a doporučení", "Poslech: život v současné Barceloně", "Vyjádření názoru a zdvořilý nesouhlas", "Ser a estar: změna významu přídavných jmen"],
    "B2": ["DELE B2: struktura argumentační eseje", "Subjuntivo a indicativo v souvětích", "Debata: udržitelný cestovní ruch", "Podmínkové věty a hypotézy", "DELE B2: práce s poslechovou úlohou", "Koherence textu a spojovací výrazy"],
    "C1": ["Jednání s klientem: argumenty a ústupky", "Formální korespondence a stylistická přesnost", "Idiomy a významové odstíny", "Prezentace výsledků a reakce na dotazy", "Poslech autentické odborné diskuze", "Shrnutí a parafráze složitějšího textu"],
}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class SelectParser(HTMLParser):
    def __init__(self, name):
        super().__init__()
        self.name, self.selected, self.value, self.options = name, False, None, {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "select":
            self.selected = attrs.get("name") == self.name
        elif self.selected and tag == "option":
            self.value = attrs.get("value")

    def handle_data(self, data):
        if self.selected and self.value:
            self.options[data.strip()] = self.value

    def handle_endtag(self, tag):
        if tag == "select":
            self.selected = False
        if tag == "option":
            self.value = None


class Seeder:
    def __init__(self, base, username, state_path, as_of):
        self.base, self.path = base.rstrip("/"), state_path
        if state_path.exists():
            self.state = json.loads(state_path.read_text(encoding="utf-8"))
            assert self.state["base"] == self.base and self.state["username"] == username
            if self.state.get("pending"):
                raise RuntimeError(f"Check the interrupted write before continuing: {self.state['pending']}")
        else:
            self.state = {"base": self.base, "username": username, "password": secrets.token_urlsafe(18),
                          "as_of": as_of.isoformat(), "done": {}, "registered": False}
            self.save()
        self.today = date.fromisoformat(self.state["as_of"])
        self.cookies = CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cookies), NoRedirect())

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".pending.json")
        temporary.write_text(json.dumps(self.state, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(self.path)

    def request(self, route, data=None):
        headers = {"User-Agent": "Sessions-Fictional-Demo-Setup/1.0", "Referer": self.base + route}
        if data is not None:
            csrf = next(c.value for c in self.cookies if c.name == "csrftoken")
            data = urllib.parse.urlencode({**data, "csrfmiddlewaretoken": csrf}).encode()
            headers.update({"Origin": self.base, "Content-Type": "application/x-www-form-urlencoded"})
        request = urllib.request.Request(self.base + route, data=data, headers=headers)
        try:
            response = self.opener.open(request, timeout=45)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            status, location, body = response.code, response.headers.get("Location", ""), response.read().decode("utf-8")
        return status, location, body

    def get(self, route):
        status, _, body = self.request(route)
        assert status == 200, (route, status)
        return body

    def write(self, key, route, data, expected):
        if key in self.state["done"]:
            return self.state["done"][key]
        self.state["pending"] = {"key": key, "route": route}
        self.save()
        status, location, body = self.request(route, data)
        if status != 302 or not re.fullmatch(expected, location):
            errors = re.findall(r'<(?:li|p)[^>]*>([^<>]+)</(?:li|p)>', body)
            raise RuntimeError(f"Write failed: {key}, status {status}, location {location}, messages {errors[-6:]}")
        self.state["done"][key] = location
        self.state.pop("pending", None)
        if key == "register":
            self.state["registered"] = True
        self.save()
        return location

    @staticmethod
    def record_id(location):
        return int(re.search(r"/(\d+)/$", location).group(1))

    def sign_in(self):
        if not self.state["registered"]:
            self.get("/registrace/")
            self.write("register", "/registrace/", {"username": self.state["username"], "first_name": "Tereza (demo)",
                       "password1": self.state["password"], "password2": self.state["password"]}, r"/studenti/novy/")
        else:
            self.get("/prihlaseni/")
            status, location, _ = self.request("/prihlaseni/", {"username": self.state["username"], "password": self.state["password"]})
            assert status == 302 and location == "/", "Could not sign in to this script's account"
        self.get("/")

    def payment(self, key, student, amount, when, notes, targets=(), method="bank", payer=""):
        location = self.write("pay:" + key, "/finance/platba/", {"student": student or "", "payer": payer,
                              "amount": amount, "date": when, "method": method, "notes": notes,
                              "submission_id": str(uuid.uuid5(uuid.NAMESPACE_URL, self.base + self.state["username"] + key))},
                              r"/finance/platby/\d+/")
        for kind, target_id, paid in targets:
            self.write(f"allocate:{key}:{kind}:{target_id}", location,
                       {"target": f"{kind}:{target_id}", "amount": paid, "submission_id": str(uuid.uuid5(uuid.NAMESPACE_URL, key + kind + str(target_id)))}, re.escape(location))
        return location

    def run(self):
        self.sign_in()
        months = [self.today.replace(day=1)]
        for _ in range(5):
            months.append((months[-1] - timedelta(days=1)).replace(day=1))
        months.reverse()
        current = months[-1]
        students, totals = {}, Counter()
        for index, (name, slug, level, price, duration, first_month, days, goal, focus) in enumerate(STUDENTS):
            location = self.write("student:" + slug, "/studenti/novy/", {
                "name": name, "email": f"{slug}@example.com", "language": "Španělština", "level": level,
                "default_price": price, "default_duration": duration, "goal": goal, "focus": focus,
                "motivation": "Pravidelná výuka a radost z větší jistoty při komunikaci.",
                "requirements": "Propojit konverzaci s krátkým vysvětlením gramatiky. Materiály předem.",
                "notes": "SMYŠLENÁ UKÁZKOVÁ DATA. Student ani uvedený kontakt nepředstavují skutečnou osobu.",
                "ideas": "Začít krátkým opakováním, navázat na domácí úkol a zakončit praktickým rozhovorem."}, r"/studenti/\d+/")
            student = students[slug] = self.record_id(location)
            history = defaultdict(list)
            lesson_number = 0
            for month_index, month in enumerate(months):
                if month_index < first_month or (slug == "tereza" and month_index >= 3):
                    continue
                for day in days:
                    when = month.replace(day=day)
                    if when > self.today or (month.month in (7, 8) and day > 20 and index % 3 == 0):
                        continue
                    lesson_number += 1
                    topic = TOPICS[level][(lesson_number - 1) % len(TOPICS[level])]
                    historical_price = price - 50 if month_index < 3 else price
                    payload = {"student": student, "date": when, "duration": duration, "price": historical_price, "status": "taught",
                               "content": topic + ". Krátké opakování, řízený rozhovor a procvičení na konkrétních situacích.",
                               "homework": "Připravit 6 vlastních vět k tématu, nahrát minutové shrnutí a zopakovat novou slovní zásobu.",
                               "next_ideas": TOPICS[level][lesson_number % len(TOPICS[level])]}
                    if month < current or slug in ("petr", "eva"):
                        payload.update(invoiced="on", invoice_reference=f"DEMO-{when:%Y%m}-{slug.upper()}")
                    lesson = self.record_id(self.write(f"lesson:{slug}:{when}", "/lekce/nova/", payload, r"/lekce/\d+/"))
                    history[month].append((lesson, historical_price, when))
                    totals["taught"] += 1
            for month, lessons in history.items():
                # Show one overdue October lesson and several current payment states.
                payable = lessons[:]
                if slug == "petr" and month == months[-2]:
                    payable = payable[:-1]
                if month == current and slug in ("petr", "lucie"):
                    payable = payable[:-1] if slug == "petr" else []
                if month == current and slug == "klara":
                    for offset, (lesson, amount, when) in enumerate(lessons):
                        if offset == 0:
                            for part, paid in enumerate((300, amount - 300)):
                                self.payment(f"klara-split-{part}", student, paid, min(self.today, when + timedelta(days=part + 1)),
                                             "Ukázka: jedna lekce uhrazená dvěma platbami.", [("lesson", lesson, paid)])
                        elif offset == 1:
                            self.payment("klara-partial", student, 400, self.today, "Ukázka částečné úhrady, doplatek zůstává otevřený.", [("lesson", lesson, 400)])
                    continue
                if payable:
                    targets = [("lesson", lesson, amount) for lesson, amount, _ in payable]
                    received = min(self.today, max(when for _, _, when in payable) + timedelta(days=2))
                    self.payment(f"monthly:{slug}:{month}", student, sum(x[1] for x in payable), received,
                                 f"Ukázková souhrnná úhrada za výuku {month:%m/%Y}.", targets, method="cash" if slug == "martin" else "bank")
            if slug != "tereza":
                for offset in (index + 1, index + 8):
                    when = self.today + timedelta(days=offset)
                    self.write(f"planned:{slug}:{when}", "/lekce/nova/", {"student": student, "date": when,
                               "duration": duration, "price": price, "status": "planned", "content": TOPICS[level][lesson_number % 6],
                               "next_ideas": "Navázat na poslední úkol, procvičit slabší místa a přidat krátký poslech."}, r"/lekce/\d+/")
                    totals["planned"] += 1
            if index < 3:
                when = months[-2].replace(day=14 + 2 * index)
                self.write(f"cancelled:{slug}", "/lekce/nova/", {"student": student, "date": when,
                           "duration": duration, "price": 0, "status": "cancelled", "content": "Termín po dohodě zrušen, bez storno poplatku."}, r"/lekce/\d+/")
                totals["cancelled"] += 1
            print(f"Připraven student {index + 1}/{len(STUDENTS)}: {name}", flush=True)

        form = SelectParser("category")
        form.feed(self.get("/finance/sluzba/"))
        services = [
            (months[0].replace(day=18), "Překlady", "Překlad krátkého článku", 1800, 1800, None),
            (months[1].replace(day=14), "Korektury", "Korektura prezentace ve španělštině", 900, 900, None),
            (months[2].replace(day=22), "Školení", "Workshop: konverzační aktivity", 3200, 3200, None),
            (months[3].replace(day=15), "Překlady", "Překlad produktových textů", 2500, 2500, None),
            (months[4].replace(day=21), "Kurzy", "DELE B2: zkouška nanečisto", 990, 990, "klara"),
            (self.today - timedelta(days=7), "Překlady", "Překlad informační brožury", 2100, 2100, None),
            (self.today - timedelta(days=4), "Školení", "Workshop španělštiny pro cestovatele", 2800, 1400, None),
            (self.today - timedelta(days=1), "Korektury", "Korektura motivačního dopisu", 750, 0, None),
        ]
        for index, (when, category, title, amount, paid, student_slug) in enumerate(services):
            student = students.get(student_slug, "")
            customer = "Ukázkový klient – projekt Sol" if not student else "Klára Veselá (ukázka)"
            location = self.write(f"service:{index}", "/finance/sluzba/", {"title": title, "category": form.options[category],
                                  "customer": customer, "student": student, "date": when, "amount": amount,
                                  "notes": "SMYŠLENÁ UKÁZKOVÁ ZAKÁZKA pro ověření dalších příjmů.", "invoiced": "on",
                                  "invoice_reference": f"DEMO-S-{when:%Y%m}-{index + 1:02d}"}, r"/finance/sluzby/\d+/")
            if paid:
                self.payment(f"service:{index}", student, paid, min(self.today, when + timedelta(days=2)),
                             "Ukázková úhrada za další službu.", [("income", self.record_id(location), paid)], payer=customer)
        for slug, amount in (("anna", 1300), ("david", 1200)):
            self.payment("advance:" + slug, students[slug], amount, self.today,
                         "Ukázková záloha na další dvě lekce; zatím nepřiřazená.")
        mistaken = self.payment("void-example", students["petr"], 700, self.today, "Ukázka omylem evidované platby – následně stornováno.")
        self.write("void-example", mistaken + "storno/", {}, re.escape(mistaken))
        self.write("archive:tereza", f"/studenti/{students['tereza']}/archiv/", {}, rf"/studenti/{students['tereza']}/")
        totals.update(students=len(students), archived=1, services=len(services),
                      payments=sum(key.startswith("pay:") for key in self.state["done"]),
                      allocations=sum(key.startswith("allocate:") for key in self.state["done"]))
        self.state["summary"] = dict(totals)
        self.state["complete"] = True
        self.save()
        print(json.dumps({"username": self.state["username"], "summary": dict(totals)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="https://sessions.rb-now.cz")
    parser.add_argument("--username", default="demo")
    parser.add_argument("--state", type=Path, default=Path("tmp/demo-online/state.json"))
    args = parser.parse_args()
    if not args.base_url.startswith("https://"):
        parser.error("Use HTTPS for the target instance.")
    Seeder(args.base_url, args.username, args.state, datetime.now(ZoneInfo("Europe/Prague")).date()).run()
