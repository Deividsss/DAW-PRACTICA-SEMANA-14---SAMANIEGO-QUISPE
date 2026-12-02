from decimal import Decimal

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import viewsets

from .models import Product
from .serializers import ProductSerializer


def dashboard(request):
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "delete":
            product = get_object_or_404(Product, pk=request.POST.get("product_id"))
            product.delete()
            messages.success(request, "Producto eliminado.")
            return redirect("dashboard")

        if action in {"create", "update"}:
            instance = None
            if action == "update":
                instance = get_object_or_404(
                    Product, pk=request.POST.get("product_id")
                )

            serializer = ProductSerializer(instance=instance, data=request.POST)
            if serializer.is_valid():
                serializer.save()
                message = (
                    "Producto creado."
                    if action == "create"
                    else "Producto actualizado."
                )
                messages.success(request, message)
                return redirect("dashboard")

            for errors in serializer.errors.values():
                messages.error(request, " ".join(str(error) for error in errors))
        else:
            messages.error(request, "No se reconoció la acción solicitada.")
            return redirect("dashboard")

    products = list(Product.objects.all())
    inventory_value = sum(
        (product.precio * product.stock for product in products),
        Decimal("0.00"),
    )
    return render(
        request,
        "api/dashboard.html",
        {
            "products": products,
            "product_count": len(products),
            "out_of_stock_count": sum(
                product.stock == 0 for product in products
            ),
            "inventory_value": inventory_value,
        },
    )


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
