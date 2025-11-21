import os
import zipfile
import subprocess
import tempfile
import sys
from pathlib import Path

def unzip_file(zip_path, extract_to=None):
    """Unzip a file to a directory (temp directory if none provided)."""
    if extract_to is None:
        extract_to = tempfile.mkdtemp(prefix="dotnet_proj_")

    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)

    return extract_to

def find_dotnet_projects(root):
    """Find .csproj (preferred) and .sln inside the extracted directory."""
    csproj = None
    sln = None

    for path, dirs, files in os.walk(root):
        for file in files:
            if file.endswith(".csproj"):
                csproj = os.path.join(path, file)
            elif file.endswith(".sln"):
                sln = os.path.join(path, file)

    return csproj, sln


def run_dotnet_commands(project_root):
    csproj, sln = find_dotnet_projects(project_root)

    if not csproj and not sln:
        print("No .NET project (.csproj or .sln) found in the ZIP.")
        return

    # ----- BUILD -----
    print("Building project...")
    build_target = sln if sln else csproj

    build = subprocess.run(
        ["dotnet", "build", build_target],
        cwd=os.path.dirname(build_target)
    )

    if build.returncode != 0:
        print("Build failed.")
        sys.exit(build.returncode)

    # ----- RUN -----
    print("Running project...")

    # Always run the csproj
    if not csproj:
        print("No .csproj found to run.")
        return

    run = subprocess.run(
        ["dotnet", "run", "--project", csproj],
        cwd=os.path.dirname(csproj)
    )

    if run.returncode != 0:
        print("Run failed.")
        sys.exit(run.returncode)


def main(zip_path):
    if not os.path.isfile(zip_path):
        print("ZIP file not found.")
        return

    print("Unzipping...")
    extracted_dir = unzip_file(zip_path)

    print(f"Extracted to: {extracted_dir}")

    run_dotnet_commands(extracted_dir)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python AutoGrader.py <project.zip>")
        sys.exit(1)

    main(sys.argv[1])
