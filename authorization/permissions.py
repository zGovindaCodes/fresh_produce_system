

## defines the permissions available in the system

from enum import StrEnum


class Permission(StrEnum):

    # Products
    PRODUCT_VIEW = "product.view"
    PRODUCT_ADD = "product.add"
    PRODUCT_EDIT = "product.edit"
    PRODUCT_DELETE = "product.delete"
    PRODUCT_ADJUST_STOCK = "product.adjust_stock"

    # Users
    USER_VIEW = "users.view"
    USER_ADD = "users.add"
    USER_EDIT = "users.edit"
    USER_DELETE = "users.delete"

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

    # Reports
    REPORT_SALES = "reports.sales"
    REPORT_FINANCIAL = "reports.financial"
    REPORT_INVENTORY = "reports.inventory"