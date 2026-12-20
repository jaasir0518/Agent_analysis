
from src.excel_manager import initialize_workbook
from src.data_collection import (
    add_agent,
    add_post,
    add_routing,
    add_engagement,
    view_records,
)
from src.preprocessing import preprocess_workbook
from src.analysis import run_analysis
from src.visualization import generate_all_charts
from src.report_generator import generate_all_reports


def run_complete_analysis():
    """Run the complete pipeline only when preprocessing succeeds."""

    print("\n" + "=" * 55)
    print("       RUNNING COMPLETE DATA ANALYSIS")
    print("=" * 55)

    print("\nSTEP 1: PREPROCESSING")

    validation_passed = preprocess_workbook()

    if not validation_passed:
        print("\n" + "=" * 55)
        print("ANALYSIS STOPPED: VALIDATION FAILED")
        print("Please correct the original Excel workbook.")
        print("Check outputs/validation_issues.csv")
        print("=" * 55)
        return

    print("\nSTEP 2: DATA ANALYSIS")
    run_analysis()

    print("\nSTEP 3: GENERATING CHARTS")
    generate_all_charts()

    print("\nSTEP 4: GENERATING CSV REPORTS")
    generate_all_reports()

    print("\n" + "=" * 55)
    print("COMPLETE ANALYSIS FINISHED SUCCESSFULLY!")
    print("Updated charts: outputs/charts/")
    print("Updated CSV reports: outputs/reports/")
    print("=" * 55)


def display_menu():
    """Display the main application menu."""

    print("\n" + "=" * 55)
    print("          AI AGENT NETWORK ANALYSIS SYSTEM")
    print("=" * 55)

    print("\nDATA COLLECTION")
    print("1. Add New Agent")
    print("2. Add New Post")
    print("3. Add Routing Record")
    print("4. Add Engagement Record")
    print("5. View All Records")

    print("\nDATA PROCESSING AND ANALYSIS")
    print("6. Run Data Preprocessing")
    print("7. Run Data Analysis")
    print("8. Generate Visualizations")
    print("9. Generate CSV Reports")
    print("10. Run Complete Analysis")

    print("\n0. Exit")
    print("=" * 55)


def main():
    """Run the complete AI Agent Network Analysis application."""

    try:
        initialize_workbook()
    except (ValueError, OSError, KeyError) as error:
        print(f"\nUnable to initialize the workbook: {error}")
        print("Check that the Excel file is closed and try again.")
        return

    print("\nWelcome to AI Agent Network Analysis System!")

    while True:
        display_menu()

        choice = input("\nEnter your choice: ").strip()

        try:
            if choice == "1":
                add_agent()

            elif choice == "2":
                add_post()

            elif choice == "3":
                add_routing()

            elif choice == "4":
                add_engagement()

            elif choice == "5":
                view_records()

            elif choice == "6":
                preprocess_workbook()

            elif choice == "7":
                if preprocess_workbook():
                    run_analysis()
                else:
                    print("\nAnalysis cancelled because validation failed.")

            elif choice == "8":
                if preprocess_workbook():
                    generate_all_charts()
                else:
                    print("\nChart generation cancelled because validation failed.")

            elif choice == "9":
                if preprocess_workbook():
                    generate_all_reports()
                else:
                    print("\nReport generation cancelled because validation failed.")

            elif choice == "10":
                run_complete_analysis()

            elif choice == "0":
                print("\nThank you for using the application!")
                print("Goodbye!")
                break

            else:
                print("Invalid choice. Please select 0 to 10.")

        except (ValueError, OSError, KeyError) as error:
            print(f"\nOperation failed: {error}")

        except Exception as error:
            print(f"\nUnexpected error: {error}")


if __name__ == "__main__":
    main()
