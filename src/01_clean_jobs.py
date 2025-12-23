import os
import re
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(__file__))  # cv-job-matching
JOBS_IN = os.path.join(BASE_DIR, "data", "jobs_raw", "job_title_des.csv")
JOBS_OUT = os.path.join(BASE_DIR, "data", "jobs_clean", "jobs_clean.csv")


def normalize_text(s: str) -> str:
    if s is None:
        return ""
    s = str(s)
    # bazı datasetlerde çıkan garip karakterleri yumuşat
    s = s.replace("\ufeff", " ").replace("\u00a0", " ")
    # çoklu boşlukları tek boşluğa indir
    s = re.sub(r"\s+", " ", s).strip()
    return s


def safe_read_csv(path: str) -> pd.DataFrame:
    """
    CSV'yi encoding sorunlarına karşı sağlam şekilde okur.
    """
    # 1) Önce utf-8 (bom dahil) dene
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin1"):
        try:
            df = pd.read_csv(path, encoding=enc)
            df.attrs["encoding_used"] = enc
            return df
        except UnicodeDecodeError:
            continue

    # Son çare: hatalı karakterleri görmezden gel
    df = pd.read_csv(path, encoding="utf-8", errors="replace")
    df.attrs["encoding_used"] = "utf-8(errors=replace)"
    return df


def main():
    df = safe_read_csv(JOBS_IN)
    print("CSV encoding:", df.attrs.get("encoding_used"))
    print("Shape:", df.shape)
    print("Columns:", list(df.columns))

    # Sütun isimlerini normalize edelim (boşluk vs.)
    df.columns = [c.strip() for c in df.columns]

    # Dataset’lerde başlıklar farklı olabiliyor: olası kolonları yakalayalım
    # (Senin dosyanda muhtemelen: job_title ve job_description / job_des gibi)
    title_col_candidates = ["job_title", "title", "Job Title", "JobTitle"]
    desc_col_candidates = ["job_description", "job_des", "description", "Job Description", "JobDescription"]

    def pick_col(cands):
        for c in cands:
            if c in df.columns:
                return c
        # lowercase eşleşme dene
        lower_map = {c.lower(): c for c in df.columns}
        for c in cands:
            if c.lower() in lower_map:
                return lower_map[c.lower()]
        return None

    title_col = pick_col(title_col_candidates)
    desc_col = pick_col(desc_col_candidates)

    if title_col is None:
        raise ValueError(f"Job title kolonu bulunamadı. Mevcut kolonlar: {list(df.columns)}")
    if desc_col is None:
        # Description yoksa en uzun metin kolonunu seç (fallback)
        text_cols = [c for c in df.columns if df[c].dtype == "object"]
        desc_col = max(text_cols, key=lambda c: df[c].astype(str).str.len().mean())
        print("Description kolonu bulunamadı, fallback seçildi:", desc_col)

    # FULL_JOB_TEXT üret (matching burada yapılacak)
    df["job_title"] = df[title_col].astype(str).map(normalize_text)
    df["job_description"] = df[desc_col].astype(str).map(normalize_text)
    df["full_job_text"] = (df["job_title"] + " " + df["job_description"]).map(normalize_text)

    # Boş ilanları at
    df = df[df["full_job_text"].str.len() > 30].copy()

    # sadece ihtiyacımız olan kolonları kaydet
    out = df[["job_title", "job_description", "full_job_text"]].drop_duplicates()

    os.makedirs(os.path.dirname(JOBS_OUT), exist_ok=True)
    out.to_csv(JOBS_OUT, index=False, encoding="utf-8")
    print("Saved:", JOBS_OUT)
    print("Rows:", len(out))
    print("Sample:")
    print(out.head(3).to_string(index=False))


if __name__ == "__main__":
    main()
