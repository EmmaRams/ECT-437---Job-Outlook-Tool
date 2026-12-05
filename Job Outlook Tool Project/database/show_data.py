"""Display records with python show_data.py --state OH --title software."""
import argparse
from queries import get_outlook

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--state', choices=['IN', 'OH'], default='')
    parser.add_argument('--title', default='')
    args = parser.parse_args()
    rows = get_outlook(state=args.state, title=args.title)
    for row in rows:
        pay = 'Not available' if row['median'] is None else f"${row['median']:,}"
        print(f"{row['title']} | {row['state']} | Growth: {row['growth_pct']}% | "
              f"Annual openings: {row['annual_openings']:,} | Median pay: {pay}")
        print(f"Projections: {row['base_year']}-{row['end_year']} | "
              f"Wages: {row['wage_month']}/{row['wage_year']}")
    if not rows:
        print('No matching records.')
