# Jeevan 600: one-cell Colab launcher (no ngrok token needed)
import glob, shutil, subprocess, sys, time, zipfile, urllib.request
from pathlib import Path
from google.colab import files, output

def has_app(z):
    with zipfile.ZipFile(z) as a:
        return any(n.endswith("app/dashboard.py") for n in a.namelist())

zips = [z for z in glob.glob("/content/*.zip") if has_app(z)]
if not zips:
    print("Upload the project ZIP")
    zips = [f"/content/{n}" for n in files.upload() if n.endswith(".zip") and has_app(f"/content/{n}")]
if not zips:
    raise FileNotFoundError("No ZIP containing app/dashboard.py")
zip_path = max(zips, key=lambda z: Path(z).stat().st_mtime)
print("Using:", zip_path)

# Stop a server left over from an earlier run, or the old app stays on the port
subprocess.run("pkill -f 'streamlit run'", shell=True)
time.sleep(2)

parent = Path("/content/jeevan600_enhanced")
shutil.rmtree(parent, ignore_errors=True)
with zipfile.ZipFile(zip_path) as a:
    a.extractall(parent)
dashboard = next(parent.rglob("app/dashboard.py"))
root = dashboard.parent.parent

def run(*args):
    p = subprocess.run([sys.executable, *args], cwd=root, capture_output=True, text=True)
    print(p.stdout[-4000:], p.stderr[-4000:])
    if p.returncode:
        raise RuntimeError("Step failed, see the message above: " + " ".join(args))

run("-m", "pip", "install", "-q", "-r", "requirements.txt")
run("-c", "from database.initialize_db import initialize; print(initialize())")
run("-m", "unittest", "discover", "-s", "tests", "-v")

PORT = 8502
log = Path("/content/jeevan600_streamlit.log")
server = subprocess.Popen(
    [sys.executable, "-m", "streamlit", "run", str(dashboard),
     "--server.port", str(PORT), "--server.headless", "true",
     "--server.enableCORS", "false", "--server.enableXsrfProtection", "false",
     "--browser.gatherUsageStats", "false"],
    cwd=root, stdout=log.open("w"), stderr=subprocess.STDOUT)

for _ in range(40):
    if server.poll() is not None:
        break
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{PORT}/_stcore/health", timeout=2)
        break
    except OSError:
        time.sleep(1)
if server.poll() is not None:
    print(log.read_text()[-6000:])
    raise RuntimeError("Streamlit stopped during startup")

print("Click the link below. If the page shows an error, run: !cat", log)
output.serve_kernel_port_as_window(PORT)
