import secrets
from datetime import time, timedelta
from uuid import uuid4

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from book.accounts import initialize
from book.ledger import assign
from book.models import Category, Lesson, Payment, Service, Student, Tutor

LESSONS = [
    (
        "Jana vyprávěla o cestě do Sevilly. Na příběhu z nádraží jsme si ukázali, kdy použít indefinido a kdy imperfecto.",
        "Napsat krátkou pohlednici ze Sevilly. Co se tam přihodilo?",
        "Začít pohlednicí a zopakovat dvojici fui a era.",
    ),
    (
        "Jak se zeptat na cestu, koupit jízdenku a domluvit se při zpoždění vlaku. Hráli jsme scénky u pokladny.",
        "Učebnice, strana 35, cvičení 4–6.",
        "Navázat vyprávěním o cestě vlakem. Minulé časy v praxi.",
    ),
    (
        "Plánování výletu po Andalusii. Společně jsme sestavili itinerář a porovnali ceny ubytování.",
        "Vybrat dva hotely a porovnat je.",
        "Rezervace jízdenek.",
    ),
    (
        "Poslech krátké zprávy z rádia. Procvičili jsme především číslovky a výslovnost měst.",
        "Nahrát krátkou předpověď počasí.",
        "Rozdíl mezi hay a está.",
    ),
    (
        "Konverzace v restauraci. Objednávání, zdvořilá žádost a placení.",
        "Připravit vlastní jídelní lístek.",
        "Zopakovat nepravidelná slovesa.",
    ),
    (
        "Popis pracovního dne a domluva termínu po telefonu.",
        "Pět vět se zvratnými slovesy.",
        "Dny v týdnu a hodiny.",
    ),
    (
        "Čtení krátkého příběhu o stěhování do Madridu. Popis bytu a okolí.",
        "Popsat cestu z domova do školy.",
        "Předložky místa.",
    ),
    (
        "Představování, rodina a zájmy. Procvičování otázek s quién a dónde.",
        "",
        "Přinést fotografii rodiny.",
    ),
]
PEOPLE = [
    ("Jana Nováková", "B1", 600, 60, "Domluvit se na cestách po Španělsku."),
    ("Adam Doležal", "A2", 500, 45, "Zvládnout pobyt v hostitelské rodině."),
    ("Barbora Králová", "B2", 750, 60, "Připravit se na zkoušku DELE B2."),
    ("David Marek", "A1", 600, 60, "Objednat si v restauraci a zeptat se na cestu."),
    ("Eliška Veselá", "C1", 900, 75, "Vést obchodní jednání."),
    ("Filip Malý", "A2", 600, 60, "Získat jistotu v běžné konverzaci."),
    ("Klára Černá", "B1", 650, 60, "Zvládnout studijní pobyt v Granadě."),
    ("Lucie Martínková", "A0", 600, 60, "Začít se španělštinou od základů."),
    ("Tomáš Horák", "B2", 800, 90, "Připravit se na práci v zahraničí."),
    ("Zuzana Svobodová", "B1", 600, 60, "Číst povídky v originále."),
]


class Command(BaseCommand):
    help = "Založí nový místní ukázkový účet se smyšlenými daty."

    @transaction.atomic
    def handle(self, *args, **kwargs):
        if not settings.DEBUG:
            raise CommandError("Pouze pro místní vývoj.")
        email = "demo@example.com"
        if Tutor.objects.filter(email=email).exists():
            self.stdout.write("Ukázkový účet již existuje. Žádné změny.")
            return
        password = secrets.token_urlsafe(14)
        user = Tutor.objects.create_user(
            email, password, verified=True, first_name="Radka", last_name="Veselá"
        )
        initialize(user)
        today = timezone.localdate()

        def payment(person, day, amount, items, method="bank", note=""):
            p = Payment.objects.create(
                owner=user,
                student=person,
                amount=amount,
                date=day,
                method=method,
                notes=note,
                payer="" if person else items[0].customer or str(items[0]),
            )
            for item in items:
                assign(p, item, uuid4())

        people = []
        for i, (name, level, price, duration, goal) in enumerate(PEOPLE):
            s = Student.objects.create(
                owner=user,
                name=name,
                level=level,
                default_price=price,
                default_duration=duration,
                goal=goal,
                active=i != 9,
                email=f"student{i + 1}@example.com",
                notes="Lépe se učí na příkladech z praxe.",
            )
            people.append(s)
            for j in range([12, 36, 26, 6, 16, 21, 32, 0, 9, 24][i]):
                day = today - timedelta(
                    days=(1 if i == 0 else 40 if i == 9 else i % 6)
                    + 7 * j
                    + (j // 5 if i else 0) * 7
                )
                content, hw, nxt = LESSONS[(j + i) % len(LESSONS)]
                if i and (j + i) % 8 == 0:
                    content = (
                        "Vyprávění o cestě do Sevilly. Indefinido a imperfecto v krátkém příběhu."
                    )
                n = price if (i, j) != (3, 5) else 0
                lesson = Lesson.objects.create(
                    owner=user,
                    student=s,
                    date=day,
                    start=time(16, 30) if i % 2 else None,
                    duration=duration,
                    price=n,
                    content=content,
                    homework=hw,
                    next_time=nxt,
                )
                if not n or (i in (1, 4, 9) and j < 2):
                    continue
                if i == 0 and j < 2:
                    payment(s, day, n, [], "cash" if j == 0 else "bank")
                elif (i, j) == (5, 0):
                    payment(s, day, 400, [], "cash")
                elif (i, j) == (2, 0):
                    payment(s, day, 2400, [lesson], note="Záloha na další lekce")
                else:
                    payment(s, day, n, [lesson], "bank" if j % 3 else "cash")
        payment(people[1], today, 400, [], note="Záloha")
        for i, (category, customer, price, description, days) in enumerate(
            [
                ("Překlad", "Studio Palma", 1800, "Text k výstavě v Barceloně", 1),
                ("Storno", people[1], 250, "Pozdní zrušení lekce", 3),
                ("Korektura", people[0], 450, "Motivační dopis", 5),
                ("Tlumočení", "Galerie Jih", 3500, "Vernisáž", 8),
                ("Školení", "Jazykový klub", 4500, "Výuka s podcasty", 31),
                ("Překlad", "Knihovna", 2000, "Pozvánka na čtení", 75),
            ]
        ):
            s = customer if isinstance(customer, Student) else None
            service = Service.objects.create(
                owner=user,
                student=s,
                customer="" if s else customer,
                category=Category.objects.get(owner=user, name=category),
                price=price,
                description=description,
                date=today - timedelta(days=days),
            )
            if i >= 2:
                payment(s, service.date, price, [service], "" if i == 2 else "bank")
        (settings.BASE_DIR / "demo-access.txt").write_text(
            email + "\n" + password + "\n", encoding="utf-8"
        )
        self.stdout.write("Ukázková data vytvořena. Přístup najdete v demo-access.txt.")
