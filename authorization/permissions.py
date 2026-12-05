

## defines the permissions available in the system

from enum import StrEnum


class Permission(StrEnum):

    # Products
    PRODUCT_VIEW = "product.view"
    PRODUCT_ADD = "product.add"
    PRODUCT_EDIT = "product.edit"
    PRODUCT_DELETE = "product.delete"
    PRODUCT_ADJUST_STOCK = "product.adjust_stock"
    PRODUCT_SEARCH= "product.search"

    # purchases
    PURCHASE_VIEW = "purchase.view"
    PURCHASE_ADD = "purchase.add"
    PURCHASE_EDIT = "purchase.edit"
    PURCHASE_SEARCH = "purchase.search"
    PURCHASE_ORDER = "purchase.order"
    PURCHASE_CANCEL = "purchase.cancel"
    PURCHASE_RECEIVE = "purchase.receive"

    # categories
    CATEGORY_DELETE = "category.delete"
    CATEGORY_EDIT = "category.edit"
    CATEGORY_ADD = "category.add"

    # Users
    USER_VIEW = "users.view"
    USER_ADD = "users.add"
    USER_EDIT = "users.edit"
    USER_DELETE = "users.delete"
    USER_DEACTIVATE = "user.deactivate"

    # Inventory
    INVENTORY_VIEW = "inventory.view"
    INVENTORY_ADD = "inventory.add"
    INVENTORY_EDIT = "inventory.edit"

    # Sales
    SALES_VIEW = "sales.view"
    SALES_CREATE = "sales.create"
    SALES_REFUND = "sales.refund"
    SALES_CANCEL = "sales.cancel"
    SALES_DELETE = "sales.delete"

    # POS
    POS_USE = "pos.use"

    # Customers
    CUSTOMER_VIEW = "customers.view"
    CUSTOMER_ADD = "customers.add"
    CUSTOMER_EDIT = "customers.edit"
    CUSTOMER_DELETE = "customers.delete"
    CUSTOMER_DEACTIVATE = "customers.deactivate"

    # Reports
    REPORT_SALES = "reports.sales"
    REPORT_FINANCIAL = "reports.financial"
    REPORT_INVENTORY = "reports.inventory"
    REPORT_PURCHASE = "reports.purchase"

    #settings

    SETTINGS_VIEW ="settings.view"
    SETTINGS_EDIT = "settings.add"

    #Supplier

    SUPPLIER_VIEW = "supplier.view"
    SUPPLIER_ADD = "supplier.add"
    SuPPLIER_EDIT = "supplier.edit"
    SUPPLIER_DELETE = "supplier.delete"
    SUPPLIER_DEACTIVATE = "supplier.deactivate"
    SUPPLIER_SEARCH = "supplier.search"
