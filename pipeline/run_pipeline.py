
#Run the whole pipeline: extractor from postgres to DuckDB Bronze and then dbt build for the rest of the pipeline
#Measuring the pipeline for metrics

import subprocess
import time

def main():
    #Timer for the whole pipeline
    pipeline_start = time.perf_counter()

    #Step 1 runs the extractor - timer
    step_start = time.perf_counter()
    subprocess.run(["python", "pipeline/extractor.py" ], check=True)
    step_1_seconds = time.perf_counter() - step_start

    #Step 2 runs the dbt models - rest of the pipelone - timer
    step_start = time.perf_counter()
    subprocess.run(["dbt", "build"], cwd="hr_dbt", check=True)
    step_2_seconds = time.perf_counter() - step_start

    total_pipeline = time.perf_counter() - pipeline_start

    print("\n===== Pipeline timings =====")
    print(f"Extract:   {step_1_seconds:.1f} s")
    print(f"dbt build: {step_2_seconds:.1f} s")
    print(f"Total:     {total_pipeline:.1f} s")


if __name__ == "__main__":
    main()


