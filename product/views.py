from django.contrib import messages
#from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
#from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.db.models import Q
from django.urls import reverse

#from business.models import BusinessMembership
#from business.services import get_active_membership
#from authorization.permissions import Permission
#from authorization.services import get_module_permissions, check_user_access_permission
from .services import get_products_for_business, delete_category_for_business, delete_product_for_business, get_categories_for_business, get_units_of_measure
from .forms import CategoryForm, ProductForm, UnitOfMeasureForm
from .models import Category, Product, UnitOfMeasure
from .base_view import ProductBaseView


class ProductListView(ProductBaseView):

    def get(self, request):

        self.check_permission("view")

        products = get_products_for_business(
            self.membership
        )

        return self.render_page(
            "products/view_products.html",
            "products/parts/view_products_content.html",
            products=products
        )
    

class ProductAddView(ProductBaseView):

    def render_form(self, form):

        categories = Category.objects.filter(
            business=self.business,
            is_active=True
        ).order_by("name")

        units = UnitOfMeasure.objects.all().order_by("name")

        products = get_products_for_business(
            self.membership
        )

        return self.render_page(
            "products/add_products.html",
            "products/parts/add_products_content.html",
            form=form,
            products=products,
            categories=categories,
            units=units
        )

    def get(self, request):

        self.check_permission("add")

        form = ProductForm(business=self.business)

        return self.render_form(form)

    def post(self, request):

        self.check_permission("add")

        form = ProductForm(
            request.POST,
            request.FILES,
            business=self.business
        )

        if form.is_valid():

            product = form.save(commit=False)

            product.business = self.business

            product.save()

            messages.success(
                request,
                f"{product.name} was successfully saved."
            )

            return redirect("product:view_products")

        messages.error(
            request,
            "Unable to save product. Check the details."
        )

        return self.render_form(form)
    


class ProductEditView(ProductBaseView):

    def get_product(self, product_id):

        return get_object_or_404(
            Product,
            id=product_id,
            business=self.business
        )

    def render_form(self, form, product):

        categories = Category.objects.filter(
            business=self.business
        ).order_by("name")

        units = UnitOfMeasure.objects.all().order_by("name")

        return self.render_page(
            "products/edit_products.html",
            "products/parts/edit_products_content.html",

            form=form,
            product=product,
            categories=categories,
            units=units,

            selected_category_id=str(product.category_id),

            selected_unit_id=str(
                product.Unit_Of_Measure_id
            ),

            can_edit=self.user_permissions.get("edit", False),

            is_edit=True
        )

    def get(self, request, product_id):

        self.check_permission("view")

        product = self.get_product(product_id)

        form = ProductForm(
            instance=product,
            business=self.business
        )

        return self.render_form(form, product)

    def post(self, request, product_id):

        self.check_permission("view")
        self.check_permission("edit")
        self.check_permission("add")

        product = self.get_product(product_id)

        form = ProductForm(
            request.POST,
            request.FILES,
            instance=product,
            business=self.business,
        )
        #print(request.FILES)
        
        if form.is_valid():
           # print(request.FILES)

            updated_product = form.save(commit=False)

            updated_product.business = self.business

            updated_product.save()

            messages.success(
                request,
                f"{updated_product.name} was updated successfully."
            )

            return redirect("product:view_products")

        return self.render_form(form, product)


class ProductDeleteView(ProductBaseView):

    def post(self, request, product_id):

        self.check_permission("delete")

        product = delete_product_for_business(
            self.membership,
            product_id
        )

        messages.success(
            request,
            f"{product.name} was successfully deactivated."
        )

        return redirect("product:view_products")


class ProductSearchView(ProductBaseView):

    def get(self, request):

        self.check_permission("view")
        self.check_permission("search")

        search_query = request.GET.get(
            "search_products", ""
        ).strip()

        products = get_products_for_business(
            self.membership
        )

        products = products.filter(
            Q(name__icontains=search_query) |
            Q(sku__icontains=search_query)
        )

        return self.render_page(
            "products/view_products.html",
            "products/parts/view_products_content.html",

            products=products,
            search_query=search_query
        )


class ProductAutocompleteView(ProductBaseView):

    def get(self, request):

        self.check_permission("view")
        self.check_permission("search")

        search_query = request.GET.get("q", "").strip()

        if len(search_query) < 2:

            return JsonResponse({
                "products": []
            })

        products = get_products_for_business(
            self.membership
        )

        products = products.filter(
            Q(name__icontains=search_query) |
            Q(sku__icontains=search_query)
        )[:10]

        suggestions = [
            {
                "id": str(product.id),
                "name": product.name,
                "sku": product.sku,
                "selling_price": product.selling_price,
                "url": reverse(
                    "product:edit_products",
                    args=[product.id]
                )
            }

            for product in products
        ]

        return JsonResponse({
            "products": suggestions
        })


class CategoryListView(ProductBaseView):

    def get(self, request):

        self.check_permission("view")

        categories = get_categories_for_business(
            self.membership
        )

        search_query = request.GET.get("q", "").strip()

        if search_query:

            self.check_permission("search")

            categories = categories.filter(
                name__icontains=search_query
            )

        return self.render_page(
            "products/view_categories.html",
            "products/parts/view_categories_content.html",

            categories=categories,
            search_query=search_query
        )

class CategoryAddView(ProductBaseView):

    def post(self, request):

        self.check_permission("add")

        form = CategoryForm(
            request.POST,
            business=self.business
        )

        if form.is_valid():

            try:

                with transaction.atomic():
                    category = form.save()

            except IntegrityError:

                return JsonResponse({
                    "success": False,
                    "error": "Unable to save category. It may already exist."
                }, status=400)

            return JsonResponse({
                "success": True,
                "id": str(category.id),
                "name": category.name
            }, status=201)

        return JsonResponse({
            "success": False,
            "error": " ".join(
                error
                for errors in form.errors.values()
                for error in errors
            )
        }, status=400)


class CategoryEditView(ProductBaseView):

    def get_category(self, category_id):

        return get_object_or_404(
            Category,
            id=category_id,
            business=self.business
        )

    def render_form(self, form, category):

        return self.render_page(
            "products/edit_categories.html",
            "products/parts/edit_categories_content.html",

            form=form,
            category=category
        )

    def get(self, request, category_id):

        self.check_permission("edit")

        category = self.get_category(category_id)

        form = CategoryForm(
            instance=category,
            business=self.business
        )

        return self.render_form(form, category)

    def post(self, request, category_id):

        self.check_permission("edit")

        category = self.get_category(category_id)

        form = CategoryForm(
            request.POST,
            instance=category,
            business=self.business
        )

        if form.is_valid():

            try:

                with transaction.atomic():
                    category = form.save()

            except IntegrityError:

                form.add_error(
                    "name",
                    "Unable to save category. It may already exist."
                )

            else:

                messages.success(
                    request,
                    f"{category.name} was successfully updated."
                )

                return redirect("product:view_categories")

        return self.render_form(form, category)


class CategoryDeleteView(ProductBaseView):

    def post(self, request, category_id):

        self.check_permission("delete")

        category = get_object_or_404(
            Category,
            id=category_id,
            business=self.business,
            is_active=True
        )

        if category.product_category.filter(
            is_active=True
        ).exists():

            messages.error(
                request,
                "This category cannot be deactivated because "
                "it contains active products."
            )

            return redirect("product:view_categories")

        category = delete_category_for_business(
            self.membership,
            category_id
        )

        messages.success(
            request,
            f"{category.name} was successfully deactivated."
        )

        return redirect("product:view_categories")


class UnitOfMeasureListView(ProductBaseView):

    def get(self, request):

        self.check_permission("view")

        units = get_units_of_measure(
            self.membership
        )

        search_query = request.GET.get("q", "").strip()

        if search_query:

            self.check_permission("search")

            units = units.filter(
                Q(name__icontains=search_query) |
                Q(code__icontains=search_query) |
                Q(dimension__icontains=search_query)
            )

        return self.render_page(
            "products/view_uom.html",
            "products/parts/view_uom_content.html",

            units=units,
            search_query=search_query
        )


class UnitOfMeasureCreateView(ProductBaseView):

    def post(self, request):

        self.check_permission("add")

        form = UnitOfMeasureForm(request.POST)

        if form.is_valid():

            try:

                with transaction.atomic():
                    unit = form.save()

            except IntegrityError:

                return JsonResponse({
                    "success": False,
                    "error": "Unable to save unit. The code may already exist."
                }, status=400)

            return JsonResponse({
                "success": True,
                "id": str(unit.id),
                "name": unit.name
            }, status=201)

        return JsonResponse({
            "success": False,
            "error": " ".join(
                error
                for errors in form.errors.values()
                for error in errors
            )
        }, status=400)

class UnitOfMeasureEditView(ProductBaseView):

    def get_unit(self, uom_id):

        return get_object_or_404(
            UnitOfMeasure,
            id=uom_id
        )

    def render_form(self, form, unit):

        return self.render_page(
            "products/edit_uom.html",
            "products/parts/edit_uom_content.html",
            form=form,
            unit=unit
        )

    def get(self, request, uom_id):

        self.check_permission("edit")

        unit = self.get_unit(uom_id)

        form = UnitOfMeasureForm(instance=unit)

        return self.render_form(form, unit)

    def post(self, request, uom_id):

        self.check_permission("edit")

        unit = self.get_unit(uom_id)

        form = UnitOfMeasureForm(
            request.POST,
            instance=unit
        )

        if form.is_valid():

            try:

                with transaction.atomic():
                    unit = form.save()

            except IntegrityError:

                form.add_error(
                    "code",
                    "Unable to save unit. The code may already exist."
                )

            else:

                messages.success(
                    request,
                    f"{unit.name} was successfully updated."
                )

                return redirect("product:view_uom")

        return self.render_form(form, unit)


class UnitOfMeasureDeleteView(ProductBaseView):

    def post(self, request, uom_id):

        self.check_permission("delete")

        unit = get_object_or_404(
            UnitOfMeasure,
            id=uom_id
        )

        if unit.uom.exists():

            messages.error(
                request,
                "This unit of measurement cannot be deleted "
                "because it is used by products."
            )

            return redirect("product:view_uom")

        try:

            with transaction.atomic():
                unit.delete()

        except ProtectedError:

            messages.error(
                request,
                "This unit of measurement cannot be deleted "
                "because it is used by products."
            )

        else:

            messages.success(
                request,
                f"{unit.name} was successfully deleted."
            )

        return redirect("product:view_uom")






'''

@login_required
def view_products(request):


    membership = get_active_membership(request)
    
    products = get_products_for_business(membership) #implement in services.py

    user_permissions = get_module_permissions(membership, "PRODUCT")
    
    from dashboard.services import get_dashboard_menu_permissions
        
    menu_permissions = get_dashboard_menu_permissions(membership)
    
    context = {
        "products": products,
        "membership": membership,
        "business": membership.business,
        "permissions": user_permissions | menu_permissions
    }
    #print("userP:", user_permissions)

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        template = "products/parts/view_products_content.html"
    else:
        template = "products/view_products.html"

    return render(request, template, context)


@login_required
def add_products(request):
    error_message = ""
    membership = get_active_membership(request)
    business = membership.business

    if(request.method=="POST"):

        if (not check_user_access_permission(membership, "PRODUCT_ADD")):
            raise PermissionDenied

        form = ProductForm(request.POST, business=business)

        if(form.is_valid()):
            product = form.save(commit=False)
            product.business = business
            product.save()
            error_message= "Product saved Successfully"
            print("SUCCESS: Product saved:", product.name)
            messages.success(
                    request,
                    f"{product.name} was successfully saved."
                )
            return redirect("product:view_products")

        else:
            error_message= "Error: Could not save product"
            print("FORM VALIDATION ERRORS:", form.errors.as_json())
            messages.error(
                request,
                f"error saving, check {product.name} details and try again"
            )
            return redirect("product:add_products")
    
    products = get_products_for_business(membership)
    user_permissions = get_module_permissions(membership, "PRODUCT")

    from dashboard.services import get_dashboard_menu_permissions
    
    menu_permissions = get_dashboard_menu_permissions(membership)

    from .models import Category, UnitOfMeasure
    categories = Category.objects.filter(business=business, is_active=True).order_by("name")
    uom = UnitOfMeasure.objects.all().order_by("name")
    
    context = {
        "units": uom,
        "categories":categories,
        "products": products,
        "membership": membership,
        "business": membership.business,
        "permissions": user_permissions | menu_permissions,
        "error_message": error_message
    }
    #print("userP:", user_permissions)

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        template = "products/parts/add_products_content.html"
    else:
        template = "products/add_products.html"

    return render(request, template, context)
    


def search_products(request):

    search_query= request.GET.get("search_products", "").strip()

    membership = get_active_membership(request)
    
    products = get_products_for_business(membership) #implement in services.py

    user_permissions = get_module_permissions(membership, "PRODUCT")

    if(not user_permissions['search']):
        raise PermissionDenied
    
    else:

        #products = products.filter(name__icontains=search_query)
        products = products.filter(
            Q(name__icontains=search_query) | 
            Q(sku__icontains=search_query)
        )
        from dashboard.services import get_dashboard_menu_permissions

        menu_permissions = get_dashboard_menu_permissions(membership)
        context = {
            "products": products,
            "membership": membership,
            "business": membership.business,
            "permissions": user_permissions | menu_permissions
            #"menu_permissions": menu_permissions
        }
        print("menu_Perms:", menu_permissions)
        print("searched_returned:", products)

        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            template = "products/parts/view_products_content.html"
        else:
            template = "products/view_products.html"

        return render(request, template, context)



@login_required
def edit_products(request, product_id):

    membership = get_active_membership(request)

    user_permissions = get_module_permissions(
        membership, "PRODUCT"
    )

    # User must be allowed to view product details
    if not user_permissions.get("view", False):
        raise PermissionDenied

    # Only retrieve the product belonging to this business
    product = get_object_or_404(
        Product,
        id=product_id,
        business=membership.business
    )

    can_edit = user_permissions.get("edit", False)

    if request.method == "POST":

        if not can_edit:
            raise PermissionDenied

        form = ProductForm(
            request.POST,
            instance=product
        )

        if form.is_valid():

            updated_product = form.save(commit=False)

            # Preserve the product's business
            updated_product.business = membership.business

            updated_product.save()

            messages.success(
                request,
                f"{updated_product.name} was updated successfully."
            )

            return redirect("product:view_products")

    else:
        form = ProductForm(instance=product)

    from .models import Category, UnitOfMeasure
    categories = Category.objects.all()
    uom = UnitOfMeasure.objects.all()

    from dashboard.services import get_dashboard_menu_permissions
        
    menu_permissions = get_dashboard_menu_permissions(membership)


    context = {
        "form": form,
        "product": product,
        "categories": categories,
        "units": uom,
        "selected_category_id": str(product.category_id),
        "selected_unit_id": str(product.Unit_Of_Measure_id),
        "membership": membership,
        "business": membership.business,
        "permissions": user_permissions | menu_permissions,
        "can_edit": can_edit,
        "is_edit": True,
    }

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        template = "products/parts/edit_products_content.html"
    else:
        template = "products/edit_products.html"

    return render(request, template, context)



@login_required
@require_POST
def delete_products(request, product_id):

    # Get the user's active business membership.
    membership = get_active_membership(request)
    from .services import delete_product_for_business
    # Call the service function.
    product = delete_product_for_business(membership, product_id)

    messages.success(
        request,
        f"{product.name} was successfully deactivated."
    )

    return redirect("product:view_products")


from django.urls import reverse

@login_required
def search_auto_complete(request):

    membership = get_active_membership(request)

    user_permissions = get_module_permissions(membership, "PRODUCT")

    if not user_permissions["search"]:
        raise PermissionDenied

    search_query = request.GET.get("q", "").strip()

    if len(search_query) < 2:
        return JsonResponse({"products": []})

    products = get_products_for_business(membership)

    products = products.filter(
        Q(name__icontains=search_query) |
        Q(sku__icontains=search_query)
    )[:10]

    suggestions = [
        {
            "id": str(product.id),
            "name": product.name,
            "sku": product.sku,
            "selling_price": product.selling_price,
            "url": reverse(
                "product:edit_products",
                args=[product.id]
            )
        }
        for product in products
    ]

    return JsonResponse({
        "products": suggestions
    })


@login_required
@require_POST
def add_category(request):

    membership = get_active_membership(request)

    user_permissions = get_module_permissions(
        membership, "PRODUCT"
    )

    if not user_permissions["add"]:
        raise PermissionDenied

    form = CategoryForm(
        request.POST,
        business=membership.business
    )

    if form.is_valid():

        try:

            with transaction.atomic():
                category = form.save()

        except IntegrityError:

            return JsonResponse({
                "success": False,
                "error": "Unable to save category. It may already exist."
            }, status=400)

        return JsonResponse({
            "success": True,
            "id": str(category.id),
            "name": category.name
        }, status=201)

    return JsonResponse({
        "success": False,
        "error": " ".join(
            error
            for errors in form.errors.values()
            for error in errors
        )
    }, status=400)


@login_required
@require_POST
def add_uom(request):

    membership = get_active_membership(request)

    user_permissions = get_module_permissions(
        membership, "PRODUCT"
    )

    if not user_permissions["add"]:
        raise PermissionDenied

    form = UnitOfMeasureForm(request.POST)

    if form.is_valid():

        try:

            with transaction.atomic():
                unit = form.save()

        except IntegrityError:

            return JsonResponse({
                "success": False,
                "error": "Unable to save unit. The code may already exist."
            }, status=400)

        return JsonResponse({
            "success": True,
            "id": str(unit.id),
            "name": unit.name
        }, status=201)

    return JsonResponse({
        "success": False,
        "error": " ".join(
            error
            for errors in form.errors.values()
            for error in errors
        )
    }, status=400)


from .services import get_categories_for_business


@login_required
def view_categories(request):

    membership = get_active_membership(request)

    user_permissions = get_module_permissions(
        membership, "PRODUCT"
    )

    if not user_permissions["view"]:
        raise PermissionDenied

    categories = get_categories_for_business(membership)

    search_query = request.GET.get("q", "").strip()

    if search_query:

        if not user_permissions["search"]:
            raise PermissionDenied

        categories = categories.filter(
            name__icontains=search_query
        )

    from dashboard.services import get_dashboard_menu_permissions

    menu_permissions = get_dashboard_menu_permissions(
        membership
    )

    context = {
        "categories": categories,
        "membership": membership,
        "business": membership.business,
        "search_query": search_query,
        "permissions": user_permissions | menu_permissions
    }

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":

        template = "products/parts/view_categories_content.html"

    else:

        template = "products/view_categories.html"

    return render(request, template, context)


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import IntegrityError, transaction

from .models import Category
from .forms import CategoryForm


@login_required
def edit_category(request, category_id):

    membership = get_active_membership(request)

    user_permissions = get_module_permissions(
        membership, "PRODUCT"
    )

    if not user_permissions["edit"]:
        raise PermissionDenied

    # Retrieve category belonging to the current business
    category = get_object_or_404(
        Category,
        id=category_id,
        business=membership.business
    )

    if request.method == "POST":

        form = CategoryForm(
            request.POST,
            instance=category,
            business=membership.business
        )

        if form.is_valid():

            try:

                with transaction.atomic():
                    category = form.save()

            except IntegrityError:

                form.add_error(
                    "name",
                    "Unable to save category. It may already exist."
                )

            else:

                messages.success(
                    request,
                    f"{category.name} was successfully updated."
                )

                return redirect("product:view_categories")

    else:

        form = CategoryForm(
            instance=category,
            business=membership.business
        )

    from dashboard.services import get_dashboard_menu_permissions

    menu_permissions = get_dashboard_menu_permissions(
        membership
    )

    context = {
        "form": form,
        "category": category,
        "membership": membership,
        "business": membership.business,
        "permissions": user_permissions | menu_permissions
    }

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":

        template = "products/parts/edit_categories_content.html"

    else:

        template = "products/edit_categories.html"

    return render(request, template, context)


@login_required
@require_POST
def delete_category(request, category_id):

    # Get the user's active business membership.
    membership = get_active_membership(request)
    

    category = get_object_or_404(Category,id=category_id,business=membership.business, is_active=True)

    if category.product_category.filter(is_active=True).exists():

        messages.error(
            request,
            f"This category cannot be deactivated because "
            "it contains active products."
        )

        return redirect("product:view_categories")
    
    from .services import delete_category_for_business
    category = delete_category_for_business(membership, category_id)

    messages.success(
        request,
        f"{category.name} was successfully deactivated."
    )

    return redirect("product:view_categories")



@login_required
def view_uom(request):

    membership = get_active_membership(request)

    user_permissions = get_module_permissions(
        membership, "PRODUCT"
    )

    if not user_permissions["view"]:
        raise PermissionDenied

    from .services import get_units_of_measure
    units = get_units_of_measure(membership)

    search_query = request.GET.get("q", "").strip()

    if search_query:

        if not user_permissions["search"]:
            raise PermissionDenied

        units = units.filter(
            Q(name__icontains=search_query) |
            Q(code__icontains=search_query) |
            Q(dimension__icontains=search_query)
        )

    from dashboard.services import get_dashboard_menu_permissions

    menu_permissions = get_dashboard_menu_permissions(
        membership
    )

    context = {
        "units": units,
        "membership": membership,
        "business": membership.business,
        "search_query": search_query,
        "permissions": user_permissions | menu_permissions
    }

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":

        template = "products/parts/view_uom_content.html"

    else:

        template = "products/view_uom.html"

    return render(request, template, context)


@login_required
def edit_uom(request, uom_id):

    membership = get_active_membership(request)

    user_permissions = get_module_permissions(
        membership, "PRODUCT"
    )

    if not user_permissions["edit"]:
        raise PermissionDenied

    unit = get_object_or_404(UnitOfMeasure, id=uom_id)

    if request.method == "POST":

        form = UnitOfMeasureForm(
            request.POST,
            instance=unit
        )

        if form.is_valid():

            try:

                with transaction.atomic():
                    unit = form.save()

            except IntegrityError:

                form.add_error(
                    "code",
                    "Unable to save unit. The code may already exist."
                )

            else:

                messages.success(
                    request,
                    f"{unit.name} was successfully updated."
                )

                return redirect("product:view_uom")

    else:

        form = UnitOfMeasureForm(instance=unit)

    context = {
        "unit": unit,
        "form": form,
        "membership": membership,
        "business": membership.business,
        "permissions": user_permissions
    }

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        template = "products/parts/edit_uom_content.html"
    else:
        template = "products/edit_uom.html"

    return render(request, template, context)


@login_required
@require_POST
def delete_uom(request, uom_id):

    membership = get_active_membership(request)

    user_permissions = get_module_permissions(
        membership, "PRODUCT"
    )

    if not user_permissions["delete"]:
        raise PermissionDenied

    unit = get_object_or_404(UnitOfMeasure, id=uom_id)

    if unit.uom.exists():

        messages.error(
            request,
            "This unit of measurement cannot be deleted "
            "because it is used by products."
        )

        return redirect("product:view_uom")

    try:

        with transaction.atomic():
            unit.delete()

    except ProtectedError:

        messages.error(
            request,
            "This unit of measurement cannot be deleted "
            "because it is used by products."
        )

    else:

        messages.success(
            request,
            f"{unit.name} was successfully deleted."
        )

    return redirect("product:view_uom")
    
'''