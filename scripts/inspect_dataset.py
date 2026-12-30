import pandas as pd

df = pd.read_csv("data/faqs.csv")

print("Dataset shape:", df.shape)

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate questions:")
print(df["instruction"].duplicated().sum())

print("\nCategory distribution:")
print(df["category"].value_counts())

print("\nIntent count:")
print(df["intent"].nunique())

print("\nExample question:")
print(df.iloc[0]["instruction"])

print("\nExample response:")
print(df.iloc[0]["response"])

duplicate_mask = df.duplicated(subset=["instruction"], keep=False)

duplicates: pd.DataFrame = df.loc[duplicate_mask].copy()

duplicates = duplicates.sort_values(by=["instruction"])

print("\nDuplicate question examples:")
print(
    duplicates[["instruction", "category", "intent", "response"]]
    .head(10)
    .to_string(index=False)
)

print("\nDuplicate question count:", len(duplicates))

print(
    "\nDuplicate questions with different responses:",
    duplicates.groupby("instruction")["response"].nunique().gt(1).sum(),
)

# Check fully duplicated records
exact_duplicates = df.duplicated(
    subset=["flags", "instruction", "category", "intent", "response"]
).sum()

print("\nCompletely duplicated records:", exact_duplicates)

# Create a cleaned dataset
cleaned_df = df.drop_duplicates(
    subset=["flags", "instruction", "category", "intent", "response"]
).copy()

cleaned_df.to_csv("data/faqs_cleaned.csv", index=False)

print("\nOriginal records:", len(df))
print("Cleaned records:", len(cleaned_df))
