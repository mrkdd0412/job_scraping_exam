from src.linkedin import linkedin
import sys

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <target_job_title>")
        print("Example: python main.py 'Frontend Developer'")
        sys.exit(1)
    
    target_job_title = sys.argv[1]
    print(f"Target job title: {target_job_title}")

    linkedin.scrapeExternalJobs(target_job_title)