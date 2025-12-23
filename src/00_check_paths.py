import os
import glob

BASE_DIR = os.path.dirname(os.path.dirname(__file__))  # cv-job-matching
CVS_ROOT = os.path.join(BASE_DIR, "data", "cvs_pdf")
JOBS_CSV = os.path.join(BASE_DIR, "data", "jobs_raw", "job_title_des.csv")

label_dirs = [d for d in os.listdir(CVS_ROOT) if os.path.isdir(os.path.join(CVS_ROOT, d))]
pdf_count = sum(len(glob.glob(os.path.join(CVS_ROOT, d, "*.pdf"))) for d in label_dirs)

print("Label (meslek) klasörü sayısı:", len(label_dirs))
print("Toplam PDF sayısı:", pdf_count)

print("Job CSV var mı?:", os.path.exists(JOBS_CSV))
if os.path.exists(JOBS_CSV):
    print("Job CSV boyutu (MB):", round(os.path.getsize(JOBS_CSV) / (1024*1024), 2))
