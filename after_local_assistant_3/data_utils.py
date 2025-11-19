import os
import glob
import pandas as pd

def load_all_data(data_folder="data"):
    """
    Load and combine all Excel files (each for a different month)
    and ensure proper month ordering.
    """
    all_files = glob.glob(os.path.join(data_folder, "*.xlsx"))
    print("🧾 Files detected:", all_files)
    all_dfs = []

    for file in all_files:
        # Extract month name from filename
        month_name = os.path.splitext(os.path.basename(file))[0]

        # Read Excel file normally (headers in first row)
        df = pd.read_excel(file, header=0)

        # Add a column for month
        df["Month"] = month_name

        all_dfs.append(df)

    if not all_dfs:
        return pd.DataFrame()

    # Combine all files
    combined_df = pd.concat(all_dfs, ignore_index=True)

    # Clean up column names
    combined_df.columns = combined_df.columns.str.strip()

    print("\n✅ Combined Data Preview:")
    print(combined_df.head(10))
    print("\n🗓️ Unique Months:", combined_df["Month"].unique())

    return combined_df


def get_districts(df):
    """Return sorted list of unique districts."""
    return sorted(df["District"].dropna().unique().tolist())

if __name__ == "__main__":
    df = load_all_data()
    print("\n✅ Combined Data Preview:\n", df.head(20))
    print("\n🗓️ Unique Months:", df["Month"].unique())
