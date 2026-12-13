from datetime import timedelta
from decimal import Decimal
from django.conf import settings
from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from studio.models import Activity, IncomeCategory, Lesson, OtherIncome, Payment, Student
from studio.services import allocate_payment, ensure_categories

class Command(BaseCommand):
    help = "Create an isolated local demo account with fictional data. Disabled outside DEBUG."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="demo")
        parser.add_argument("--password", default="HolaDemo2026!")

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Demo accounts may only be created in local DEBUG mode.")
        if User.objects.filter(username=options["username"]).exists():
            self.stdout.write("Demo username already exists; no data or password changed.")
            return
        user = User.objects.create_user(username=options["username"], password=options["password"], first_name="Tereza")
        group, _ = Group.objects.get_or_create(name="Local demo")
        user.groups.add(group)
        ensure_categories(user)
        today = timezone.localdate()
        definitions = [
            ("Anna Novotná", "B1", 650, "Domluvit se přirozeně na cestách po Španělsku.", "Cestování, jídlo a každodenní situace.", "Připravit rozhovor v kavárně a cestovní deník."),
            ("Petr Dvořák", "A2", 600, "Zvládnout pracovní pobyt v Madridu.", "Praktická slovní zásoba a sebejistota v mluvení.", "Procvičit představení na pracovním setkání."),
            ("Klára Veselá", "B2", 700, "Připravit se na zkoušku DELE B2.", "Argumentace a psaný projev.", "Přinést krátký článek pro diskuzi."),
            ("Martin Černý", "A1", 550, "Získat pevné základy pro první cestu do Andalusie.", "Výslovnost, přítomný čas a základní konverzace.", "Objednávání v restauraci pomocí obrázků."),
            ("Lucie Malá", "B1", 650, "Rozmluvit se a udržet si pravidelný kontakt s jazykem.", "Příběhy a poslech běžné španělštiny.", "Krátká ukázka z podcastu."),
            ("David Svoboda", "A2", 600, "Zvládnout běžnou konverzaci s rodinou ve Španělsku.", "Minulé časy a mluvení bez dlouhého přemýšlení.", "Připravit vyprávění o víkendu."),
        ]
        topics = ["Pretérito perfecto · zážitky z cest", "En el restaurante · objednávání", "Konverzace: plány na víkend", "Ser × estar v každodenních situacích", "Poslech a slovní zásoba: la ciudad", "Minulé časy · vyprávění příběhu"]
        students = []
        for index, (name, level, price, goal, focus, ideas) in enumerate(definitions):
            student = Student.objects.create(owner=user, name=name, level=level, default_price=price, goal=goal,
                focus=focus, motivation="Radost z porozumění a možnost poznávat nové lidi.", ideas=ideas,
                notes="Ukázkový student pro vyzkoušení aplikace.", requirements="Praktické příklady a pravidelné opakování.")
            students.append(student)
            number = 0
            # Previous months plus the current month, always relative to today's date.
            start = today.replace(day=1)
            months = [start]
            for _ in range(5):
                start = (start - timedelta(days=1)).replace(day=1)
                months.append(start)
            for month_index, month in enumerate(reversed(months)):
                for day in [2 + index % 3, 8 + index % 3, 16 + index % 3, 23 + index % 3]:
                    lesson_date = month.replace(day=day)
                    if lesson_date > today:
                        continue
                    number += 1
                    lesson = Lesson.objects.create(owner=user, student=student, number=number, date=lesson_date,
                        price=price, duration=60, content=topics[(number + index) % len(topics)],
                        homework="Napsat 5 vět s novou slovní zásobou a zopakovat fráze z lekce.",
                        next_ideas=ideas, invoiced=lesson_date.month != today.month)
                    if lesson_date < today.replace(day=1) or index % 3 != 1:
                        amount = Decimal(price) if index != 2 or lesson_date < today.replace(day=1) else Decimal(price) / 2
                        payment = Payment.objects.create(owner=user, student=student, date=min(today, lesson_date + timedelta(days=1)), amount=amount)
                        allocate_payment(user, payment.pk, lesson_id=lesson.pk, amount=amount)
            Lesson.objects.create(owner=user, student=student, number=number+1, date=today+timedelta(days=index+1),
                status="planned", content=topics[index], price=price, next_ideas=ideas)
        Payment.objects.create(owner=user, student=students[0], date=today, amount=Decimal("1300"), notes="Záloha na dvě další lekce.")
        translation = OtherIncome.objects.create(owner=user, category=IncomeCategory.objects.get(owner=user, name="Překlady"),
            title="Překlad krátkého článku do španělštiny", customer="Ukázkový klient", date=today-timedelta(days=3), amount=1800,
            notes="Ukázková zakázka. Rozsah: 3 normostrany.", invoiced=True, invoice_reference="DEMO-2026-01")
        payment = Payment.objects.create(owner=user, payer="Ukázkový klient", date=today, amount=1800)
        allocate_payment(user, payment.pk, income_id=translation.pk, amount=1800)
        OtherIncome.objects.create(owner=user, category=IncomeCategory.objects.get(owner=user, name="Školení"),
            title="Workshop konverzačních aktivit", customer="Ukázková jazyková škola", date=today-timedelta(days=1), amount=2500)
        Activity.objects.filter(owner=user).delete()
        Activity.objects.create(owner=user, text="Vytvořen demo účet s ukázkovými studenty, lekcemi a platbami.")
        self.stdout.write(self.style.SUCCESS(f"Created local demo account '{user.username}'. All sample records are fictional."))
