# Car Fuel Average Calculator

A Python script that parses car fuel refueling data from a text file and generates a CSV with fuel efficiency calculations.

## Usage

```bash
python fuel_parser.py <input_file.txt> [output_file.csv]
```

### Example

```bash
python fuel_parser.py fuel_data.txt fuel_data.csv
```

If no output file is specified, the default output is `fuel_data.csv`.

## Input File Format

The input file should contain fuel refueling entries separated by 2-3 blank lines. Each entry has the following structure:

```
date (dd/mm/yyyy or dd/m/yy)
- price (in rupees)
- amount (in litres) L
- odometer reading (in km) km
```

### Example

**Simple entry:**
```
17/08/2024
- 5000
- 20 L
- 92457 km
```

**Aggregated entry (multiple refuelings combined):**
```
15/10/2024
- 3000 + 3000
- 11.40 + 11.45 L
- 93217 km
```

In aggregated entries:
- Price and litres are summed
- Odometer reading is the starting mileage (first fill-up of the session)

## Output CSV Format

The generated CSV contains the following columns:

| Column | Description |
|--------|-------------|
| `date` | Date of refueling (dd/mm/yyyy) |
| `price` | Total price in rupees |
| `litres` | Total amount of fuel in litres |
| `odometer` | Odometer reading in km |
| `efficiency_km_per_l` | Calculated fuel efficiency in km/L |

### Fuel Efficiency Calculation

Fuel efficiency is calculated as:
```
efficiency = (current_odometer - previous_odometer) / litres_used
```

- The first entry will have `N/A` for efficiency since there's no previous odometer reading
- Subsequent entries calculate the distance traveled since the last fill-up divided by the fuel used

## Supported Date Formats

- `dd/mm/yyyy` (e.g., 07/08/2024)
- `dd/m/yy` (e.g., 07/8/24)
- `d/m/yy` (e.g., 7/8/24)

The script automatically detects and parses both formats.

## Features

✅ Handles aggregated fuel entries (multiple refuelings in one entry)
✅ Flexible date format support
✅ Automatic fuel efficiency calculation
✅ Clean CSV output
✅ Error handling and informative messages
✅ Sample data preview in console output

## Sample Data

Here's a complete example showing all supported formats and edge cases:

```
17/08/2024
- 5000
- 20 L
- 92457 km


20/08/2024
5100
19.5 L
92700 km


15/10/2024
- 3000 + 3000
- 11.40 + 11.45 L
- 93217 km


22/10/2024
5200
21 L
93890 km


5/11/24
- 4900 + 5100 + 4800
- 19.5 + 20 + 19.2 L
- 95420 km
```

This example demonstrates:
- ✅ Simple entry with "- " prefix and dd/mm/yyyy format
- ✅ Entry without "- " prefix (fields on separate lines)
- ✅ Aggregated entry with "- " prefix and multiple values
- ✅ Aggregated entry without "- " prefix
- ✅ Different date format (dd/m/yy)

To test with data:
```bash
python fuel_parser.py fuel_data.txt
```
