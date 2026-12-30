
import logger

def collect_product_names(rows, rowIndices):
    productNames = {}
    for rowIndex in rowIndices:
        row = rows[rowIndex]
        if not row['ProductID'] in productNames:
            productNames[row['ProductID']] = row['ProductName']
    return (productNames)

def build_dictionaries(rows, rowIndices):
   monthYearRows = {}
   countryRows = {}
   customerRows = {}
   for index in rowIndices:
       row = rows[index]
       date = row['Date']
       monthYear = (date.month, date.year)

       if not (monthYear in monthYearRows):
           monthYearRows[monthYear] = [index]
       else:
           monthYearRows[monthYear].append(index)

       if not (row['Country'] in countryRows):
           countryRows[row['Country']] = [index]
       else:
           countryRows[row['Country']].append(index)


       if not (row['CustomerID'] in customerRows):
           customerRows[row['CustomerID']] = [index]
       else:
           customerRows[row['CustomerID']].append(index)

   result = {}
   result['monthYearRows'] = monthYearRows
   result['countryRows'] = countryRows
   result['customerRows'] = customerRows
   return result

def perform_analysis(rows, rowIndices):
   totalRevenue = 0.0
   productRevenues = {}    
   productQuantities = {}  
   for rowIndex in rowIndices:
       row = rows[rowIndex]
       productID = row['ProductID']
       quantity = abs(row['Quantity']) # NOTE(Minh): Absolute here since quantity may be negative for cancelled transactions
       unitPrice = abs(row['UnitPrice'])
       revenue = quantity * unitPrice
       totalRevenue += revenue #total revenue and revenue based on proID
       if productID not in productRevenues:
           productRevenues[productID] = revenue
       else:
           productRevenues[productID] += revenue
       if productID not in productQuantities:#add product quantity based on ProID
           productQuantities[productID] = quantity
       else:
           productQuantities[productID] += quantity
          
   result = {}
   result['totalRevenue'] = totalRevenue
   result['productRevenues'] = productRevenues
   result['productQuantities'] = productQuantities
   return (result)

