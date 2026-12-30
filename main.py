
import os
import sys

import logger
import config
import csv
import validator
import process
import analyzer

import matplotlib.pyplot as plt

if __name__ == "__main__":
    scriptDirectory = os.path.dirname(os.path.abspath(sys.argv[0]))
    configFilePath = scriptDirectory + '/config.cfg'

    logger.info(f'Looking for configuration file at "{configFilePath}"\n')

    configDict = {}

    if os.path.exists(configFilePath):
        configDict = config.parse(open(configFilePath).read())
        logger.info(f'Loaded config.\n')
    else:
        logger.warn(f'Configuration file "{configFileName}" not found in the current directory.\n')

    configDict = config.fixup(configDict)

    configDict['csv-in-file'] = scriptDirectory + '/' + configDict['csv-in-file']

    if not os.path.exists(configDict['csv-in-file']):
        logger.error(f'CSV input file "{configDict['csv-in-file']}" not found.\n')
        sys.exit(1)

    csvString = open(configDict['csv-in-file']).read()
    csvLines = csvString.splitlines()

    logger.info(f'Configured date range: from {configDict['from-date']} to {configDict['to-date']}\n')

    logger.info(f'Loaded: {configDict['csv-in-file']}\n')
    logger.info(f'CSV file line count: {len(csvLines)}\n')

    rows                        = csv.load(csvLines)
    validIndices, validStats    = validator.validate(rows)
    productNames                = analyzer.collect_product_names(rows, validIndices)
    inDateIndices               = process.filter_out_date_range(rows, validIndices, configDict['from-date'], configDict['to-date'])
    uncancelledIndices          = process.filter_out_cancelled(rows, inDateIndices)
    uncancelledDicts            = analyzer.build_dictionaries(rows, uncancelledIndices)
    cancelledIndices            = inDateIndices - uncancelledIndices

    monthYearRows       = uncancelledDicts['monthYearRows']
    countryRows         = uncancelledDicts['countryRows']
    customerRows        = uncancelledDicts['customerRows']

    logger.info('Beginning analysis...\n')
    logger.info('Analyzing overall...\n')

    cancelledAnalysis   = analyzer.perform_analysis(rows, cancelledIndices)
    overallAnalysis     = analyzer.perform_analysis(rows, uncancelledIndices)

    monthYearAnalyses   = {}
    countryAnalyses     = {}
    customerAnalyses    = {}

    logger.info('Analyzing by month and year...\n')

    for monthYear in monthYearRows:
        monthYearAnalyses[monthYear] = (
            analyzer.perform_analysis(rows, monthYearRows[monthYear])
        )

    logger.info('Analyzing by country...\n')

    for country in countryRows:
        countryAnalyses[country] = (
            analyzer.perform_analysis(rows, countryRows[country])
        )

    logger.info('Analyzing by customer...\n')

    for customer in customerRows:
        customerAnalyses[customer] = (
            analyzer.perform_analysis(rows, customerRows[customer])
        )

    logger.info('Analysis done!\n')
    logger.info(f'Writing analysis results to "{configDict['analysis-out-file']}".\n')

    analysisFile = open(configDict['analysis-out-file'], 'w')

    analysisFile.write(f'\n')
    analysisFile.write(f'=======================================================\n')
    analysisFile.write(f'Overall\n')
    analysisFile.write(f'=======================================================\n')
    analysisFile.write(f'\n')
    analysisFile.write(f'Date range: from {configDict['from-date']} to {configDict['to-date']}\n')
    analysisFile.write(f'\n')

    analysisFile.write(f'Total valid transactions: {len(validIndices)}\n')
    analysisFile.write(f'Total transactions in date range: {len(inDateIndices)}\n')
    analysisFile.write(f'\n')

    analysisFile.write(f'Uncancelled transaction count: {len(uncancelledIndices)}\n')
    analysisFile.write(f'Revenue: {overallAnalysis['totalRevenue']:.2f} sterlings\n')

    analysisFile.write(f'\n')
    analysisFile.write(f'Top products by revenue:\n')

    topProductsByRevenues = process.sorted_product_dict(overallAnalysis['productRevenues'])
    for index, (productID, revenue) in enumerate(topProductsByRevenues):
        productName = productNames[productID]

        analysisFile.write(f'   {productName:40} {revenue:.2f} sterlings\n')

        if (index + 1) == int(configDict['top-n-products-revenue']):
            break

    analysisFile.write(f'\n')
    analysisFile.write(f'Top products by quantity:\n')

    topProductsByQuantities = process.sorted_product_dict(overallAnalysis['productQuantities'])
    for index, (productID, quantity) in enumerate(topProductsByQuantities):
        productName = productNames[productID]

        analysisFile.write(f'   {productName:40} {quantity} units\n')

        if (index + 1) == int(configDict['top-n-products-revenue']):
            break

    analysisFile.write(f'\n')
    analysisFile.write(f'Cancelled transaction count: {len(cancelledIndices)}\n')

    analysisFile.write(f'\n')
    analysisFile.write(f'Top products by quantity cancelled:\n')

    topProductsByCancelled = process.sorted_product_dict(cancelledAnalysis['productQuantities'])

    for index, (productID, quantity) in enumerate(topProductsByCancelled):
        productName = productNames[productID]

        analysisFile.write(f'   {productName:40} {quantity} units cancelled\n')

        if (index + 1) == int(configDict['top-n-products-cancelled']):
            break

    analysisFile.write(f'\n')
    analysisFile.write(f'=======================================================\n')
    analysisFile.write(f'Monthly revenue\n')
    analysisFile.write(f'=======================================================\n')
    analysisFile.write(f'\n')

    sortedMonthly = sorted(monthYearAnalyses.items(),   key=lambda X: X[0][0])
    sortedYearly  = sorted(sortedMonthly,               key=lambda X: X[0][1])

    for ((month, year), analysis) in sortedYearly:
        analysisFile.write(f'    {month:02}/{year:<10} {analysis['totalRevenue']:.2f} sterlings\n')

    analysisFile.write(f'\n')
    analysisFile.write(f'=======================================================\n')
    analysisFile.write(f'Top customers by revenue\n')
    analysisFile.write(f'=======================================================\n')
    analysisFile.write(f'\n')

    sortedCustomers = process.sorted_analyses_by_revenue(customerAnalyses)

    for index, (customerID, analysis) in enumerate(sortedCustomers):
        analysisFile.write(f'    {customerID:14} {analysis['totalRevenue']:.2f} sterlings\n')

        if (index + 1) == int(configDict['top-n-customers']):
            break

    analysisFile.write(f'\n')
    analysisFile.write(f'=======================================================\n')
    analysisFile.write(f'Validation\n')
    analysisFile.write(f'=======================================================\n')
    analysisFile.write(f'\n')

    analysisFile.write(f'Valid row count:               {len(validIndices)}\n')
    analysisFile.write(f'Invalid row count:             {len(rows) - len(validIndices)}\n')
    analysisFile.write(f'\n')
    analysisFile.write(f'Invalid "TransactionID" count: {validStats['InvalidTransactionID']}\n')
    analysisFile.write(f'Invalid "ProductID" count:     {validStats['InvalidProductID']}\n')
    analysisFile.write(f'Invalid "ProductName" count:   {validStats['InvalidProductName']}\n')
    analysisFile.write(f'Invalid "Quantity" count:      {validStats['InvalidQuantity']}\n')
    analysisFile.write(f'Invalid "UnitPrice" count:     {validStats['InvalidUnitPrice']}\n')
    analysisFile.write(f'Invalid "Date" count:          {validStats['InvalidDate']}\n')
    analysisFile.write(f'Invalid "CustomerID" count:    {validStats['InvalidCustomerID']}\n')
    analysisFile.write(f'Invalid "Country" count:       {validStats['InvalidCountry']}\n')

    analysisFile.write(f'\n')

    logger.info(f'Creating plots...\n')

    monthlyRevenuesX = [f'{month:02}/{year}' for ((month, year), _) in sortedYearly]
    monthlyRevenuesY = [analysis['totalRevenue'] for ((month, year), analysis) in sortedYearly]

    plt.figure(figsize=(24,12))
    plt.bar(monthlyRevenuesX, monthlyRevenuesY)
    plt.xlabel('Date')
    plt.ylabel('Revenue (sterlings)')
    plt.title('Monthly revenues')
    plt.savefig('plot_monthly_revenue.png')

    logger.info(f'Saved figure "plot_monthly_revenue.png"\n')

    productRevenuesX = [productNames[productID] for (productID, revenue) in topProductsByRevenues[0:5]]
    productRevenuesY = [revenue for (productID, revenue) in topProductsByRevenues[0:5]]

    plt.figure(figsize=(20,12))
    plt.bar(productRevenuesX, productRevenuesY)
    plt.xlabel('')
    plt.ylabel('Revenue (sterlings)')
    plt.title('Top 5 products by revenue')
    plt.savefig('plot_top_products_revenue.png')

    logger.info(f'Saved figure "plot_top_products_revenue.png"\n')

    productQuantitiesX = [productNames[productID] for (productID, quantity) in topProductsByQuantities[0:5]]
    productQuantitiesY = [quantity for (productID, quantity) in topProductsByQuantities[0:5]]

    plt.figure(figsize=(20,12))
    plt.bar(productQuantitiesX, productQuantitiesY)
    plt.xlabel('')
    plt.ylabel('Units')
    plt.title('Top 5 products by quantity')
    plt.savefig('plot_top_products_quantity.png')

    logger.info(f'Saved figure "plot_top_products_quantity.png"\n')

    productCancelledX = [productNames[productID] for (productID, quantity) in topProductsByCancelled[0:5]]
    productCancelledY = [quantity for (productID, quantity) in topProductsByCancelled[0:5]]

    plt.figure(figsize=(20,12))
    plt.bar(productCancelledX, productCancelledY)
    plt.xlabel('')
    plt.ylabel('Units Cancelled')
    plt.title('Top 5 products by unit cancellations')
    plt.savefig('plot_top_products_cancelled.png')

    logger.info(f'Saved figure "plot_top_products_cancelled.png"\n')

    validationLabels = ['Valid', 'Invalid']
    validationCounts = [len(validIndices), len(rows) - len(validIndices)]

    plt.figure(figsize=(8,8))
    plt.pie(validationCounts, labels=validationLabels, autopct='%1.1f%%')
    plt.title('Validity of transactions in dataset')
    plt.savefig('plot_valid_rows.png')

    logger.info(f'Saved figure "plot_valid_rows.png"\n')

    invalidFieldLabels = [fieldName.strip("Invalid") for fieldName in validStats]
    invalidFieldCounts = [validStats[fieldName] for fieldName in validStats]

    # NOTE(Minh): Pretty terrible way to filter out 'invalidFieldCounts' with 0,
    # but it works and I'm tired anyway :D

    invalidFieldLabels2 = []
    invalidFieldCounts2 = []

    for index in range(len(invalidFieldLabels)):
        if invalidFieldCounts[index] != 0:
            invalidFieldLabels2.append(invalidFieldLabels[index])
            invalidFieldCounts2.append(invalidFieldCounts[index])

    if len(invalidFieldLabels2) > 0:
        plt.figure(figsize=(8,8))
        plt.pie(invalidFieldCounts2, labels=invalidFieldLabels2, autopct='%1.1f%%')
        plt.title('Data issues present in dataset transactions')
        plt.savefig('plot_data_issues.png')
        logger.info(f'Saved figure "plot_data_issues.png"\n')

    logger.info(f'Done!\n')

    sys.exit(0)

