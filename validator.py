
import logger
import datetime as dt

def validate_transaction_id(transactionID):
    if len(transactionID) == 6:
        if not transactionID.isdigit(): # 6-digit number
            return False
    elif len(transactionID) == 7:
        if not transactionID.startswith(('c', 'C')): # starts with 'c' or 'C'
            return False
        if not transactionID[1:7].isdigit(): # Followed by 6-digit number
            return False
    else:
        return False

    return True

def validate_product_id(productID):
    if len(productID) == 6:
        if not productID[0:4].isdigit(): # First 5 digits
            return False
        if not productID[5].isalpha():
            return False
    elif len(productID) == 5:
        if not productID.isdigit():
            return False
    else:
        return False

    return True

def validate_product_name(productName):
    if len(productName) == 0:
        return False
    if productName.isspace():
        return False

    return True

def validate_quantity(quantity, isCancelled):
    if not isCancelled:
        if quantity <= 0:
            return False
    else:
        if quantity >= 0:
            return False

    return True

def validate_unit_price(unitPrice):
    if unitPrice < 0:
        return False

    return True

def validate_date(date):
    if type(date) is ValueError:
        return False

    return True

def validate_customer_id(customerID):
    if not len(customerID) == 5:
        return False
    if not customerID.isdigit():
        return False

    return True

def validate_country(country):
    if len(country) == 0:
        return False
    if country.isspace():
        return False

    return True

def validate_row(row, validStats):
    transactionID   = row['TransactionID']
    productID       = row['ProductID']
    productName     = row['ProductName']
    quantity        = row['Quantity']
    unitPrice       = row['UnitPrice']
    date            = row['Date']
    customerID      = row['CustomerID']
    country         = row['Country']

    isCancelled = transactionID.startswith(('c', 'C'))

    if not validate_transaction_id(transactionID):
        validStats['InvalidTransactionID'] += 1
        return False

    if not validate_product_id(productID):
        validStats['InvalidProductID'] += 1
        return False

    if not validate_product_name(productName):
        validStats['InvalidProductName'] += 1
        return False

    if not validate_quantity(quantity, isCancelled):
        validStats['InvalidQuantity'] += 1
        return False

    if not validate_unit_price(unitPrice):
        validStats['InvalidUnitPrice'] += 1
        return False

    if not validate_date(date):
        validStats['InvalidDate'] += 1
        return False

    if not validate_customer_id(customerID):
        validStats['InvalidCustomerID'] += 1
        return False

    if not validate_country(country):
        validStats['InvalidCountry'] += 1
        return False

    return True

def validate(rows):
    validIndices = set()
    rowCount = len(rows)

    validStats = {
        # NOTE(Minh): Count of invalid fields

        'InvalidTransactionID': 0,
        'InvalidProductID': 0,
        'InvalidProductName': 0,
        'InvalidQuantity': 0,
        'InvalidUnitPrice': 0,
        'InvalidDate': 0,
        'InvalidCustomerID': 0,
        'InvalidCountry': 0,
    }

    for rowIndex in range(rowCount):
        logger.counter('Validating rows...', rowIndex, rowCount)

        if validate_row(rows[rowIndex], validStats):
            validIndices.add(rowIndex)

    return (validIndices, validStats)

