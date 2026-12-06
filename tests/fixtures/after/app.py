def calculate_invoice_total(items, tax_rate=0.0):
    subtotal = sum(items)
    return subtotal + subtotal * tax_rate
