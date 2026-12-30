
import datetime as dt

import logger
import csv
import process
import analyzer
import config
import validator

def run_tests_for_csv():
    assert(csv.parse_csv_row('123,Minh,18,Hello') == [
        '123', 'Minh', '18', 'Hello'
    ])

    assert(csv.parse_csv_row('Hola, Hello, 123') == [
        'Hola', ' Hello', ' 123'
    ])

    assert(csv.parse_csv_row('TransactionID,ProductID,Quantity') == [
        'TransactionID', 'ProductID', 'Quantity'
    ])

    # Be mindful that commas inside quotation marks "" are part of a field.
    assert(csv.parse_csv_row('"Hello, world!"') == [
        'Hello, world!'
    ])

    assert(csv.parse_csv_row('"Hello, world!","Another hello, world!"') == [
        'Hello, world!', 'Another hello, world!'
    ])

    assert(csv.parse_csv_row('123,Minh,"Hello, world!","Cheese"') == [
        '123', 'Minh', 'Hello, world!', 'Cheese'
    ])

    assert(csv.parse_csv_row('"Plank, 7"" Board",Bread and Cheese') == [
        'Plank, 7" Board', 'Bread and Cheese'
    ])

    assert(
        csv.convert_date('12/01/2010 8:51:23') == dt.datetime(2010, 12, 1, 8, 51, 23)
    )

    assert(
        csv.convert_date('12/05/002123 013:59:027') == dt.datetime(2123, 12, 5, 13, 59, 27)
    )

def run_tests_for_process():
    rows0 = [
        {'TransactionID': '123'},       # 0
        {'TransactionID': '124'},       # 1
        {'TransactionID': 'C125'},      # 2
        {'TransactionID': 'C123'},      # 3
        {'TransactionID': '126'},       # 4
        {'TransactionID': 'C178'},      # 5
        {'TransactionID': '492'},       # 6
    ]

    rows1 = [
        {'TransactionID': 'C123'},      # 0
        {'TransactionID': '124'},       # 1
        {'TransactionID': 'C125'},      # 2
        {'TransactionID': 'C123'},      # 3
        {'TransactionID': '729537'},    # 4
        {'TransactionID': '126'},       # 5
        {'TransactionID': 'C178'},      # 6
        {'TransactionID': '492472'},    # 7
        {'TransactionID': 'C729537'},   # 8
    ]

    assert(process.filter_out_cancelled(rows0, range(len(rows0))) == set([
        0, 1, 4, 6
    ]))

    assert(process.filter_out_cancelled(rows1, range(len(rows1))) == set([
        1, 4, 5, 7
    ]))

    analyses = {
        '0': {'totalRevenue': 30.0}, # 0
        '1': {'totalRevenue': 35.0}, # 1
        '2': {'totalRevenue': 47.0}, # 2
        '3': {'totalRevenue': 23.0}, # 3
        '4': {'totalRevenue': 69.0}, # 4
        '5': {'totalRevenue': 17.0}, # 5
        '6': {'totalRevenue': 5.0},  # 6
    }

    sacrifice = analyses.copy()

    sortedAnalyses = process.sorted_analyses_by_revenue(sacrifice)

    # NOTE(Minh): Argument should not be affected.
    assert(sacrifice == analyses)

    # NOTE(Minh):
    # Analyses in sorted order should be of the permutation:
    #       sorted[0] == original[4]
    #       sorted[1] == original[2]
    #       sorted[2] == original[1]
    #       sorted[3] == original[0]
    #       sorted[4] == original[3]
    #       sorted[5] == original[5]
    #       sorted[6] == original[6]

    assert(sortedAnalyses[0][0] == '4')
    assert(sortedAnalyses[1][0] == '2')
    assert(sortedAnalyses[2][0] == '1')
    assert(sortedAnalyses[3][0] == '0')
    assert(sortedAnalyses[4][0] == '3')
    assert(sortedAnalyses[5][0] == '5')
    assert(sortedAnalyses[6][0] == '6')

def run_tests_for_analyzer():
    # build_dictionaries() test

    dates = [
        dt.datetime(2010, 12, 1),   # 0
        dt.datetime(2010, 12, 4),   # 1
        dt.datetime(2011, 1, 1),    # 2
        dt.datetime(2011, 1, 2),    # 3
        dt.datetime(2011, 1, 3),    # 4
    ]

    rows0 = [
        {'ProductID': '12312', 'ProductName': 'Hola', 'Date': dates[0], 'CustomerID': '12345', 'Country': 'United Kingdom'},        # 0
        {'ProductID': '12312A', 'ProductName': 'Hola Hola', 'Date': dates[0], 'CustomerID': '12345', 'Country': 'United Kingdom'},   # 1
        {'ProductID': '12312', 'ProductName': 'Hola', 'Date': dates[0], 'CustomerID': '12345', 'Country': 'United Kingdom'},        # 2
        {'ProductID': '78978', 'ProductName': 'Hello1', 'Date': dates[1], 'CustomerID': '12345', 'Country': 'United Kingdom'},      # 3
        {'ProductID': '78978B', 'ProductName': 'Hello2', 'Date': dates[2], 'CustomerID': '12345', 'Country': 'United Kingdom'},     # 4

        {'ProductID': '12312', 'ProductName': 'Hola', 'Date': dates[3], 'CustomerID': '54321', 'Country': 'Switzerland'},           # 5
        {'ProductID': '12312A', 'ProductName': 'Hola Hola', 'Date': dates[2], 'CustomerID': '54321', 'Country': 'Switzerland'},     # 6
        {'ProductID': '12312', 'ProductName': 'Hola', 'Date': dates[4], 'CustomerID': '54321', 'Country': 'Switzerland'},           # 7
        {'ProductID': '78978', 'ProductName': 'Hello1', 'Date': dates[2], 'CustomerID': '54321', 'Country': 'Switzerland'},         # 8
        {'ProductID': '78978B', 'ProductName': 'Hello2', 'Date': dates[1], 'CustomerID': '54321', 'Country': 'Switzerland'},        # 9
    ]

    dicts = analyzer.build_dictionaries(rows0, range(len(rows0)))

    assert(dicts['monthYearRows'] == {
        (12, 2010): [0, 1, 2, 3, 9],
        (1, 2011):  [4, 5, 6, 7, 8],
    })

    assert(dicts['countryRows'] == {
        'United Kingdom': [0, 1, 2, 3, 4],
        'Switzerland': [5, 6, 7, 8, 9],
    })

    assert(dicts['customerRows'] == {
        '12345': [0, 1, 2, 3, 4],
        '54321': [5, 6, 7, 8, 9],
    })

    # collect_product_names() test

    assert(analyzer.collect_product_names(rows0, range(len(rows0))) == {
        '12312': 'Hola',
        '12312A': 'Hola Hola',
        '78978': 'Hello1',
        '78978B': 'Hello2',
    })

    # perform_analysis() test

    rows1 = [
        {'ProductID': '12323', 'Quantity': 4, 'UnitPrice': 2.5}, # 0
        {'ProductID': '12323', 'Quantity': 2, 'UnitPrice': 2.5}, # 1
        {'ProductID': '12323', 'Quantity': 1, 'UnitPrice': 2.5}, # 2
        {'ProductID': '12323', 'Quantity': 1, 'UnitPrice': 2.5}, # 3
        {'ProductID': '78978', 'Quantity': 2, 'UnitPrice': 5.0}, # 4
        {'ProductID': '78978', 'Quantity': 1, 'UnitPrice': 2.5}, # 5
        {'ProductID': '51234', 'Quantity': 4, 'UnitPrice': 1.5}, # 6
        {'ProductID': '51234', 'Quantity': 3, 'UnitPrice': 6.5}, # 7
        {'ProductID': '12323', 'Quantity': 1, 'UnitPrice': 2.5}, # 8
        {'ProductID': '78978', 'Quantity': 7, 'UnitPrice': 2.5}, # 9
        {'ProductID': '78978', 'Quantity': 1, 'UnitPrice': 3.5}, # 10
    ]

    rowIndices = [0, 1, 2, 5, 4, 3, 6, 9, 10]

    analysis = analyzer.perform_analysis(rows1, rowIndices)

    assert(analysis['totalRevenue'] == 59.5)

    assert(analysis['productRevenues'] == {
        '12323': 20.0,
        '78978': 33.5,
        '51234': 6.0,
    })

    assert(analysis['productQuantities'] == {
        '12323': 8,
        '78978': 11,
        '51234': 4,
    })

def run_tests_for_validator():
    dummyValidStats = {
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

    # 0, Good
    assert(True == validator.validate_row({
            'TransactionID': '123123',
            'ProductID': '12312',
            'ProductName': 'Hola',
            'Quantity': 123,
            'UnitPrice': 1.23,
            'Date': dt.datetime(2025, 5, 17),
            'CustomerID': '12345',
            'Country': 'Vietnamesisch!'
    }, dummyValidStats))

    # 1, Good
    assert(True == validator.validate_row({
            'TransactionID': 'C123123',
            'ProductID': '12312A',
            'ProductName': 'Hola',
            'Quantity': -1, # Cancelled transactions have negative quantity
            'UnitPrice': 1.23, 
            'Date': dt.datetime(2025, 5, 17),
            'CustomerID': '12345',
            'Country': 'Vietnamesisch!'
    }, dummyValidStats))

    # 2, Bad product name
    assert(False == validator.validate_row({
            'TransactionID': 'C123123',
            'ProductID': '12312A',
            'ProductName': '',
            'Quantity': -1, # Cancelled transactions have negative quantity
            'UnitPrice': 1.23,
            'Date': dt.datetime(2025, 5, 17),
            'CustomerID': '12345',
            'Country': 'Vietnamesisch!'
    }, dummyValidStats))

    # 3, Bad quantity
    assert(False == validator.validate_row({
            'TransactionID': 'C123123',
            'ProductID': '12312A',
            'ProductName': 'Hola',
            'Quantity': 0, 
            'UnitPrice': 1.23,
            'Date': dt.datetime(2025, 5, 17),
            'CustomerID': '12345',
            'Country': 'Vietnamesisch!'
    }, dummyValidStats))

    # 4, Bad transaction ID
    assert(False == validator.validate_row({
            'TransactionID': 'C1231234',
            'ProductID': '12312A',
            'ProductName': 'Hola',
            'Quantity': -123, 
            'UnitPrice': 1.23,
            'Date': dt.datetime(2025, 5, 17),
            'CustomerID': '12345',
            'Country': 'Vietnamesisch!'
    }, dummyValidStats))

    # 5, Bad product ID
    assert(False == validator.validate_row({
            'TransactionID': 'C123123',
            'ProductID': '1231232',
            'ProductName': 'Hola',
            'Quantity': -123, 
            'UnitPrice': 1.23,
            'Date': dt.datetime(2025, 5, 17),
            'CustomerID': '12345',
            'Country': 'Vietnamesisch!'
    }, dummyValidStats))

    # 6, Bad CustomerID
    assert(False == validator.validate_row({
            'TransactionID': 'C123123',
            'ProductID': '1231232',
            'ProductName': 'Hola',
            'Quantity': -123, 
            'UnitPrice': 1.23,
            'Date': dt.datetime(2025, 5, 17),
            'CustomerID': '123456',
            'Country': 'Vietnamesisch!'
    }, dummyValidStats))

    # 7, Bad country
    assert(False == validator.validate_row({
            'TransactionID': 'C123123',
            'ProductID': '1231232',
            'ProductName': 'Hola',
            'Quantity': -123, 
            'UnitPrice': 1.23,
            'Date': dt.datetime(2025, 5, 17),
            'CustomerID': '12345',
            'Country': ''
    }, dummyValidStats))

def run_tests_for_config():
    test0 = (
        'this-is-my-field-name  Hello, world!\n' +
        'another-field-name     Another hello, world!\n' +
        'hello123               123Yay\n'
    )

    test1 = (
        'input-file-name        csv_files/online_retail.csv\n' +
        'output-file-name       analysis.txt\n' +
        'top-n-customers        5\n' +
        'top-n-cancellations    5\n'
    )

    assert(config.parse(test0) == {
        'this-is-my-field-name':    'Hello, world!',
        'another-field-name':       'Another hello, world!',
        'hello123':                 '123Yay',
    })

    assert(config.parse(test1) == {
        'input-file-name':      'csv_files/online_retail.csv',
        'output-file-name':     'analysis.txt',
        'top-n-customers':      '5',
        'top-n-cancellations':  '5',
    })

if __name__ == "__main__":
    print(f'Testing csv.py...'.ljust(25), end='')
    run_tests_for_csv()
    print(f'\033[32mGOOD\033[0m')

    print(f'Testing validator.py...'.ljust(25), end='')
    run_tests_for_validator()
    print(f'\033[32mGOOD\033[0m')

    print(f'Testing analyzer.py...'.ljust(25), end='')
    run_tests_for_analyzer()
    print(f'\033[32mGOOD\033[0m')

    print(f'Testing process.py...'.ljust(25), end='')
    run_tests_for_process()
    print(f'\033[32mGOOD\033[0m')

    print(f'Testing config.py...'.ljust(25), end='')
    run_tests_for_config()
    print(f'\033[32mGOOD\033[0m')

    print('\033[36mALL TESTS PASSED\033[0m')

