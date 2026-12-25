import pandas as pd
import numpy as np

def FileLoad(File):
    lower = File.lower()
    try:
        if lower.endswith(".csv"):
            try:
                return pd.read_csv(File, encoding="utf-8")
            except UnicodeDecodeError:
                return pd.read_csv(File, encoding="latin1")
        elif lower.endswith(".xlsx"):
            return pd.read_excel(File)
        elif lower.endswith(".json"):
            return pd.read_json(File)
        else:
            print("Unsupported file type. Use .csv, .xlsx, or .json")
            return None
    except FileNotFoundError:
        print(f"File '{File}' not found. Make sure it is in this folder.")
        return None
    except Exception as e:
        print(f"Could not load file: {e}")
        return None

def T_or_B_rows(df):
    choose=input("Top or Bottom row?: ").strip().lower()
    if choose not in ("top","bottom"):
        print("Wrong input!")
        return
    raw_n=input("How many rows?(Default 5): ").strip()
    if raw_n=="":
        n=5
    else:
        try:
            n=int(raw_n)
            if n<=0:
                print("Number must be greater than 0. Showing 5 rows:")
                n=5
        except ValueError:
            print("Invalid Number. Showing 5 rows:")
            n=5
    if choose=="top":
        print(df.head(n))
    else:
        print(df.tail(n))

def QuickCheck(df):
    print("---Check report---")
    rows,cols=df.shape
    mask=df.isna().to_numpy()
    blank_col=np.sum(mask,axis=0)
    blank_row=np.sum(np.any(mask,axis=1))

    print(f"Size:{rows} x {cols} columns")
    print(f"Total blank cells: {np.sum(mask)} out of {mask.size}")
    print(f"rows with at least 1 blank: {blank_row}")
    print("Columns & blanks: ")
    for i, col in enumerate(df.columns):
        blank=blank_col[i]
        filled=rows-blank
        print(f"{col:<10}:{str(df[col].dtype):<8} ({filled} filled,{blank} blank)")
    print("---Outlier Check---")
    num_cols=df.select_dtypes(include="number").columns
    if len(num_cols)==0:
        print("No numeric column found")
    else:
        for col in num_cols:
            arr=df[col].to_numpy()
            valid=arr[np.isfinite(arr)]
            if valid.size<2:
                print(f"{col}:not enough valid numbers to check")
                continue
            avg=np.mean(valid)
            std=np.std(valid,ddof=1)
            low=avg-2*std
            high=avg+2*std

            is_weird=(arr<low)|(arr>high)
            count=int(np.sum(is_weird))
            print(f"{col}:\navg {avg:.2f},\nstd {std:.2f},\nnormal range {low:.2f} to {high:.2f}")
            if count==0:
                print(" -> Found 0 unusual values")
            else:
                print(f" -> Found {count} unusual value(s):")
                print(df[is_weird].to_string(index=False))

def MakeMask(df, col, val, rule):
    if pd.api.types.is_numeric_dtype(df[col]):
        try:
            val = float(val)
        except ValueError:
            print(f"Value must be a number for '{col}'.")
            return None
        col_data = df[col]
    else:
        if rule not in ("==", "!="):
            print(f"Use only == or != for text column '{col}'.")
            return None
        col_data = df[col].str.lower()
        val = val.lower()

    if rule == "==":
        return col_data == val
    elif rule == "!=":
        return col_data != val
    elif rule == ">":
        return col_data > val
    elif rule == "<":
        return col_data < val
    elif rule == ">=":
        return col_data >= val
    elif rule == "<=":
        return col_data <= val


def FilterRows(df):
    print("Columns:", list(df.columns))
    Fcol = input("Filter column: ").strip()
    if Fcol not in df.columns:
        print(f"Column '{Fcol}' not found.")
        return None

    rule = input("Rule (==, !=, >, <, >=, <=): ").strip()
    if rule not in ("==", "!=", ">", "<", ">=", "<="):
        print(f"Invalid rule '{rule}'.")
        return None

    val = input("Value: ").strip()
    mask = MakeMask(df, Fcol, val, rule)
    if mask is None:
        return None

    SecRule = input("Add a second rule? (y/n): ").strip().lower()
    if SecRule not in ("y", "n"):
        print("Please type 'y' or 'n'.")
        return None

    if SecRule == "y":
        Fcol2 = input("Second column: ").strip()
        if Fcol2 not in df.columns:
            print(f"Column '{Fcol2}' not found.")
            return None

        rule2 = input("Second rule (==, !=, >, <, >=, <=): ").strip()
        if rule2 not in ("==", "!=", ">", "<", ">=", "<="):
            print(f"Invalid rule '{rule2}'.")
            return None

        val2 = input("Second value: ").strip()
        ar = input("AND or OR: ").strip().lower()
        if ar not in ("and", "or"):
            print("Please type 'and' or 'or'.")
            return None

        mask2 = MakeMask(df, Fcol2, val2, rule2)
        if mask2 is None:
            return None

        if ar == "and":
            mask = mask & mask2
        else:
            mask = mask | mask2

    filtered = df[mask]
    print(f"\nMatched {len(filtered)} of {len(df)} rows:")
    if len(filtered) == 0:
        print("No rows matched.")
    else:
        print(filtered)

    return filtered

def SaveFile(df, filtered_df):
    print("What do you want to save?")
    print("1. Original full table")
    print("2. Filtered table")
    which = input("Choose (1 or 2): ").strip()

    if which == "1":
        data = df
    elif which == "2":
        if filtered_df is None:
            print("No filtered table yet. Run Filter Rows first.")
            return
        data = filtered_df
    else:
        print("Invalid choice.")
        return

    print("Save format: 1. CSV (.csv)  2. Excel (.xlsx)  3. JSON (.json)")
    fmt = input("Choose format (1, 2, or 3): ").strip()
    if fmt not in ("1", "2", "3"):
        print("Invalid format choice.")
        return

    out_name = input("Output file name (without extension): ").strip().strip('"').strip("'")
    if out_name == "":
        print("File name cannot be empty.")
        return

    try:
        if fmt == "1":
            if not out_name.lower().endswith(".csv"):
                out_name = out_name + ".csv"
            data.to_csv(out_name, index=False, encoding="utf-8")
        elif fmt == "2":
            if not out_name.lower().endswith(".xlsx"):
                out_name = out_name + ".xlsx"
            data.to_excel(out_name, index=False)
        elif fmt == "3":
            if not out_name.lower().endswith(".json"):
                out_name = out_name + ".json"
            data.to_json(out_name, orient="records", indent=2)

        print(f"Saved {len(data)} rows to '{out_name}'.")
    except Exception as e:
        print(f"Could not save file: {e}")

def main():
    print("Put the File (.csv, .xlsx, or .json) inside this folder")
    df = None
    filtered_df = None

    while True:
        print("\n=== Dataset Health Checker ===")
        print("1. Load file")
        print("2. View top/bottom rows")
        print("3. Quick check report")
        print("4. Filter rows")
        print("5. Save / convert file")
        print("6. Exit")

        choice = input("Choose (1-6): ").strip()

        if choice == "1":
            file_name = input("Enter file name with extension: ").strip().strip('"').strip("'")
            new_df = FileLoad(file_name)
            if new_df is not None:
                df = new_df
                filtered_df = None
                print(f"Loaded '{file_name}' ({df.shape[0]} rows x {df.shape[1]} columns).")
        elif choice == "6":
            print("Bye!")
            break
        elif choice in ("2", "3", "4", "5"):
            if df is None:
                print("Load a file first (option 1).")
                continue

            if choice == "2":
                T_or_B_rows(df)
            elif choice == "3":
                QuickCheck(df)
            elif choice == "4":
                result = FilterRows(df)
                if result is not None:
                    filtered_df = result
            elif choice == "5":
                SaveFile(df, filtered_df)
        else:
            print("Invalid choice. Enter a number from 1 to 6.")


if __name__ == "__main__":
    main()