from django.core.management.base import BaseCommand

from api.models import Product

DATOS = [
    ("Laptop Lenovo IdeaPad", "2599.90", 12, "Computo"),
    ("Mouse inalambrico Logitech", "59.90", 80, "Accesorios"),
    ("Teclado mecanico Redragon", "189.00", 35, "Accesorios"),
    ("Monitor 24 pulgadas LG", "649.00", 20, "Computo"),
]


class Command(BaseCommand):
    help = "Carga productos de ejemplo (solo si la tabla esta vacia)."

    def handle(self, *args, **options):
        if Product.objects.exists():
            self.stdout.write("Ya existen productos, no se agrega nada.")
            return
        Product.objects.bulk_create(
            [Product(nombre=n, precio=p, stock=s, categoria=c) for n, p, s, c in DATOS]
        )
        self.stdout.write(self.style.SUCCESS(f"{len(DATOS)} productos creados."))
