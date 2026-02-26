DEFAULT_CATEGORIES = [
    {"name": "Salary", "type": "income", "icon": "briefcase", "is_tax_deductible": False, "is_default": True},
    {"name": "Freelance", "type": "income", "icon": "laptop", "is_tax_deductible": False, "is_default": True},
    {"name": "Investments", "type": "income", "icon": "chart", "is_tax_deductible": False, "is_default": True},
    {"name": "Other Income", "type": "income", "icon": "plus-circle", "is_tax_deductible": False, "is_default": True},
    {"name": "Travel", "type": "expense", "icon": "plane", "is_tax_deductible": True, "is_default": True},
    {"name": "Software", "type": "expense", "icon": "code", "is_tax_deductible": True, "is_default": True},
    {"name": "Meals", "type": "expense", "icon": "coffee", "is_tax_deductible": True, "is_default": True},
    {"name": "Office Supplies", "type": "expense", "icon": "folder", "is_tax_deductible": True, "is_default": True},
    {"name": "Marketing", "type": "expense", "icon": "megaphone", "is_tax_deductible": True, "is_default": True},
    {"name": "Utilities", "type": "expense", "icon": "zap", "is_tax_deductible": True, "is_default": True},
    {"name": "Equipment", "type": "expense", "icon": "tool", "is_tax_deductible": True, "is_default": True},
    {"name": "Other Expenses", "type": "expense", "icon": "minus-circle", "is_tax_deductible": False, "is_default": True},
]

PAGINATION_DEFAULT_PAGE = 1
PAGINATION_DEFAULT_PAGE_SIZE = 20
PAGINATION_MAX_PAGE_SIZE = 100

CARD_NUMBER_LENGTH = 16
CARD_EXPIRY_MONTHS = 12