import csv
import re
from datetime import datetime
from pathlib import Path


def parse_date(date_str):
    """
    Parse date in either dd/mm/yyyy or dd/m/yy format.
    Returns a datetime object.
    """
    date_str = date_str.strip()

    # Try dd/mm/yyyy format first
    try:
        return datetime.strptime(date_str, "%d/%m/%Y")
    except ValueError:
        pass

    # Try dd/m/yy format
    try:
        return datetime.strptime(date_str, "%d/%m/%y")
    except ValueError:
        raise ValueError(f"Unable to parse date: {date_str}")


def parse_numeric_value(value_str, unit=None):
    """
    Extract numeric value from a string, optionally removing a unit suffix.
    Example: "20 L" -> 20.0, "92457 km" -> 92457.0
    """
    value_str = value_str.strip()
    if unit:
        value_str = value_str.replace(unit, "").strip()

    # Handle multiple values separated by +
    values = [v.strip() for v in value_str.split("+")]
    total = sum(float(v) for v in values)
    return total


def parse_fuel_entry(date_str, price_lines, litres_lines, odometer_lines):
    """
    Parse a complete fuel entry (which may contain aggregated data).
    Returns a dict with parsed data.
    """
    date = parse_date(date_str)

    # Combine all price lines and extract total
    price_text = " ".join(price_lines)
    total_price = parse_numeric_value(price_text)

    # Combine all litres lines and extract total
    litres_text = " ".join(litres_lines)
    total_litres = parse_numeric_value(litres_text, unit="L")

    # Odometer reading should be from the last entry (or first, depending on interpretation)
    # Using the last odometer value mentioned
    odometer_text = odometer_lines[-1].strip().replace("km", "").strip()
    odometer = float(odometer_text)

    return {
        "date": date,
        "price": total_price,
        "litres": total_litres,
        "odometer": odometer,
    }


def parse_fuel_file(input_file):
    """
    Parse the fuel data file and return a list of entries.
    Supports both formats:
    - With "- " prefix: "- 5000", "- 20 L", "- 92457 km"
    - Without prefix: "5000", "20 L", "92457 km"
    """
    with open(input_file, "r") as f:
        content = f.read()

    # Split by multiple newlines to separate entries
    entries_text = re.split(r"\n\s*\n", content.strip())

    fuel_entries = []

    for entry_text in entries_text:
        if not entry_text.strip():
            continue

        lines = entry_text.strip().split("\n")
        if not lines:
            continue

        # First line should be the date
        date_str = lines[0]

        # Rest of the lines contain price, litres, and odometer data
        price_lines = []
        litres_lines = []
        odometer_lines = []

        for line in lines[1:]:
            line = line.strip()
            if not line:
                continue

            # Remove the "- " prefix if present
            if line.startswith("- "):
                line = line[2:].strip()

            # Determine what type of data this is
            if "L" in line:
                litres_lines.append(line)
            elif "km" in line:
                odometer_lines.append(line)
            else:
                # Assume it's price (numeric value without unit)
                price_lines.append(line)

        if price_lines and litres_lines and odometer_lines:
            entry = parse_fuel_entry(
                date_str, price_lines, litres_lines, odometer_lines
            )
            fuel_entries.append(entry)

    return fuel_entries


def calculate_fuel_efficiency(entries):
    """
    Calculate fuel efficiency (km/L) for each entry.
    The first entry won't have a previous odometer reading, so it's skipped.
    """
    results = []

    for i, entry in enumerate(entries):
        if i == 0:
            # First entry - no previous odometer to calculate efficiency
            efficiency = None
        else:
            prev_odometer = entries[i - 1]["odometer"]
            curr_odometer = entry["odometer"]
            distance = curr_odometer - prev_odometer
            efficiency = distance / entry["litres"]

        results.append(
            {
                "date": entry["date"].strftime("%d/%m/%Y"),
                "price": entry["price"],
                "litres": entry["litres"],
                "odometer": int(entry["odometer"]),
                "efficiency_km_per_l": efficiency,
            }
        )

    return results


def write_csv(entries, output_file):
    """
    Write the fuel data to a CSV file.
    """
    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["date", "price", "litres", "odometer", "efficiency_km_per_l"],
        )
        writer.writeheader()
        writer.writerows(entries)


def main():
    """
    Main function to run the parser.
    """
    import sys

    if len(sys.argv) < 2:
        print("Usage: python fuel_parser.py <input_file.txt> [output_file.csv]")
        print("\nExample:")
        print("  python fuel_parser.py fuel_data.txt fuel_data.csv")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "fuel_data.csv"

    if not Path(input_file).exists():
        print(f"Error: Input file '{input_file}' not found.")
        sys.exit(1)

    try:
        print(f"Parsing {input_file}...")
        entries = parse_fuel_file(input_file)
        print(f"Found {len(entries)} entries.")

        print("Calculating fuel efficiency...")
        results = calculate_fuel_efficiency(entries)

        print(f"Writing to {output_file}...")
        write_csv(results, output_file)

        print(f"\nSuccess! CSV file written to {output_file}")
        print("\nSample of parsed data:")
        for i, entry in enumerate(results[-10:], len(results) - 10 + 1):
            print(f"\nEntry {i}:")
            print(f"  Date: {entry['date']}")
            print(f"  Price: Rs {entry['price']}")
            print(f"  Litres: {entry['litres']}")
            print(f"  Odometer: {entry['odometer']} km")
            if entry["efficiency_km_per_l"]:
                print(f"  Efficiency: {entry['efficiency_km_per_l']:.2f} km/L")
            else:
                print(f"  Efficiency: N/A (first entry)")

    except Exception as e:
        print(f"Error: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
