"""StudentGuard AI command-line entry point."""
import argparse
import joblib
from data.generate import generate
from preprocessing.prepare import load_inputs, load_training, ROOT, FEATURES
from database.store import import_generated, export_reports
from machine_learning.train import train
from pipeline import predict

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["generate","prepare","database","train","predict","export","all","simulate"])
    parser.add_argument("--student", default="SG0001")
    parser.add_argument("--attendance", type=float, default=85)
    args = parser.parse_args()
    if args.step in ("generate","all"):
        print("Generated", generate())
    if args.step in ("prepare","all"):
        print("Validated", len(load_training()), "students")
    if args.step in ("database","all"):
        import_generated()
        print("Database imported")
    if args.step in ("train","all"):
        bundle = train()
        print("Selected", bundle["reg_name"], "/", bundle["cls_name"])
        from analytics.results import main as write_results
        write_results()
    if args.step in ("predict","all"):
        print("Reports", predict())
    if args.step == "export":
        print("Reports", export_reports())
    if args.step == "simulate":
        import joblib
        from analytics.tools import simulate
        frame = load_inputs()
        row = frame.loc[frame.Student_ID == args.student]
        if row.empty:
            parser.error("Unknown student")
        print(simulate(joblib.load(ROOT/"models"/"bundle.joblib"), row.iloc[0], {"Attendance_Percentage":args.attendance}))

if __name__ == "__main__":
    main()
