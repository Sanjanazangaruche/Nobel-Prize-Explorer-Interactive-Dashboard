# src/data_cleaning.py
import pandas as pd
import re

def find_col(df, candidates):
    """Return first matching column name in df.columns (case-insensitive)."""
    lc = {c.lower(): c for c in df.columns}
    for cand in candidates:
        if cand in df.columns:
            return cand
        if cand.lower() in lc:
            return lc[cand.lower()]
    return None

def normalize_country(raw):
    """Normalize common country name variants; fallback to title-cased string."""
    if pd.isna(raw) or str(raw).strip() == '':
        return "Unknown"
    s = str(raw).strip()
    s = re.sub(r'\s+', ' ', s)  # collapse whitespace
    mapping = {
        'usa': 'United States',
        'u.s.a': 'United States',
        'u s a': 'United States',
        'united states of america': 'United States',
        'us': 'United States',
        'u.k.': 'United Kingdom',
        'uk': 'United Kingdom',
        'england': 'United Kingdom',
        'scotland': 'United Kingdom',
        'russia': 'Russian Federation',
        'soviet union': 'Soviet Union',
        'west germany': 'Germany',
        'germany (west)': 'Germany',
    }
    sl = s.lower().strip().rstrip('.')
    if sl in mapping:
        return mapping[sl]
    return s.title()

def normalize_gender(g):
    if pd.isna(g) or str(g).strip() == '':
        return "Unknown"
    s = str(g).strip().lower()
    if s in ('m', 'male', 'man'):
        return 'Male'
    if s in ('f', 'female', 'woman'):
        return 'Female'
    if 'non' in s:
        return 'Non-binary'
    if s in ('organization', 'org', 'group'):
        return 'Organization'
    return str(g).title()

def standardize_dataframe(df):
    """
    Create a standardized dataframe with columns:
    'year' (int), 'category', 'full_name', 'sex', 'birth_country'
    Attempts to detect common column names.
    """
    # detect columns
    year_col     = find_col(df, ['year', 'award_year', 'awardyear', 'year_awarded'])
    category_col = find_col(df, ['category', 'prize', 'field', 'subject'])
    name_col     = find_col(df, ['name', 'full_name', 'laureate', 'firstname', 'firstname_lastname'])
    gender_col   = find_col(df, ['sex', 'gender'])
    country_col  = find_col(df, ['birth_country', 'birth_place', 'country', 'born_country', 'birth_country_or_native_country', 'nationality'])

    if year_col is None:
        raise RuntimeError("Could not find a 'year' column. Inspect your CSV and rename a column to 'year' or update candidates in data_cleaning.find_col().")

    df_out = pd.DataFrame()
    df_out['year'] = pd.to_numeric(df[year_col], errors='coerce')
    df_out['category'] = df[category_col].astype(str) if category_col else 'Unknown'
    df_out['full_name'] = df[name_col].astype(str) if name_col else 'Unknown'
    df_out['sex'] = df[gender_col].astype(str) if gender_col else 'Unknown'
    df_out['birth_country'] = df[country_col].astype(str) if country_col else 'Unknown'

    # normalizations
    df_out = df_out.dropna(subset=['year']).reset_index(drop=True)
    df_out['year'] = df_out['year'].astype(int)
    df_out['category'] = df_out['category'].fillna('Unknown').astype(str).str.title()
    df_out['full_name'] = df_out['full_name'].fillna('Unknown')
    df_out['sex'] = df_out['sex'].apply(normalize_gender)
    df_out['birth_country'] = df_out['birth_country'].apply(normalize_country)

    # drop duplicates: same year, category, full_name
    df_out = df_out.drop_duplicates(subset=['year', 'category', 'full_name']).reset_index(drop=True)
    return df_out
