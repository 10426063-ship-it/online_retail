
import datetime
import logger
import csv

def parse(string):
    result = {}
    lines = string.splitlines('\n')
    for line in lines:
        line = line.strip()
        if line == '':
            continue
        space = line.find(' ')
        if space == -1:
            continue
        name = line[0:space]
        value = line[space:].strip()
        result[name] = value
    return result

def fixup(configDict):
    result = configDict.copy()

    if result.get('csv-in-file') is None:
        logger.warn('"csv-in-file" not defined in configuration. Defaulting to "online_retail.csv".\n')
        result['csv-in-file'] = 'online_retail.csv'

    if result.get('analysis-out-file') is None:
        logger.warn('"analysis-out-file" not defined in configuration. Defaulting to "analysis.txt".\n')
        result['analysis-out-file'] = 'analysis.txt'

    if result.get('from-date') is None:
        logger.warn('"from-date" not defined in configuration. Defaulting to 0000-01-01.\n')
        result['from-date'] = datetime.datetime(1, 1, 1)
    else:
        # NOTE(Minh): A little bit scary that the config module
        # depends on the CSV module... but it seems alright for now
        result['from-date'] = csv.convert_date(result['from-date'])

    if result.get('to-date') is None:
        logger.warn('"to-date" not defined in configuration. Defaulting to 9999-01-01.\n')
        result['to-date'] = datetime.datetime(9999, 1, 1)
    else:
        # NOTE(Minh): A little bit scary that the config module
        # depends on the CSV module... but it seems alright for now
        result['to-date'] = csv.convert_date(result['to-date'])

    if result.get('top-n-customers') is None:
        logger.warn('"top-n-customers" not defined in configuration. Defaulting to 5.\n')
        result['top-n-customers'] = 5
    else:
        if not result['top-n-customers'].isdigit():
            logger.warn('"top-n-customers" is invalid. Defaulting to 5.\n')
            result['top-n-customers'] = 5

    if result.get('top-n-products-revenue') is None:
        logger.warn('"top-n-products-revenue" not defined in configuration. Defaulting to 5.\n')
        result['top-n-products-revenue'] = 5
    else:
        if not result['top-n-products-revenue'].isdigit():
            logger.warn('"top-n-products-revenue" is invalid. Defaulting to 5.\n')
            result['top-n-products-revenue'] = 5

    if result.get('top-n-products-quantity') is None:
        logger.warn('"top-n-products-quantity" not defined in configuration. Defaulting to 5.\n')
        result['top-n-products-quantity'] = 5
    else:
        if not result['top-n-products-quantity'].isdigit():
            logger.warn('"top-n-products-quantity" is invalid. Defaulting to 5.\n')
            result['top-n-products-quantity'] = 5

    if result.get('top-n-products-cancelled') is None:
        logger.warn('"top-n-products-cancelled" not defined in configuration. Defaulting to 5.\n')
        result['top-n-products-cancelled'] = 5
    else:
        if not result['top-n-products-cancelled'].isdigit():
            logger.warn('"top-n-products-cancelled" is invalid. Defaulting to 5.\n')
            result['top-n-products-cancelled'] = 5

    return (result)

