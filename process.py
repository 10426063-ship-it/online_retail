
import logger

def filter_out_cancelled(rows, rowIndices):
    result = set()
    for index in rowIndices:
        row = rows[index]
        notCancelled = True
        if row["TransactionID"].startswith(("c", "C")):
            notCancelled = False 
        if notCancelled:
            result.add(index)

    return result

def filter_out_date_range(rows, rowIndices, fromDate, toDate):
    result = set()
    for index in rowIndices:
        row = rows[index]
        if (fromDate <= row['Date']) and (row['Date'] <= toDate):
            result.add(index)

    return result

def sorted_product_dict(productDict):
    sortedProducts = sorted(productDict.items(), reverse=True, key=lambda X: X[1])
    return (sortedProducts)

def sorted_analyses_by_revenue(analysisDict):
    sortedAnalyses = sorted(analysisDict.items(), reverse=True, key=lambda X: X[1]['totalRevenue'])
    return (sortedAnalyses)

