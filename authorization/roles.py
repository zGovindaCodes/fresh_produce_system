#
# sets the permission for each role


from .permissions import Permission as P


ROLE_PERMISSIONS = {

    "owner": set(P),

    "manager": {
        P.PRODUCT_VIEW,
        P.PRODUCT_ADD,
        P.PRODUCT_EDIT,
        P.PRODUCT_ADJUST_STOCK,
        
        P.CATEGORY_EDIT,
        #P.CATEGORY_DELETE,

        P.INVENTORY_VIEW,
        P.INVENTORY_ADD,
        P.INVENTORY_EDIT,

        P.SALES_VIEW,
        P.SALES_CREATE,

        P.POS_USE,

        P.CUSTOMER_VIEW,
        P.CUSTOMER_ADD,
        P.CUSTOMER_EDIT,

        P.REPORT_SALES,
        P.REPORT_INVENTORY,

        P.SETTINGS_VIEW,
        P.SETTINGS_EDIT,

        P.PURCHASE_CANCEL,
        P.PURCHASE_ADD,
        P.PURCHASE_EDIT,
        P.PURCHASE_RECEIVE,
        P.PURCHASE_SEARCH,
        P.PURCHASE_VIEW, 
        P.PURCHASE_ORDER,

        #P.USER_VIEW
    },

    "inventory_clerk": {
        P.PRODUCT_VIEW,
        P.PRODUCT_ADD,
        P.PRODUCT_EDIT,
        P.PRODUCT_ADJUST_STOCK,
        
        P.CATEGORY_EDIT,
        P.CATEGORY_ADD,
        #P.CATEGORY_DELETE,

        P.INVENTORY_VIEW,
        P.INVENTORY_ADD,
        P.INVENTORY_EDIT,

        P.SALES_VIEW,
        P.SALES_CREATE,

        #P.POS_USE,

        P.CUSTOMER_VIEW,
        P.CUSTOMER_ADD,
        P.CUSTOMER_EDIT,

        P.REPORT_SALES,
        P.REPORT_INVENTORY,

        P.SETTINGS_VIEW,
        P.SETTINGS_EDIT,

        #P.PURCHASE_CANCEL,
        P.PURCHASE_ADD,
        P.PURCHASE_EDIT,
        P.PURCHASE_RECEIVE,
        P.PURCHASE_SEARCH,
        P.PURCHASE_VIEW, 
        P.PURCHASE_ORDER
    },

    "cashier": {
        P.PRODUCT_VIEW,
        P.PRODUCT_SEARCH,
        P.POS_USE,
        P.SALES_CREATE,
        P.SALES_VIEW,
        P.CUSTOMER_VIEW,
        P.CUSTOMER_ADD,
        P.REPORT_SALES
    },
}