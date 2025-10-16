import streamlit as st
import pandas as pd
import io
from typing import Optional, Tuple

def main():
    """Main function for the Duplicate Remover Streamlit app."""
    st.set_page_config(
        page_title="Duplicate Data Remover",
        page_icon="🔍",
        layout="wide"
    )

    st.title("🔍 Duplicate Data Remover")
    st.markdown("Upload your yesterday's data and new data to automatically detect and remove duplicates.")

    # Create two columns for the data upload sections
    col1, col2 = st.columns(2)

    with col1:
        st.header("📊 Yesterday's Data")
        yesterday_file = st.file_uploader(
            "Upload yesterday's data file",
            type=['csv', 'xlsx'],
            key="yesterday_file"
        )

        if yesterday_file:
            yesterday_data = load_data(yesterday_file)
            if yesterday_data is not None:
                st.success(f"✅ Loaded {len(yesterday_data)} rows")
                st.write("Preview:")
                st.dataframe(yesterday_data.head(), use_container_width=True)

    with col2:
        st.header("🆕 New Data")
        new_file = st.file_uploader(
            "Upload new data file",
            type=['csv', 'xlsx'],
            key="new_file"
        )

        if new_file:
            new_data = load_data(new_file)
            if new_data is not None:
                st.success(f"✅ Loaded {len(new_data)} rows")
                st.write("Preview:")
                st.dataframe(new_data.head(), use_container_width=True)

    # Process data if both files are uploaded
    if yesterday_file and new_file and 'yesterday_data' in locals() and 'new_data' in locals():
        process_duplicate_removal(yesterday_data, new_data)

def load_data(file) -> Optional[pd.DataFrame]:
    """Load data from uploaded file (CSV or Excel)."""
    try:
        if file.name.endswith('.csv'):
            return pd.read_csv(file)
        elif file.name.endswith('.xlsx'):
            return pd.read_excel(file)
    except Exception as e:
        st.error(f"Error loading file: {str(e)}")
        return None

def get_default_columns(common_columns: list) -> list:
    """Get smart default columns for duplicate detection, prioritizing email, first name, and surname."""
    preferred_columns = ['email', 'first name', 'surname', 'firstname', 'lastname', 'name']

    # Find matches (case insensitive)
    default_cols = []
    common_columns_lower = [col.lower() for col in common_columns]

    for preferred in preferred_columns:
        for i, col_lower in enumerate(common_columns_lower):
            if preferred in col_lower and common_columns[i] not in default_cols:
                default_cols.append(common_columns[i])
                break

    # If we found fewer than 3 preferred columns, add other available columns
    remaining_columns = [col for col in common_columns if col not in default_cols]
    while len(default_cols) < 3 and remaining_columns:
        default_cols.append(remaining_columns.pop(0))

    return default_cols

def process_duplicate_removal(yesterday_data: pd.DataFrame, new_data: pd.DataFrame):
    """Process duplicate removal and show results."""
    st.header("🔧 Duplicate Processing")

    # Column selection for duplicate detection
    st.subheader("Select columns for duplicate detection:")

    # Get common columns between both datasets
    common_columns = list(set(yesterday_data.columns) & set(new_data.columns))

    if not common_columns:
        st.error("No common columns found between the two datasets!")
        return

    # Get smart default columns
    default_columns = get_default_columns(common_columns)

    selected_columns = st.multiselect(
        "Choose columns to check for duplicates:",
        common_columns,
        default=default_columns
    )

    if not selected_columns:
        st.warning("Please select at least one column for duplicate detection.")
        return

    # Process duplicates
    if st.button("🚀 Remove Duplicates", type="primary"):
        cleaned_data, duplicate_count = remove_duplicates(
            yesterday_data, new_data, selected_columns
        )

        # Show results
        st.success(f"✅ Processing complete! Removed {duplicate_count} duplicate rows.")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Original new data rows", len(new_data))
            st.metric("Duplicate rows found", duplicate_count)

        with col2:
            st.metric("Cleaned data rows", len(cleaned_data))
            st.metric("Rows retained", len(cleaned_data))

        # Show preview of cleaned data
        st.subheader("📋 Cleaned Data Preview")
        st.dataframe(cleaned_data.head(10), use_container_width=True)

        # Download functionality
        provide_download(cleaned_data, "cleaned_data")

def remove_duplicates(yesterday_data: pd.DataFrame, new_data: pd.DataFrame,
                     columns: list) -> Tuple[pd.DataFrame, int]:
    """Remove duplicates from new data based on yesterday's data."""

    # Create a subset of yesterday's data with only the selected columns
    yesterday_subset = yesterday_data[columns].drop_duplicates()

    # Mark duplicates in new data
    new_data_subset = new_data[columns]

    # Find duplicates by merging
    duplicates_mask = new_data_subset.apply(
        lambda row: any(
            (yesterday_subset == row).all(axis=1)
        ), axis=1
    )

    # Remove duplicates
    cleaned_data = new_data[~duplicates_mask].copy()
    duplicate_count = duplicates_mask.sum()

    return cleaned_data, duplicate_count

def provide_download(data: pd.DataFrame, filename_prefix: str):
    """Provide download functionality for the cleaned data."""
    st.subheader("📥 Download Cleaned Data")

    col1, col2 = st.columns(2)

    with col1:
        # CSV download
        csv_buffer = io.StringIO()
        data.to_csv(csv_buffer, index=False)
        csv_data = csv_buffer.getvalue()

        st.download_button(
            label="📄 Download as CSV",
            data=csv_data,
            file_name=f"{filename_prefix}.csv",
            mime="text/csv"
        )

    with col2:
        # Excel download
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
            data.to_excel(writer, sheet_name='Cleaned Data', index=False)
        excel_data = excel_buffer.getvalue()

        st.download_button(
            label="📊 Download as Excel",
            data=excel_data,
            file_name=f"{filename_prefix}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

if __name__ == "__main__":
    main()