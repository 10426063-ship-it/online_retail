
import datetime
import logger

def parse_csv_row(string):
    fields = []
    current_field = ""
    in_quotes = False
    i = 0

    while i < len(string):
        char = string[i]

        if char == '"':
            if in_quotes and i + 1 < len(string) and string[i + 1] == '"':
                current_field += '"'
                i += 2
                continue
            in_quotes = not in_quotes
            i += 1
        elif char == "," and not in_quotes:
            fields.append(current_field)
            current_field = ""
            i += 1
        else:
            current_field += char
            i += 1

    fields.append(current_field)
    return fields

def convert_date(dateString):
    date_part, time_part = dateString.split(" ")
    month_str, day_str, year_str = date_part.split("/")
    hour_str, minute_str, second_str = time_part.split(":")

    year = int(year_str)
    month = int(month_str)
    day = int(day_str)
    hour = int(hour_str)
    minute = int(minute_str)
    second = int(second_str)

    return datetime.datetime(year, month, day, hour, minute, second)

def load(lines):
    rows = []

    # TODO(Minh): Handle header at line 0

    for lineIndex in range(1, len(lines)):
        line = lines[lineIndex]

        logger.counter('Loading rows...', lineIndex, len(lines))

        if not line.strip():
            continue

        fields = parse_csv_row(line)

        if len(fields) != 8:
            continue

        row = {
            "TransactionID": fields[0],
            "ProductID": fields[1],
            "ProductName": fields[2],
            "Quantity": int(fields[3]),
            "Date": convert_date(fields[4]),
            "UnitPrice": float(fields[5]),
            "CustomerID": fields[6],
            "Country": fields[7],
        }

        rows.append(row)

    return rows

